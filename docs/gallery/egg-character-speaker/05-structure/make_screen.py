"""画圆屏平时显示的画面：角色表情 + 状态 + 一行小字。先画 4800，再缩到 2400。"""
import os, glob
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
S = 4800
img = Image.new("RGB", (S, S), (0, 0, 0))
d = ImageDraw.Draw(img)
# 背景：中心略亮的深色径向渐变
for i in range(60, 0, -1):
    r = S // 2 * i // 60
    c = int(10 + 26 * (1 - i / 60))
    d.ellipse([S // 2 - r, S // 2 - r, S // 2 + r, S // 2 + r], fill=(c, c, int(c * 1.25)))


def font(sz):
    pref = ["*Rounded*Bold*", "*NotoSansCJK*Bold*", "*WenQuanYi*", "*DejaVuSans-Bold*"]
    for p in pref:
        hits = glob.glob("/usr/share/fonts/**/" + p + ".tt*", recursive=True)
        if hits:
            return ImageFont.truetype(hits[0], sz)
    return ImageFont.truetype("DejaVuSans-Bold.ttf", sz)


# 主读数：一张很大的笑脸（两只圆眼 + 弯嘴 + 腮红）
eye = (240, 240, 245)
for cx in (S // 2 - 780, S // 2 + 780):
    d.rounded_rectangle([cx - 330, 1350, cx + 330, 2350], radius=330, fill=eye)
    d.ellipse([cx - 120 + 90, 1550, cx + 120 + 90, 1790], fill=(30, 30, 40))
d.arc([S // 2 - 520, 2050, S // 2 + 520, 2900], start=20, end=160, fill=eye, width=150)
for cx in (S // 2 - 1300, S // 2 + 1300):
    d.ellipse([cx - 230, 2450, cx + 230, 2700], fill=(232, 140, 84))
# 状态：声音条 + “在听”
f1 = font(330 if "CJK" in str(font(10).path) or "WenQuanYi" in str(font(10).path) else 300)
try:
    zh = "CJK" in font(10).path or "WenQuanYi" in font(10).path
except Exception:
    zh = False
status = "在听…" if zh else "Listening"
for k, h in enumerate([160, 300, 420, 300, 160]):
    x = S // 2 - 700 + k * 110
    d.rounded_rectangle([x, 3330 - h // 2, x + 60, 3330 + h // 2], radius=30, fill=(232, 140, 84))
d.text((S // 2 - 80, 3330), status, font=f1, fill=(235, 235, 240), anchor="lm")
# 小字一行
f2 = font(190)
d.text((S // 2, 3850), "小蛋 · 温柔模式" if zh else "Egg · gentle mode", font=f2, fill=(150, 150, 160), anchor="mm")
# 圆屏外面是黑的
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).ellipse([0, 0, S - 1, S - 1], fill=255)
out = Image.new("RGB", (S, S), (0, 0, 0))
out.paste(img, (0, 0), mask)
out.resize((2400, 2400), Image.LANCZOS).save(os.path.join(HERE, "screen.png"))
print("ok", zh)
