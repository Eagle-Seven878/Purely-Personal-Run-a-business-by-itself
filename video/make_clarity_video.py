"""Render the Business Clarity Blueprint kinetic-typography video (silent, 1280x720, 30fps).

Usage: python3 make_clarity_video.py out.mp4
"""
import subprocess, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 30
NAVY, GOLD, CREAM, MINT = (11, 31, 58), (242, 177, 52), (247, 241, 227), (61, 220, 151)
FD = "/usr/share/fonts/opentype/inter/"
def font(name, size): return ImageFont.truetype(FD + name, size)

def ease(x):  # easeOutCubic
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3

def wrap(draw, text, fnt, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur)
    return lines

def blend(c1, c2, a): return tuple(int(c1[i] * (1 - a) + c2[i] * a) for i in range(3))

# Each scene: duration, bg, list of blocks (text, font file, size, colour, delay)
SCENES = [
    (3.5, NAVY, "", [("Before you grow,", "Inter-Black.otf", 92, CREAM, 0.2),
                     ("ask these five questions.", "Inter-Bold.otf", 60, GOLD, 0.9)]),
    (3.0, GOLD, "1", [("How much cash does your business actually have?", "Inter-ExtraBold.otf", 66, NAVY, 0.3)]),
    (3.0, NAVY, "2", [("How much money do your customers owe you?", "Inter-ExtraBold.otf", 66, CREAM, 0.3)]),
    (3.0, GOLD, "3", [("How much does your business owe?", "Inter-ExtraBold.otf", 66, NAVY, 0.3)]),
    (3.0, NAVY, "4", [("What is your break-even point?", "Inter-ExtraBold.otf", 66, CREAM, 0.3)]),
    (3.0, GOLD, "5", [("How much does your business truly earn?", "Inter-ExtraBold.otf", 66, NAVY, 0.3)]),
    (4.0, NAVY, "", [("Growth without understanding your numbers", "Inter-Bold.otf", 54, CREAM, 0.2),
                     ("can expose your business to risk.", "Inter-Black.otf", 68, GOLD, 1.0)]),
    (4.0, CREAM, "", [("Business Clarity Blueprint", "Inter-Black.otf", 84, NAVY, 0.2),
                      ("Discover your profit potential before you scale.", "Inter-SemiBold.otf", 42, (70, 80, 100), 1.0)]),
    (6.0, NAVY, "", [("Message the word", "Inter-Bold.otf", 48, CREAM, 0.2),
                     ("CLARITY", "Inter-Black.otf", 150, GOLD, 0.6),
                     ("I am Coach Gilbert.", "Inter-SemiBold.otf", 40, CREAM, 1.6),
                     ("Know your numbers. Know your business. Know your next move.", "Inter-Medium.otf", 32, MINT, 2.3)]),
]
TOTAL = sum(s[0] for s in SCENES)
LEFT = 100

def render(scene_idx, t, scene_t0):
    dur, bg, num, blocks = SCENES[scene_idx]
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    fg_dark = bg in (GOLD, CREAM)
    # decorative mint bar growing along the bottom of each scene
    d.rectangle([0, H - 14, int(W * ease(t / dur)), H], fill=MINT if not fg_dark else NAVY)
    # big question number
    if num:
        a = ease(t / 0.4)
        c = blend(bg, NAVY if fg_dark else GOLD, a)
        d.text((LEFT, 90 - int(30 * (1 - a))), num, font=font("Inter-Black.otf", 220), fill=c)
        d.text((LEFT + 150, 160), "of 5" if False else "", font=font("Inter-Bold.otf", 30), fill=c)
    # vertical layout
    centered = not num
    total_h, laid = 0, []
    for text, fn, size, col, delay in blocks:
        fnt = font(fn, size)
        lines = wrap(d, text, fnt, W - 2 * LEFT)
        lh = int(size * 1.18)
        laid.append((lines, fnt, col, delay, lh))
        total_h += lh * len(lines) + 22
    y = (H - total_h) // 2 + (110 if num else 0)
    for lines, fnt, col, delay, lh in laid:
        a = ease((t - delay) / 0.55)
        for ln in lines:
            if a > 0:
                x = (W - d.textlength(ln, font=fnt)) // 2 if centered else LEFT
                x += int(0 if centered else -60 * (1 - a))
                d.text((x, y + int(40 * (1 - a))), ln, font=fnt, fill=blend(bg, col, a))
            y += lh
        y += 22
    # fade out at scene end
    fo = (t - (dur - 0.25)) / 0.25
    if fo > 0:
        img = Image.blend(img, Image.new("RGB", (W, H), bg), min(1, fo) * 0.0)
    return img

def main(out):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-f", "lavfi", "-i",
           f"anullsrc=r=44100:cl=stereo", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "18", "-c:a", "aac", "-t", str(TOTAL), out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(TOTAL * FPS)
    starts, acc = [], 0.0
    for s in SCENES: starts.append(acc); acc += s[0]
    for f in range(n):
        t = f / FPS
        i = max(k for k, s0 in enumerate(starts) if s0 <= t)
        p.stdin.write(render(i, t - starts[i], starts[i]).tobytes())
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "clarity.mp4")
