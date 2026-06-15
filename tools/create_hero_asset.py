from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "purple-birthday-hero.png"
WIDTH = 2400
HEIGHT = 1400


def lerp(a: int, b: int, t: float) -> int:
    return round(a + (b - a) * t)


def blend(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(lerp(c1[i], c2[i], t) for i in range(3))


def draw_star(draw: ImageDraw.ImageDraw, x: float, y: float, r: float, fill: tuple[int, int, int, int]) -> None:
    points = [
        (x, y - r),
        (x + r * 0.22, y - r * 0.22),
        (x + r, y),
        (x + r * 0.22, y + r * 0.22),
        (x, y + r),
        (x - r * 0.22, y + r * 0.22),
        (x - r, y),
        (x - r * 0.22, y - r * 0.22),
    ]
    draw.polygon(points, fill=fill)


def draw_flower(draw: ImageDraw.ImageDraw, cx: float, cy: float, scale: float, color: tuple[int, int, int, int]) -> None:
    petal = 26 * scale
    for i in range(6):
        angle = math.tau * i / 6
        px = cx + math.cos(angle) * 22 * scale
        py = cy + math.sin(angle) * 22 * scale
        draw.ellipse((px - petal, py - petal * 0.65, px + petal, py + petal * 0.65), fill=color)
    draw.ellipse((cx - 15 * scale, cy - 15 * scale, cx + 15 * scale, cy + 15 * scale), fill=(250, 203, 111, 210))


def main() -> None:
    random.seed(26)

    top = (41, 12, 62)
    middle = (92, 38, 132)
    lower = (24, 75, 86)
    image = Image.new("RGB", (WIDTH, HEIGHT))
    pixels = image.load()
    for y in range(HEIGHT):
        t = y / (HEIGHT - 1)
        if t < 0.58:
            color = blend(top, middle, t / 0.58)
        else:
            color = blend(middle, lower, (t - 0.58) / 0.42)
        for x in range(WIDTH):
            side_vignette = abs(x / WIDTH - 0.68) * 0.24
            shade = max(0.0, 1.0 - side_vignette)
            pixels[x, y] = tuple(max(0, min(255, round(channel * shade))) for channel in color)

    base = image.convert("RGBA")

    ribbon = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ribbon, "RGBA")
    for index, color in enumerate([(255, 128, 177, 70), (111, 226, 211, 54), (248, 201, 112, 58)]):
        points = []
        for x in range(-180, WIDTH + 220, 40):
            wave = math.sin(x / 235 + index * 1.25) * 74
            y = 285 + index * 118 + wave + x * 0.09
            points.append((x, y))
        for width, alpha in [(82, 20), (42, color[3])]:
            rd.line(points, fill=(*color[:3], alpha), width=width, joint="curve")
    ribbon = ribbon.filter(ImageFilter.GaussianBlur(16))
    base.alpha_composite(ribbon)

    glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow, "RGBA")
    gd.ellipse((1180, 98, 1910, 828), fill=(255, 230, 185, 40))
    gd.ellipse((1330, 238, 1770, 678), fill=(255, 214, 143, 50))
    glow = glow.filter(ImageFilter.GaussianBlur(55))
    base.alpha_composite(glow)

    d = ImageDraw.Draw(base, "RGBA")
    for _ in range(150):
        x = random.randint(150, WIDTH - 120)
        y = random.randint(80, 800)
        r = random.choice([4, 5, 7, 9, 11])
        fill = random.choice([(255, 247, 219, 190), (255, 166, 206, 145), (136, 232, 222, 140)])
        draw_star(d, x, y, r, fill)

    for _ in range(42):
        x = random.randint(60, WIDTH - 60)
        y = random.randint(760, HEIGHT - 180)
        height = random.randint(170, 360)
        stem = (91, 184, 157, random.randint(85, 125))
        d.line((x, y, x + random.randint(-45, 45), y - height), fill=stem, width=random.randint(4, 8))
        draw_flower(
            d,
            x + random.randint(-45, 45),
            y - height,
            random.uniform(0.55, 1.15),
            random.choice([(237, 131, 180, 170), (191, 143, 255, 170), (255, 238, 188, 160)]),
        )

    # Cake and candles in the lower-right foreground.
    shadow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow, "RGBA")
    sd.ellipse((1510, 1078, 2260, 1238), fill=(4, 7, 14, 110))
    shadow = shadow.filter(ImageFilter.GaussianBlur(24))
    base.alpha_composite(shadow)

    d.rounded_rectangle((1550, 884, 2190, 1156), radius=52, fill=(255, 228, 234, 232))
    d.rounded_rectangle((1586, 808, 2154, 970), radius=48, fill=(116, 58, 151, 236))
    d.rectangle((1588, 918, 2152, 1004), fill=(251, 185, 213, 232))
    d.ellipse((1566, 765, 2174, 892), fill=(255, 247, 224, 235))
    d.arc((1566, 746, 2174, 914), start=0, end=180, fill=(253, 209, 120, 220), width=12)

    drip_color = (255, 238, 209, 230)
    for x, length in [(1640, 62), (1748, 38), (1882, 72), (2014, 50), (2112, 64)]:
        d.rounded_rectangle((x, 840, x + 32, 840 + length), radius=16, fill=drip_color)

    candle_xs = [1670, 1798, 1926, 2054]
    candle_colors = [(255, 126, 176), (129, 222, 213), (250, 205, 110), (205, 150, 255)]
    for x, color in zip(candle_xs, candle_colors):
        d.rounded_rectangle((x, 650, x + 42, 790), radius=18, fill=(*color, 242))
        for sy in range(665, 780, 26):
            d.line((x + 5, sy + 14, x + 37, sy - 2), fill=(255, 255, 255, 130), width=7)
        flame = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        fd = ImageDraw.Draw(flame, "RGBA")
        fd.ellipse((x - 26, 574, x + 68, 668), fill=(255, 200, 80, 80))
        fd.pieslice((x - 12, 586, x + 54, 674), start=205, end=515, fill=(255, 190, 58, 238))
        fd.pieslice((x + 1, 608, x + 42, 668), start=205, end=515, fill=(255, 248, 182, 242))
        flame = flame.filter(ImageFilter.GaussianBlur(0.4))
        base.alpha_composite(flame)

    # Soft dark foreground leaves for depth.
    leaf_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    ld = ImageDraw.Draw(leaf_layer, "RGBA")
    for _ in range(26):
        x = random.randint(-80, WIDTH + 80)
        y = random.randint(1060, HEIGHT + 40)
        size = random.randint(100, 220)
        ld.ellipse((x - size, y - size // 2, x + size, y + size // 2), fill=(12, 36, 45, 70))
    leaf_layer = leaf_layer.filter(ImageFilter.GaussianBlur(10))
    base.alpha_composite(leaf_layer)

    # Subtle texture avoids flat color banding.
    texture = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    td = ImageDraw.Draw(texture, "RGBA")
    for _ in range(9000):
        x = random.randrange(WIDTH)
        y = random.randrange(HEIGHT)
        alpha = random.randrange(4, 15)
        td.point((x, y), fill=(255, 255, 255, alpha))
    base.alpha_composite(texture)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    base.convert("RGB").save(OUT, quality=92, optimize=True)
    print(OUT)


if __name__ == "__main__":
    main()
