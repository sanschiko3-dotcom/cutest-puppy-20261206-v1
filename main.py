import math
import os
import struct
import zlib

W = H = 1024
pixels = bytearray(bytes((205, 228, 245)) * W * H)

SKY = (205, 228, 245)
GRASS = (168, 208, 138)
SUN = (250, 214, 110)
GOLD = (222, 184, 130)
GOLD_DARK = (190, 150, 95)
EAR = (150, 105, 65)
CREAM = (246, 228, 196)
SPOT = (170, 125, 80)
DARKBROWN = (70, 48, 32)
NOSE = (45, 32, 26)
TONGUE = (240, 140, 150)
WHITE = (255, 255, 255)
BALL = (220, 70, 70)
BONE = (250, 248, 240)


def rect(x, y, w, h, c):
    for j in range(max(0, y), min(H, y + h)):
        a = (j * W + max(0, x)) * 3
        n = max(0, min(W, x + w) - max(0, x))
        pixels[a:a + n * 3] = bytes(c) * n


def span(x0, x1, y, c):
    x0 = max(0, x0)
    x1 = min(W, x1)
    if x1 <= x0 or y < 0 or y >= H:
        return
    a = (y * W + x0) * 3
    pixels[a:a + (x1 - x0) * 3] = bytes(c) * (x1 - x0)


def disc(cx, cy, r, c):
    for y in range(max(0, cy - r), min(H, cy + r + 1)):
        dy = y - cy
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        span(cx - dx, cx + dx + 1, y, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        dy = (y - cy) / ry
        dx = int(rx * math.sqrt(max(0.0, 1.0 - dy * dy)))
        span(cx - dx, cx + dx + 1, y, c)


def line(x0, y0, x1, y1, c, w=2):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        t = i / n
        x = int(x0 + (x1 - x0) * t)
        y = int(y0 + (y1 - y0) * t)
        disc(x, y, w, c)


def arc(cx, cy, r, a0, a1, c, w=3):
    steps = max(8, int(r * (a1 - a0)))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        disc(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)), w, c)


# --- scene: sun, clouds, grass ---
disc(150, 130, 68, SUN)
ellipse(800, 110, 110, 32, WHITE)
ellipse(860, 92, 78, 26, WHITE)
ellipse(230, 230, 88, 24, WHITE)
rect(0, 820, W, H - 820, GRASS)
for gx in (120, 260, 700, 880):
    for k in range(3):
        line(gx + k * 14, 830, gx + k * 14 + 6, 800, (120, 170, 95), 3)

# --- butterfly ---
ellipse(790, 210, 26, 16, (250, 180, 200))
ellipse(830, 210, 26, 16, (250, 180, 200))
ellipse(792, 232, 20, 12, (250, 150, 180))
ellipse(828, 232, 20, 12, (250, 150, 180))
line(810, 205, 810, 245, DARKBROWN, 3)

# --- tail wagging on the left ---
for i in range(18):
    t = i / 17
    x = int(330 - 90 * t)
    y = int(730 - 120 * t * t - 30 * t)
    disc(x, y, int(44 - 12 * t), GOLD)
disc(232, 580, 30, CREAM)

# --- body, belly, head ---
ellipse(512, 710, 225, 185, GOLD)
ellipse(512, 740, 145, 130, CREAM)
disc(512, 385, 188, GOLD)

# --- floppy ears ---
ellipse(338, 400, 56, 118, EAR)
ellipse(686, 400, 56, 118, EAR)
ellipse(338, 420, 34, 78, (120, 84, 52))
ellipse(686, 420, 34, 78, (120, 84, 52))

# --- brown spot over the left eye ---
ellipse(436, 318, 78, 48, SPOT)

# --- muzzle, eyes, nose, tongue ---
ellipse(512, 452, 112, 72, CREAM)
disc(440, 362, 34, DARKBROWN)
disc(584, 362, 34, DARKBROWN)
disc(452, 350, 11, WHITE)
disc(596, 350, 11, WHITE)
ellipse(512, 428, 34, 24, NOSE)
arc(492, 452, 20, 0.15, 1.45, DARKBROWN)
arc(532, 452, 20, 1.7, 3.0, DARKBROWN)
ellipse(512, 486, 30, 42, TONGUE)
line(512, 462, 512, 512, (200, 110, 120), 2)

# --- front paws with toe lines ---
ellipse(420, 852, 72, 46, CREAM)
ellipse(604, 852, 72, 46, CREAM)
line(408, 830, 408, 870, DARKBROWN)
line(432, 830, 432, 870, DARKBROWN)
line(592, 830, 592, 870, DARKBROWN)
line(616, 830, 616, 870, DARKBROWN)

# --- red ball and bone on the grass ---
disc(268, 884, 48, BALL)
arc(268, 884, 30, 0.3, 2.0, WHITE, 4)
rect(736, 880, 78, 30, BONE)
disc(736, 880, 24, BONE)
disc(736, 910, 24, BONE)
disc(814, 880, 24, BONE)
disc(814, 910, 24, BONE)


def save():
    def chunk(k, v):
        return struct.pack("!I", len(v)) + k + v + struct.pack(
            "!I", zlib.crc32(k + v) & 0xFFFFFFFF
        )

    raw = b"".join(b"\0" + pixels[y * W * 3:(y + 1) * W * 3] for y in range(H))
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack("!2I5B", W, H, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "entry.png"), "wb") as f:
        f.write(png)


if __name__ == "__main__":
    save()
