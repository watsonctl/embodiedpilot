"""Deterministic closed-loop Lift policy using only authorized tool observations."""
from io import BytesIO

VERSION = "p1.1-red-cube-observation-policy"
ORIENTATION = [2.9598, 0.0018, 1.584]


def red_center(image_data):
    import numpy as np
    from PIL import Image

    source = BytesIO(image_data) if isinstance(image_data, bytes) else image_data
    rgb = np.asarray(Image.open(source).convert("RGB"), dtype=np.int16)
    red, green, blue = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mask = ((red > 70) & (red - green > 30) & (red - blue > 20)
            & (red > green * 1.4) & (red > blue * 1.2))
    rows, cols = np.nonzero(mask)
    if len(rows) < 30:
        return None
    return int(round(float(np.median(rows)))), int(round(float(np.median(cols)))), len(rows)


def capture(tools, session_dir, emit, cameras):
    output = tools.call("capture_scene", {"cameras": cameras})
    result = output.to_dict()
    emit("capture", cameras=cameras, success=result.get("success"),
         snapshot=result.get("snapshot_id"), phase=(result.get("replan") or {}).get("phase"))
    if not result.get("success"):
        emit("handoff", reason="capture_failed")
        return None, {}
    images = {image.name: image.data for image in output.images}
    return result, images


def locate(tools, capture_result, images, camera, emit):
    image = images.get(camera)
    center = red_center(image) if image else None
    if center is None:
        emit("perception", camera=camera, found=False)
        return None
    row, col, pixels = center
    result = tools.call("locate", {
        "camera": camera,
        "method": "pixels",
        "snapshot_id": capture_result["snapshot_id"],
        "points": [[row, col]],
    }).to_dict()
    geometry = result.get("geometry") or {}
    valid = geometry.get("valid") or []
    points = geometry.get("points_xyz") or []
    point = points[0] if valid and valid[0] and points else None
    emit("perception", camera=camera, found=point is not None,
         pixel=[row, col], red_pixels=pixels, point=point)
    if not result.get("success") or point is None:
        return None
    return point


def move(tools, emit, name, x, y, z, profile, gripper=None):
    target = {"arm": "arm", "pose": [x, y, z] + ORIENTATION}
    if gripper is not None:
        target["gripper"] = gripper
    result = tools.call(name, {
        "targets": [target],
        "max_steps": 24,
        "profile": profile,
    }).to_dict()
    phase = (result.get("replan") or {}).get("phase")
    emit("tool", name=name, success=result.get("success"), phase=phase,
         target=[round(x, 5), round(y, 5), round(z, 5)])
    if not result.get("success") or phase == "operator_required":
        emit("handoff", job=result.get("execution_id"))
        return None
    return result


def clear_replan(tools, session_dir, emit, result):
    phase = (result.get("replan") or {}).get("phase")
    if phase != "observation_required":
        return True
    fresh, _ = capture(tools, session_dir, emit, ["agentview"])
    if fresh is None:
        return False
    phase = (fresh.get("replan") or {}).get("phase")
    emit("replan_observation", phase=phase)
    if phase != "ready_to_replan":
        emit("handoff", job=result.get("execution_id"))
        return False
    return True


def execute(tools, session_dir, emit):
    initial, initial_images = capture(tools, session_dir, emit, ["agentview"])
    if initial is None:
        return
    point = locate(tools, initial, initial_images, "agentview", emit)
    if point is None:
        emit("handoff", reason="cube_not_localized")
        return
    x, y, top_z = point
    approach_z = top_z + 0.08
    descend_z = top_z - 0.015
    first = move(tools, emit, "move", x, y, approach_z, "approach", 1)
    if first is None or not clear_replan(tools, session_dir, emit, first):
        return
    second = move(tools, emit, "move", x, y, descend_z, "precision", 1)
    if second is None or not clear_replan(tools, session_dir, emit, second):
        return
    wrist, wrist_images = capture(tools, session_dir, emit, ["robot0_eye_in_hand"])
    if wrist is None:
        return
    corrected = locate(tools, wrist, wrist_images, "robot0_eye_in_hand", emit)
    if corrected is not None:
        x, y = corrected[0], corrected[1]
        third = move(tools, emit, "move", x, y, descend_z, "precision", 1)
        if third is None or not clear_replan(tools, session_dir, emit, third):
            return
    grasp = tools.call("grasp", {"steps": 10, "targets": [{"arm": "arm"}]}).to_dict()
    phase = (grasp.get("replan") or {}).get("phase")
    emit("tool", name="grasp", success=grasp.get("success"), phase=phase)
    if not grasp.get("success") or phase == "operator_required":
        emit("handoff", job=grasp.get("execution_id"))
        return
    if not clear_replan(tools, session_dir, emit, grasp):
        return
    lift = move(tools, emit, "move", x, y, approach_z, "precision", None)
    if lift is None or not clear_replan(tools, session_dir, emit, lift):
        return
    emit("plan_end", agent_claim=None)
