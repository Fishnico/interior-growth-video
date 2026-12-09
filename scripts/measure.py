#!/usr/bin/env python3
"""检查一组图的黑边宽度是否一致。

同一组的首尾帧如果黑边宽度不同，并排播放时画面会跳。生成前跑一遍。

示例：
  python measure.py a.png b.png
  python measure.py "输出目录/*.png"
"""
import glob
import os
import sys
from collections import defaultdict

import numpy as np
from PIL import Image

THRESHOLD = 8  # 低于此值视为纯黑


def content_box(path: str):
    im = Image.open(path).convert("RGB")
    a = np.array(im)
    mask = a.max(axis=2) > THRESHOLD
    cols = np.where(mask.any(axis=0))[0]
    rows = np.where(mask.any(axis=1))[0]
    if len(cols) == 0:
        return im.size, None
    return im.size, (int(cols.min()), int(cols.max()), int(rows.min()), int(rows.max()))


def main() -> None:
    paths = []
    for p in sys.argv[1:]:
        paths.extend(sorted(glob.glob(p)) or [p])
    if not paths:
        print("用法: python measure.py <图片路径或通配符>")
        return

    groups = defaultdict(list)
    for p in paths:
        size, box = content_box(p)
        if box is None:
            print(f"{p}: 全黑")
            continue
        x0, x1, y0, y1 = box
        w = x1 - x0 + 1
        # 同一空间的首尾帧文件名以「空间名_」开头，按它归组
        key = os.path.basename(p).split("_")[0]
        groups[key].append(w)
        print(f"{p}: {size[0]}x{size[1]}  content w={w}  x={x0}-{x1}  y={y0}-{y1}")

    bad = {k: sorted(set(v)) for k, v in groups.items() if len(set(v)) > 1}
    if bad:
        for k, ws in bad.items():
            print(f"\n[不一致] {k} 的 content 宽度有 {ws}，并排播放会跳")
        sys.exit(1)
    print("\n[一致] 同组内黑边宽度统一")


if __name__ == "__main__":
    main()
