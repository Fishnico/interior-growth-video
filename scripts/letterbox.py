#!/usr/bin/env python3
"""把图片统一成指定画幅：原样缩放后居中，四周补纯黑。

两种用法：
  1. 不指定 --content-width：整张图等比缩放后居中，上下或左右补黑。
  2. 指定 --content-width：先把图纵向裁到目标比例（保持宽度），再缩放到
     content-width x height，用于让同一组的首尾帧黑边宽度完全一致。

示例：
  python letterbox.py in.png out.png
  python letterbox.py in.png out.png --width 1920 --height 1080
  python letterbox.py in.png out.png --content-width 952
  python letterbox.py in.png out.png --content-width 952 --anchor bottom
"""
import argparse
from pathlib import Path

from PIL import Image


def fit(im: Image.Image, w: int, h: int) -> Image.Image:
    r = min(w / im.width, h / im.height)
    return im.resize((max(1, round(im.width * r)), max(1, round(im.height * r))), Image.LANCZOS)


def crop_to_width(im: Image.Image, cw: int, ch: int, anchor: str) -> Image.Image:
    target = cw / ch
    if im.width / im.height <= target:
        return im
    crop_h = round(im.width / target)
    surplus = im.height - crop_h
    if anchor == "top":
        top = 0
    elif anchor == "bottom":
        top = surplus
    else:
        top = surplus // 2
    return im.crop((0, top, im.width, top + crop_h))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--content-width", type=int, default=None)
    ap.add_argument("--anchor", choices=["top", "center", "bottom"], default="center")
    a = ap.parse_args()

    im = Image.open(a.src).convert("RGB")

    if a.content_width:
        im = crop_to_width(im, a.content_width, a.height, a.anchor)
        im = im.resize((a.content_width, a.height), Image.LANCZOS)
        cw, ch = a.content_width, a.height
    else:
        im = fit(im, a.width, a.height)
        cw, ch = im.size

    canvas = Image.new("RGB", (a.width, a.height), (0, 0, 0))
    canvas.paste(im, ((a.width - cw) // 2, (a.height - ch) // 2))

    Path(a.dst).parent.mkdir(parents=True, exist_ok=True)
    canvas.save(a.dst)
    print(f"{Path(a.dst).name}: content {cw}x{ch} on {a.width}x{a.height}, "
          f"bars {(a.width - cw) // 2}px each side")


if __name__ == "__main__":
    main()
