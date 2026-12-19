"""A depth estimate without a model: these renders have a shallow depth of field, so the
sharp parts (the characters, the nearest props) are near and the soft parts far; the lower
part of the frame is usually nearer too. 1 = near."""
import sys, glob, os, numpy as np, cv2
os.makedirs(sys.argv[2], exist_ok=True)
for p in sorted(glob.glob(sys.argv[1] + '/*.png')):
    out = os.path.join(sys.argv[2], os.path.basename(p))
    im = cv2.imread(p)
    g = cv2.cvtColor(cv2.resize(im, (480, 270), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    lap = np.abs(cv2.Laplacian(g, cv2.CV_32F, ksize=3))
    sharp = cv2.GaussianBlur(lap, (0, 0), 9)
    sharp = sharp / (np.percentile(sharp, 98) + 1e-6)
    sharp = np.clip(sharp, 0, 1) ** 0.7
    h, w = g.shape
    vert = np.linspace(0.0, 1.0, h)[:, None] * np.ones((1, w))
    d = 0.65 * sharp + 0.35 * vert
    d = cv2.GaussianBlur(d, (0, 0), 6)
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    d = cv2.resize(d, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(out, (np.clip(d, 0, 1) * 65535).astype(np.uint16))
print('ok')
