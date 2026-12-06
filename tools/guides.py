# -*- coding: utf-8 -*-
"""案内役イラスト（人物・カワウソ・ペンギン）を、線画のシートから1体ずつ切り出す。

  python3 tools/guides.py <フォルダ>

<フォルダ> に次の JPEG を置く（白地に黒の線画）：
  portrait.jpg  … 人物1体
  emotions.jpg / more.jpg / otter.jpg / penguin.jpg … 4列×2段のシート（中央にタイトル文字）
白地を透明にし、線をサイトのインク色にした WebP を assets/img/guide/ に書き出す
（大きさは assets/img/guide/sizes.json。tools/build.py が読む）。
"""
import json
import pathlib
import sys

import numpy as np
from PIL import Image, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/img/guide"
INK = (0x2b, 0x2f, 0x3a)
MAX_H = 520  # 書き出す高さの上限（表示は 100〜200px 程度。高解像度画面でもにじまない大きさ）

SHEETS = {
    "emotions": [["smile", "laugh", "surprised", "angry"], ["worried", "sad", "wink", "calm"]],
    "more": [["sleepy", "thinking", "shy", "peace"], ["fist", "doubt", "sigh", "smug"]],
    "otter": [["wave", "pray", "sleep", "fish"], ["shell", "wow", "peek", "hi"]],
    "penguin": [["wave", "shy", "sleep", "fish"], ["lie", "wow", "peek", "hooray"]],
}
SIZES = {}
PREFIX = {"emotions": "person", "more": "person", "otter": "otter", "penguin": "penguin"}


def runs(profile, gap):
    """ink のある行の連なり（gap 以下の空きはつなぐ）を [(start, end), ...] で返す。"""
    out, start, last = [], None, None
    for i, v in enumerate(profile):
        if v:
            if start is None:
                start = i
            elif i - last > gap:
                out.append((start, last + 1))
                start = i
            last = i
    if start is not None:
        out.append((start, last + 1))
    return out


def bbox(ink):
    ys, xs = np.nonzero(ink)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def save(gray, name):
    """gray（0=黒,255=白）の切り抜きを、インク色＋透明度の WebP にする。"""
    # 縮小すると線が細くなりすぎるので、1px ほど太らせてから使う
    g = np.asarray(Image.fromarray(gray).filter(ImageFilter.MinFilter(3))).astype(np.float32)
    a = np.clip((235 - g) / (235 - 70), 0, 1)       # 紙のムラは消し、線は不透明に
    h, w = g.shape
    rgba = np.zeros((h, w, 4), np.uint8)
    rgba[..., :3] = INK
    rgba[..., 3] = (a * 255).astype(np.uint8)
    im = Image.fromarray(rgba, "RGBA")
    if h > MAX_H:
        im = im.resize((round(w * MAX_H / h), MAX_H), Image.LANCZOS)
    im.save(OUT / f"{name}.webp", "WEBP", quality=88, method=6)
    SIZES[name] = {"w": im.width, "h": im.height}
    print(name, im.size)


def crop(gray, ink, x0, y0, x1, y1, pad=8):
    H, W = gray.shape
    return gray[max(0, y0 - pad):min(H, y1 + pad), max(0, x0 - pad):min(W, x1 + pad)]


def main(src):
    OUT.mkdir(parents=True, exist_ok=True)
    src = pathlib.Path(src)
    g = np.asarray(Image.open(src / "portrait.jpg").convert("L"))
    ink = g < 150
    save(crop(g, ink, *bbox(ink)), "person-hello")

    for sheet, names in SHEETS.items():
        g = np.asarray(Image.open(src / f"{sheet}.jpg").convert("L"))
        ink = g < 150
        H, W = g.shape
        side = np.hstack([ink[:, :W // 4], ink[:, -W // 4:]])   # タイトル文字のない左右の列で段を決める
        rows = runs(side.any(axis=1), gap=int(H * 0.03))
        rows = sorted(sorted(rows, key=lambda r: r[1] - r[0])[-2:])   # 背の高い2つ（上段・下段）。タイトル文字は除く
        for r, (ya, yb) in enumerate(rows):
            prof = ink[ya:yb].sum(axis=0)
            cols = runs(prof > 0, gap=2)
            mass = [prof[a:b].sum() for a, b in cols]
            cols = [c for c, m in zip(cols, mass) if m > max(mass) * 0.02]   # 離れた小さなゴミは捨てる
            while len(cols) > 4:   # いちばん狭い空きから順につないで、4体に分ける
                k = min(range(len(cols) - 1), key=lambda i: cols[i + 1][0] - cols[i][1])
                cols[k:k + 2] = [(cols[k][0], cols[k + 1][1])]
            for c, (xa, xb) in enumerate(cols):
                bx0, by0, bx1, by1 = bbox(ink[ya:yb, xa:xb])
                save(crop(g, ink, xa + bx0, ya + by0, xa + bx1, ya + by1), f"{PREFIX[sheet]}-{names[r][c]}")
    (OUT / "sizes.json").write_text(json.dumps(SIZES, indent=1, sort_keys=True), encoding="utf-8")

if __name__ == "__main__":
    main(sys.argv[1])
