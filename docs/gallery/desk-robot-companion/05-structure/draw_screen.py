"""画脸屏平时的样子：一双大眼睛、小嘴、腮红，底下一个“在听”的小声波图标。显示区 240×280 竖屏。"""
import os
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 4114, 4800          # 先按大图画，再缩小
img = Image.new("RGB", (W, H), (10, 14, 26))
d = ImageDraw.Draw(img)
# 背景：上浅下深的竖向渐变
for y in range(H):
    t = y / H
    c = (int(16 - 8 * t), int(22 - 10 * t), int(40 - 16 * t))
    d.line([(0, y), (W, y)], fill=c)
# 眼睛的柔光
glow = Image.new("RGB", (W, H), (0, 0, 0))
gd = ImageDraw.Draw(glow)
eyes = [(W * 0.30, H * 0.42), (W * 0.70, H * 0.42)]
ew, eh = 720, 1250
for cx, cy in eyes:
    gd.rounded_rectangle([cx - ew / 2 - 80, cy - eh / 2 - 80, cx + ew / 2 + 80, cy + eh / 2 + 80], 420,
                         fill=(40, 140, 170))
glow = glow.filter(ImageFilter.GaussianBlur(160))
img = Image.blend(img, Image.composite(glow, img, glow.convert("L")), 0.7)
d = ImageDraw.Draw(img)
for cx, cy in eyes:
    d.rounded_rectangle([cx - ew / 2, cy - eh / 2, cx + ew / 2, cy + eh / 2], 360, fill=(170, 245, 250))
    d.ellipse([cx + 60, cy - eh / 2 + 170, cx + 260, cy - eh / 2 + 370], fill=(255, 255, 255))   # 高光
# 腮红
for cx, cy in eyes:
    d.ellipse([cx - 330, cy + eh / 2 + 140, cx + 330, cy + eh / 2 + 420], fill=(120, 60, 90))
# 小嘴：一段圆弧
d.arc([W / 2 - 330, H * 0.64, W / 2 + 330, H * 0.64 + 420], 20, 160, fill=(170, 245, 250), width=110)
# 底部“在听”状态：三条声波弧
bx, by = W / 2, H * 0.86
d.ellipse([bx - 70, by - 70, bx + 70, by + 70], fill=(110, 170, 190))
for k, r in enumerate((190, 330, 470)):
    for sgn in (1, -1):
        a0, a1 = (-40, 40) if sgn > 0 else (140, 220)
        d.arc([bx - r, by - r, bx + r, by + r], a0, a1, fill=(110, 170, 190), width=70)
img = img.resize((2057, 2400), Image.LANCZOS)
img.save(os.path.join(HERE, "screen.png"))
print(img.size)
