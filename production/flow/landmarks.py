"""Find faces and bodies in a still frame so blender_shot.py can rig it.

Usage: python landmarks.py IMAGE OUT.json --face-model F.task --pose-model P.task

Writes pixel coordinates (origin top-left) of, per face: both eyes (corners,
upper and lower lid, brow), the mouth (corners, upper and lower lip, seam),
chin, forehead and the face oval; per body: nose, shoulders, elbows, wrists.
"""
import argparse
import json

import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core.base_options import BaseOptions

# FaceMesh indices
L_EYE = dict(outer=33, inner=133, upper=159, lower=145, brow=105)
R_EYE = dict(outer=263, inner=362, upper=386, lower=374, brow=334)
MOUTH = dict(left=61, right=291, upper=0, lower=17, seam_up=13, seam_lo=14)
CHIN, FOREHEAD, NOSE = 152, 10, 1
OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365,
        379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93,
        234, 127, 162, 21, 54, 103, 67, 109]
POSE = dict(nose=0, l_shoulder=11, r_shoulder=12, l_elbow=13, r_elbow=14,
            l_wrist=15, r_wrist=16, l_hip=23, r_hip=24)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("out")
    ap.add_argument("--face-model", required=True)
    ap.add_argument("--pose-model", required=True)
    a = ap.parse_args()

    img = mp.Image.create_from_file(a.image)
    W, H = img.width, img.height
    rgb = img.numpy_view()[:, :, :3]

    pl = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=a.pose_model),
        num_poses=4, min_pose_detection_confidence=0.3))
    bodies = []
    for lms in pl.detect(img).pose_landmarks:
        bodies.append({n: [round(lms[i].x * W, 2), round(lms[i].y * H, 2),
                           round(lms[i].visibility, 2)]
                       for n, i in POSE.items()})

    fl = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=a.face_model),
        num_faces=6, min_face_detection_confidence=0.2,
        min_face_presence_confidence=0.2))

    def detect(x0, y0, x1, y1):
        x0, y0 = max(0, int(x0)), max(0, int(y0))
        x1, y1 = min(W, int(x1)), min(H, int(y1))
        if x1 - x0 < 32 or y1 - y0 < 32:
            return []
        crop = np.ascontiguousarray(rgb[y0:y1, x0:x1])
        res = fl.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=crop))
        cw, ch = x1 - x0, y1 - y0
        out = []
        for lms in res.face_landmarks:
            def px(lm):
                return [round(x0 + lm.x * cw, 2), round(y0 + lm.y * ch, 2)]
            f = {k: {n: px(lms[i]) for n, i in d.items()}
                 for k, d in (("l_eye", L_EYE), ("r_eye", R_EYE),
                              ("mouth", MOUTH))}
            f["chin"] = px(lms[CHIN])
            f["forehead"] = px(lms[FOREHEAD])
            f["nose"] = px(lms[NOSE])
            f["oval"] = [px(lms[i]) for i in OVAL]
            out.append(f)
        return out

    faces = detect(0, 0, W, H)
    # Wide shots: look again in a square around each body's head.
    for b in bodies:
        nx, ny = b["nose"][:2]
        sw = abs(b["l_shoulder"][0] - b["r_shoulder"][0])
        half = max(60, 1.1 * sw)
        for f in detect(nx - half, ny - half, nx + half, ny + half):
            fx, fy = f["nose"]
            if all(abs(fx - g["nose"][0]) + abs(fy - g["nose"][1]) > 20
                   for g in faces):
                faces.append(f)

    with open(a.out, "w") as fh:
        json.dump(dict(width=W, height=H, faces=faces, bodies=bodies), fh)
    print(f"{a.image}: {len(faces)} faces, {len(bodies)} bodies")


if __name__ == "__main__":
    main()
