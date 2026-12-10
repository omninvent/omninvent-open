"""画屏幕平时的样子：时间、今天天气、室内温湿度。4800×3600 画，缩到 2400×1800（显示区 40.8×30.6 = 4:3）。"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 4800, 3600
img = Image.new("RGB", (W, H))
d = ImageDraw.Draw(img)
for y in range(H):                                  # 深蓝到近黑的竖向渐变
    t = y / H
    d.line([(0, y), (W, y)], fill=(int(18 + 6 * (1 - t)), int(26 + 14 * (1 - t)), int(44 + 30 * (1 - t))))

FONTS = ["/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/STHeiti Medium.ttc",
         "/Library/Fonts/Arial Unicode.ttf"]


def font(size):
    for f in FONTS:
        for idx in (5, 4, 3, 0):
            try:
                return ImageFont.truetype(f, size, index=idx)
            except Exception:
                continue
    return ImageFont.truetype("DejaVuSans-Bold.ttf", size)


def center(text, y, f, fill):
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, y), text, font=f, fill=fill)


# 主读数：时间
center("14:32", 260, font(1900), (244, 244, 240))

# 状态：太阳半遮云 + 天气
cx, cy = 1350, 2600
d.ellipse([cx - 230, cy - 330, cx + 230, cy + 130], fill=(255, 196, 64))
for dx, dy, r in ((-120, 120, 230), (160, 80, 280), (420, 150, 210)):
    d.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r], fill=(222, 228, 238))
d.text((2000, 2330), "多云  18°", font=font(520), fill=(230, 234, 240))

# 小字：室内温湿度（温度计 + 水滴）
f3 = font(300)
y3 = 3120
d.rounded_rectangle([1180, y3 + 10, 1240, y3 + 260], radius=30, fill=(255, 120, 96))
d.ellipse([1150, y3 + 200, 1270, y3 + 320], fill=(255, 120, 96))
d.text((1330, y3), "室内 23.5°", font=f3, fill=(190, 198, 210))
d.polygon([(2970, y3 + 20), (2900, y3 + 190), (3040, y3 + 190)], fill=(96, 176, 255))
d.ellipse([2900, y3 + 120, 3040, y3 + 300], fill=(96, 176, 255))
d.text((3110, y3), "湿度 46%", font=f3, fill=(190, 198, 210))

img.resize((2400, 1800), Image.LANCZOS).save(Path(__file__).parent / "screen.png")
print("ok")
