#!/usr/bin/env python3
"""Generate a radar chart PNG from a note's item scores.

Usage:
    python3 radar_chart.py scores.json

Input JSON:
    {
      "title": "小红书笔记审核雷达图",
      "subtitle": "总分 63/100 | 分发 23.75/30 | 互动 32.5/60",
      "items": [
        {"name": "标题信息量", "score": 5, "max": 10},
        ...
      ],
      "output": "radar.png"
    }

Each axis is plotted as score / max * 100. Missing items should be left out
and explained in the subtitle instead of being plotted as zero.
"""

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def load_font(size):
    candidates = [
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "C:/Windows/Fonts/msyh.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def draw(data):
    items = data["items"]
    n = len(items)
    if n < 3:
        raise ValueError("radar chart needs at least 3 items")

    width, height = 1000, 900
    image = Image.new("RGB", (width, height), "white")
    draw_ctx = ImageDraw.Draw(image)
    title_font = load_font(28)
    subtitle_font = load_font(17)
    label_font = load_font(16)

    draw_ctx.text((width // 2, 32), data.get("title", "审核雷达图"), font=title_font, fill=(20, 20, 20), anchor="mm")
    if data.get("subtitle"):
        draw_ctx.text((width // 2, 68), data["subtitle"], font=subtitle_font, fill=(90, 90, 90), anchor="mm")

    cx, cy, radius = width // 2, height // 2 + 40, 260
    angles = [-math.pi / 2 + 2 * math.pi * i / n for i in range(n)]

    for frac in (0.25, 0.5, 0.75, 1.0):
        points = [(cx + radius * frac * math.cos(a), cy + radius * frac * math.sin(a)) for a in angles]
        draw_ctx.polygon(points, outline=(210, 214, 220))
    for a in angles:
        draw_ctx.line([(cx, cy), (cx + radius * math.cos(a), cy + radius * math.sin(a))], fill=(210, 214, 220))

    values = []
    for item in items:
        mx = float(item.get("max", 1))
        score = float(item.get("score", 0))
        values.append(max(0.0, min(1.0, score / mx if mx else 0.0)))

    points = [(cx + radius * v * math.cos(a), cy + radius * v * math.sin(a)) for v, a in zip(values, angles)]
    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    overlay_draw.polygon(points, fill=(30, 110, 220, 70))
    overlay_draw.line(points + [points[0]], fill=(30, 110, 220, 230), width=3)
    for x, y in points:
        overlay_draw.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(30, 110, 220, 255))
    image = Image.alpha_composite(image.convert("RGBA"), overlay).convert("RGB")

    draw_ctx = ImageDraw.Draw(image)
    for a, item in zip(angles, items):
        lx = cx + (radius + 38) * math.cos(a)
        ly = cy + (radius + 38) * math.sin(a)
        c = math.cos(a)
        anchor = "mm" if abs(c) < 0.2 else ("lm" if c > 0 else "rm")
        label = f"{item['name']}\n{item.get('score', 0):g}/{item.get('max', 0):g}"
        draw_ctx.multiline_text((lx, ly), label, font=label_font, fill=(40, 40, 40), anchor=anchor, align="center", spacing=2)

    output = Path(data.get("output", "radar.png"))
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output)
    print(str(output))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: radar_chart.py scores.json", file=sys.stderr)
        sys.exit(1)
    payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    draw(payload)
