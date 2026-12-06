# -*- coding: utf-8 -*-
"""撮影した PNG を WebP にしてサイトに取り込む。

  python3 tools/images.py <撮影フォルダ>   # 中に <作品の slug>/<画面>.png がある

PC 画面（幅 2000px 以上の 2x 撮影）は幅 1600px、スマホ画面は幅 780px にそろえる。
assets/img/manifest.json に各画像の大きさと種類（pc / sp）を書く。
"""
import json
import pathlib
import sys

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEST = ROOT / "assets" / "img"
SRC_DIRS = {"worknote": "worknote", "tetra": "tetra", "question-box": "qbox", "numbered-ticket": "ticket"}


def main(src: pathlib.Path) -> None:
    manifest = {}
    for slug, folder in SRC_DIRS.items():
        out = DEST / slug
        out.mkdir(parents=True, exist_ok=True)
        for png in sorted((src / folder).glob("*.png")):
            im = Image.open(png).convert("RGB")
            device = "pc" if im.width >= 2000 else "sp"
            width = 1600 if device == "pc" else 780
            if im.width > width:
                im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
            target = out / f"{png.stem}.webp"
            im.save(target, "WEBP", quality=80, method=6)
            manifest[f"{slug}/{png.stem}"] = {"w": im.width, "h": im.height, "device": device}
    (DEST / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(manifest), "images")


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
