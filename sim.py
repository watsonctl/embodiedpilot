"""Single-episode SDK adapter and evaluator. Linux, EGL, locked runtime."""
import argparse
import contextlib
import json
import os
from pathlib import Path
import signal
import shutil
import socket
import subprocess
import sys
import time
from urllib.request import urlopen

from pilot import SubmissionGuard, classify, digest, fields
import visual_plan

LIMIT = 120
TASK = 'robosuite-lift-panda'
TASK_HASH = '68d43c13acf87695f75efd2c630610e71aa65bd2a192308385e18de3596ec9c4'


class Link:
    def __init__(self, arm, case, k, emit):
        self.arm, self.case, self.k, self.emit = arm, case, k, emit
        self.steps = 0
        self.lost = None
        self.used = False
        self.guard = SubmissionGuard(LIMIT)

    def transport(self, send, client, method, path, body):
        if self.case == 'blind' and path == 'requests/' + str(self.lost):
            raise TimeoutError('receipt unavailable')
        raw = send(client, method, path, body)
        if path == 'steps' and self.case != 'normal' and self.steps == self.k:
            self.lost = json.loads(body)['identity']['request_id']
            raise TimeoutError('simulated response loss')
        if path.startswith('requests/'):
            self.emit('lookup', evidence=fields(json.loads(raw)))
        return raw

    def call(self, send, client, method, path, body=None):
        if path != 'steps':
            return self.transport(send, client, method, path, body)
        packet = json.loads(body)
        identity = packet['identity']
        expected = packet['payload']['expected_state_version']
        if not self.steps:
            snap = client.latest_snapshot()
            self.emit('initial', fingerprint=digest([snap['state'], snap['cameras']]))
        reason = self.guard.reserve(identity['request_id'])
        if reason:
            self.emit('blocked', identity=identity, reason=reason)
            raise RuntimeError(reason)
        self.steps += 1
        self.emit('submit', identity=identity, expected=expected,
                  remaining=LIMIT-self.steps, command=digest(packet['payload']))
        try:
            return self.transport(send, client, method, path, body)
        except TimeoutError:
            self.emit('timeout', identity=identity)
            if self.arm == 'A' or self.used:
                raise
            self.used = True
            current, receipt = None, {}
            try:
                snap = client.latest_snapshot()
                if snap['episode_id'] != identity['episode_id']:
                    raise ValueError('snapshot drift')
                current = snap['source_current_state_version']
                self.emit('observe', current=current, identity=identity)
                receipt = client.request_status(identity['request_id'])
                evidence = fields(receipt)
            except Exception:
                evidence = {}
            verdict = classify(identity, expected, current, evidence)
            self.emit('decision', identity=identity, expected=expected,
                      current=current, evidence=evidence, verdict=verdict)
            if verdict != 'executed':
                raise
            # Upstream still validates ActionReply, including the nested identity.
            return json.dumps(receipt['result']).encode()


def run_tools(url, out, link, emit):
    from uni_robot_agent import Session, SessionConfig
    from uni_robot_agent.services.environment.client import EnvironmentClient
    from unittest.mock import patch
    original = EnvironmentClient._request

    def route(client, method, path, body=None):
        return link.call(original, client, method, path, body)

    config = SessionConfig(integration='robouse', env_url=url, execution_mode='replanning',
                           tool_return_mode='immediate', tool_profile='direct',
                           no_sam3=True, output_dir=out, episode_timeout_s=90)
    with patch.object(EnvironmentClient, '_request', route), Session(config) as session:
        tools = session.tools
        emit('runtime', executor=type(tools._executor).__name__)
        visual_plan.execute(tools, session.session_dir, emit)


@contextlib.contextmanager
def server(out, seed):
    from robouse.tasks import bundled_tasks_root
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    url = f'http://127.0.0.1:{port}'
    cmd = [sys.executable, '-m', 'uni_robot_agent.integrations.robouse.environment.server',
           '--task-dir', str(Path(bundled_tasks_root())/'robosuite'/TASK),
           '--backend', 'robosuite', '--output-dir', str(out), '--run-id', out.parent.name,
           '--host', '127.0.0.1', '--port', str(port), '--seed', str(seed),
           '--cameras', 'agentview', 'robot0_eye_in_hand', '--depth', '--snapshot-interval', '20']
    process = subprocess.Popen(cmd, env=dict(os.environ, MUJOCO_GL='egl',
                               PYOPENGL_PLATFORM='egl', ROBOUSE_RECORD_SIZE='160x160'))
    try:
        while process.poll() is None:
            try:
                with urlopen(url+'/info', timeout=2) as response:
                    info = json.load(response)
                if info['episode_id'] != out.parent.name:
                    raise ValueError('wrong server')
                if json.loads((out/'config.json').read_text())['task_sha256'] != TASK_HASH:
                    raise ValueError('task drift')
                yield url
                return
            except OSError:
                time.sleep(.2)
        raise RuntimeError('startup failed')
    finally:
        process.terminate()
        try:
            process.wait(6)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


class Expired(BaseException):
    pass


def expire(*_):
    raise Expired()


def episode(root, seed, case, arm, k):
    started = time.monotonic()
    run = f'{case}-{seed}-{arm}'
    out = root/'data'/run
    out.mkdir(parents=True)
    work = root/'private'/run
    work.mkdir(parents=True)
    seq = 0

    def emit(kind, **data):
        nonlocal seq
        seq += 1
        with (out/'events.jsonl').open('a') as f:
            print(json.dumps(dict(v=1, run=run, seq=seq, kind=kind, **data)), file=f)

    link = Link(arm, case, k, emit)
    emit('start', seed=seed, case=case, arm=arm, k=k, limit=LIMIT,
         task=TASK_HASH, plan=visual_plan.VERSION,
         code=digest([Path(__file__).with_name(n).read_text()
                      for n in ('sim.py', 'pilot.py', 'visual_plan.py')]))
    signal.signal(signal.SIGALRM, expire)
    signal.alarm(90)
    try:
        with server(work/'env', seed) as url:
            run_tools(url, work/'sdk', link, emit)
    except (Exception, Expired) as error:
        import traceback
        traceback.print_exc()
        emit('abort', error=type(error).__name__)
    finally:
        signal.alarm(0)
    native = work/'env/native/result.json'
    if native.exists():
        (out/'result.json').write_bytes(native.read_bytes())
        (out/'native').mkdir(exist_ok=True)
        for name in ('result.json', 'physics.jsonl', 'frames.jsonl', 'trace.jsonl', 'recording.mp4'):
            source = native.parent / name
            if source.is_file():
                shutil.copy2(source, out/'native'/name)
    config = work/'env/config.json'
    if config.is_file():
        shutil.copy2(config, out/'config.json')
    emit('end', seconds=round(time.monotonic()-started, 3), usd=0)
    print(run, 'steps', link.steps, 'native', json.loads(native.read_text())['success']
          if native.exists() else None, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    parser.add_argument('--seeds', type=int, nargs='+', default=[0])
    parser.add_argument('--cases', nargs='+', choices=['normal','loss','blind'],
                        default=['loss','normal','blind'])
    parser.add_argument('--k', type=int, default=1)
    args = parser.parse_args()
    args.output.mkdir(parents=True)
    for i, seed in enumerate(args.seeds):
        for j, case in enumerate(args.cases):
            for arm in ('AB' if (i+j)%2 == 0 else 'BA'):
                episode(args.output.resolve(), seed, case, arm, args.k)
