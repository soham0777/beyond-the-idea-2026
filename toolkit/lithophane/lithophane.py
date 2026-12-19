"""Aathvan photo-to-lamp tool: turns one photo into a printable round lamp shade (binary STL).

python lithophane.py <photo> <out.stl> ["line one|line two"]     the words go on the back
Dark parts of the photo become thick plastic, light parts thin, so the photo appears when a light is inside.
Prints size, weight, print time estimate, price at Rs 7 a gram.
"""
import json
import math
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

R, H = 50.0, 150.0              # outer radius and height, mm (smooth inside, photo relief outside)
T_MIN, T_MAX, T_BACK = 0.8, 3.0, 1.0
RIM = 4.0                       # solid 3 mm bands at top and bottom, mm
PITCH = 0.5                     # grid spacing, mm
PHOTO_ARC = 180.0               # degrees of the front used by the photo
PLA = 1.24                      # g per cm3
SIGMA = 1.3                     # light absorbed per mm of white PLA, for the preview only


def thickness_map(photo, text):
    nu, nz = round(2 * math.pi * R / PITCH), round(H / PITCH)
    t = np.full((nz, nu), T_BACK, np.float32)
    w = round(nu * PHOTO_ARC / 360)
    h = nz - 2 * round(RIM / PITCH)
    im = ImageOps.fit(ImageOps.grayscale(Image.open(photo)), (w, h), Image.LANCZOS)
    lum = np.asarray(ImageOps.autocontrast(im, cutoff=1), np.float32) / 255
    face = T_MIN + (T_MAX - T_MIN) * (1 - lum)
    edge = np.minimum(np.arange(w), np.arange(w)[::-1]) / (10 / PITCH)     # fade into the plain wall over 10 mm
    face = T_BACK + (face - T_BACK) * np.clip(edge, 0, 1)[None, :]
    c0 = nu // 2 - w // 2                                                  # column nu/2 faces the viewer
    r0 = round(RIM / PITCH)
    t[r0:r0 + h, c0:c0 + w] = face[::-1]                                   # row 0 is the bottom
    if text:                                                               # raised words on the back, dark when lit
        bw = nu - w - round(30 / PITCH)
        lay = Image.new("L", (bw, h), 0)
        try:
            font = ImageFont.truetype("georgiab.ttf", round(9 / PITCH))
        except OSError:                                                    # not on Windows
            font = ImageFont.load_default(round(9 / PITCH))
        d = ImageDraw.Draw(lay)
        lines = text.split("|")
        for i, line in enumerate(lines):
            box = d.textbbox((0, 0), line, font=font)
            d.text(((bw - box[2]) / 2, h / 2 + (i - len(lines) / 2) * 14 / PITCH), line, 255, font=font)
        words = np.asarray(lay, np.float32)[::-1] / 255
        cols = (np.arange(bw) + c0 + w + round(15 / PITCH)) % nu
        t[r0:r0 + h, cols] = np.maximum(t[r0:r0 + h, cols], T_BACK + (2.6 - T_BACK) * words)
    t[:r0], t[-r0:] = 3.0, 3.0
    t[-1], t[0] = 3.0, 3.0
    return t


def mesh(t):
    nz, nu = t.shape
    th = 2 * math.pi * (np.arange(nu) - nu / 2) / nu                      # theta 0 faces the viewer (-y)
    z = np.linspace(0, H, nz)
    s, c = np.sin(th)[None, :], -np.cos(th)[None, :]
    ri, ro = R - T_MAX, R - T_MAX + t
    zz = np.broadcast_to(z[:, None], t.shape)
    outer = np.stack([ro * s, ro * c, zz], -1)
    inner = np.stack([ri * np.broadcast_to(s, t.shape), ri * np.broadcast_to(c, t.shape), zz], -1)
    v = np.concatenate([outer.reshape(-1, 3), inner.reshape(-1, 3)])
    n = nz * nu
    j, i = np.meshgrid(np.arange(nz - 1), np.arange(nu), indexing="ij")
    a, b = j * nu + i, j * nu + (i + 1) % nu
    cc, d = a + nu, b + nu
    f = [np.stack([a, b, d], -1), np.stack([a, d, cc], -1),                         # outside, facing out
         np.stack([a + n, d + n, b + n], -1), np.stack([a + n, cc + n, d + n], -1)]  # inside, facing in
    i = np.arange(nu)
    for row, up in ((0, False), (nz - 1, True)):                                     # flat rings at top and bottom
        o, o2 = row * nu + i, row * nu + (i + 1) % nu
        tri1, tri2 = np.stack([o, o2 + n, o2], -1), np.stack([o, o + n, o2 + n], -1)
        f += [tri1[:, ::-1], tri2[:, ::-1]] if up else [tri1, tri2]
    return v, np.concatenate([x.reshape(-1, 3) for x in f])


def check(v, f):
    """Watertight (every edge used twice, once each way) and the enclosed volume."""
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    key = e[:, 0].astype(np.int64) * len(v) + e[:, 1]
    rev = e[:, 1].astype(np.int64) * len(v) + e[:, 0]
    assert len(np.unique(key)) == len(key), "an edge is used twice the same way"
    assert np.isin(rev, key).all(), "the shell has a hole"
    p = v[f]
    vol = np.einsum("ij,ij->i", p[:, 0], np.cross(p[:, 1], p[:, 2])).sum() / 6
    assert vol > 0, "faces point inwards"
    return vol


def save_stl(path, v, f):
    p = v[f].astype(np.float32)
    nrm = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
    rec = np.zeros(len(f), np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))
    rec["n"], rec["v"] = nrm, p
    with open(path, "wb") as fh:
        fh.write(b"Aathvan memory lamp shade, binary STL".ljust(80, b" "))
        fh.write(np.uint32(len(f)).tobytes())
        rec.tofile(fh)


if __name__ == "__main__":
    photo, out = sys.argv[1], sys.argv[2]
    t = thickness_map(photo, sys.argv[3] if len(sys.argv) > 3 else "")
    v, f = mesh(t)
    vol = float(check(v, f)) / 1000                                               # cm3
    save_stl(out, v, f)
    grams = vol * PLA
    # print time: plastic path at 0.12 mm layers and 0.42 mm lines, 60 mm/s for fine detail, +15% for travel (our estimate)
    hours = vol * 1000 / (0.12 * 0.42) / 60 / 3600 * 1.15
    np.save(out[:-4] + "_thickness.npy", t)
    info = {"height_mm": H, "diameter_mm": 2 * R, "wall_mm": [T_MIN, T_MAX], "triangles": int(len(f)), "volume_cm3": round(vol, 1),
            "grams": round(grams), "print_hours": round(hours, 1), "layers": round(H / 0.12), "filament_rs": round(grams), "print_price_rs": round(grams) * 7}
    json.dump(info, open(out[:-4] + ".json", "w"), indent=1)
    print(info)
