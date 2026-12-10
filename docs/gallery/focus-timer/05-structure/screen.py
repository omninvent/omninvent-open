"""画屏幕平时显示的画面：剩余分钟大数字 + 状态 + 一行小字。单色白/灰。"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 4800, 2400          # 发光区 29.42×14.7，约 2:1
img = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(img)


def font(size):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    raise SystemExit("找不到 DejaVuSans-Bold")


big, mid, small = font(1500), font(330), font(250)
d.text((300, 1180), "24", font=big, fill=255, anchor="lm")
d.text((2350, 1650), "min", font=mid, fill=170, anchor="lm")
# 右上：12 格进度圈（和灯环一样，亮 4 格）
cx, cy, r = 3950, 900, 520
for i in range(12):
    import math
    a = math.radians(-90 + i * 30)
    x, y = cx + r * math.cos(a), cy + r * math.sin(a)
    on = i < 4
    d.ellipse((x - 95, y - 95, x + 95, y + 95), fill=255 if on else 0, outline=255 if on else 110, width=28)
d.text((cx, cy), "FOCUS", font=font(170), fill=200, anchor="mm")
d.text((cx, 2000), "press to pause", font=font(200), fill=120, anchor="mm")
img.resize((2400, 1200), Image.LANCZOS).convert("RGB").save(os.path.join(HERE, "screen.png"))
print("ok")
