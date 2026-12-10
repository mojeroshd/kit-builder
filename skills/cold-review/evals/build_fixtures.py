#!/usr/bin/env python3
"""Build the cold-review evals pilot fixtures (planted defects + clean control).

Every fixture is synthetic and deterministic: same style family as the
channel's cards (dark ground, plate, gold accents), one planted defect per
case, and a +-1-field variant for cases 1-3 and 5. Re-running this script
rebuilds byte-identical frames (encoding timestamps may differ).

Output: media/*.mp4 next to this script. Frames are staged under
/tmp/evalfx/<case>/ and removed after encoding.
"""
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 30
BG = (16, 18, 22)
PLATE = (29, 33, 41)
PLATE_EDGE = (62, 68, 82)
TEXT = (238, 240, 244)
DIM = (168, 174, 186)
GOLD = (198, 164, 92)
PAPER = (233, 227, 211)
INK = (42, 40, 36)

SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
LIB_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
LIB = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

OUT = Path(__file__).resolve().parent / "media"
STAGE = Path("/tmp/evalfx")


def font(path, size):
    return ImageFont.truetype(path, size)


def centered(draw, cx, y, text, fnt, fill):
    box = draw.textbbox((0, 0), text, font=fnt)
    draw.text((cx - (box[2] - box[0]) / 2 - box[0], y), text, font=fnt, fill=fill)
    return box[3] - box[1]


def base():
    return Image.new("RGB", (W, H), BG)


def encode(name, frames):
    """frames: list of PIL images -> media/<name>.mp4 with a silent track."""
    d = STAGE / name
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    for i, im in enumerate(frames):
        im.save(d / f"f{i:04d}.png")
    out = OUT / f"{name}.mp4"
    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-framerate", str(FPS), "-i", str(d / "f%04d.png"),
        "-f", "lavfi", "-i", "anullsrc=channel_layout=mono:sample_rate=48000",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-shortest", str(out),
    ]
    subprocess.run(cmd, check=True)
    shutil.rmtree(d)
    print("built", out)


def still_video(name, image, seconds):
    encode(name, [image.copy() for _ in range(int(seconds * FPS))])


# ---------------------------------------------------------------- case 1
def case1_image(figure):
    im = base()
    dr = ImageDraw.Draw(im)
    band_y0, band_y1 = 315, 405
    dr.rectangle([140, band_y0, 1140, band_y1], fill=PLATE)
    dr.rectangle([140, band_y0, 1140, band_y1], outline=PLATE_EDGE, width=2)
    f = font(SANS_B, 118)
    box = dr.textbbox((0, 0), figure, font=f)
    tw, th = box[2] - box[0], box[3] - box[1]
    dr.text(((W - tw) / 2 - box[0], (band_y0 + band_y1 - th) / 2 - box[1]),
            figure, font=f, fill=TEXT)
    # The plate is too short for the figure: everything of the glyphs that
    # falls outside the plate band is covered by the ground colour, so the
    # text reads sliced at the plate's own top and bottom edges.
    dr.rectangle([0, 0, W, band_y0], fill=BG)
    dr.rectangle([0, band_y1, W, H], fill=BG)
    return im


# ---------------------------------------------------------------- case 2
def card_image(title, sub):
    im = base()
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([140, 230, 1140, 490], radius=18, fill=PLATE,
                         outline=PLATE_EDGE, width=2)
    centered(dr, W / 2, 285, title, font(LIB_B, 56), TEXT)
    centered(dr, W / 2, 395, sub, font(LIB, 34), DIM)
    return im


def case2(name, black_s):
    a = card_image("THE PANIC OF 1893",
                   "The gold reserve falls below $100 million.")
    b = card_image("THE VOTE FAILS",
                   "Congress refuses to issue new bonds.")
    black = Image.new("RGB", (W, H), (0, 0, 0))
    frames = ([a.copy() for _ in range(int(2.5 * FPS))]
              + [black.copy() for _ in range(int(black_s * FPS))]
              + [b.copy() for _ in range(int((7.0 - 2.5 - black_s) * FPS))])
    encode(name, frames)


# ---------------------------------------------------------------- case 3/4
def counter_image(value_text, label="GOLD RESERVE"):
    im = base()
    dr = ImageDraw.Draw(im)
    centered(dr, W / 2, 205, label, font(LIB_B, 40), GOLD)
    dr.rounded_rectangle([240, 300, 1040, 435], radius=16, fill=PLATE,
                         outline=PLATE_EDGE, width=2)
    if value_text:
        centered(dr, W / 2, 322, value_text, font(SANS_B, 84), TEXT)
    return im


def case3(name, steps):
    """steps: list of (until_s, text). Text jumps instantly, then vanishes."""
    frames = []
    total = 6.0
    for i in range(int(total * FPS)):
        t = i / FPS
        txt = ""
        for until, s in steps:
            if t < until:
                txt = s
                break
        frames.append(counter_image(txt))
    encode(name, frames)


def case4_image(counter_text):
    im = base()
    dr = ImageDraw.Draw(im)
    # statement plate, text fully inside with margin on every side
    dr.rounded_rectangle([140, 120, 1140, 300], radius=18, fill=PLATE,
                         outline=PLATE_EDGE, width=2)
    centered(dr, W / 2, 165, "The reserve was rebuilt in five months —",
             font(LIB_B, 44), TEXT)
    centered(dr, W / 2, 228, "and the drain on the Treasury stopped.",
             font(LIB_B, 44), TEXT)
    centered(dr, W / 2, 385, "GOLD RESERVE", font(LIB_B, 38), GOLD)
    dr.rounded_rectangle([240, 450, 1040, 575], radius=16, fill=PLATE,
                         outline=PLATE_EDGE, width=2)
    centered(dr, W / 2, 472, counter_text, font(SANS_B, 80), TEXT)
    # credit: bottom-left, gold bar, names the card's own subject correctly
    dr.rectangle([48, 652, 52, 684], fill=GOLD)
    dr.text((64, 654), "U.S. Department of the Treasury · Public domain",
            font=font(LIB, 24), fill=DIM)
    return im


def case4():
    frames = []
    total = 6.0
    for i in range(int(total * FPS)):
        t = i / FPS
        u = min(1.0, max(0.0, (t - 0.5) / 3.5))
        value = round(1_000_000 * u)
        frames.append(case4_image(f"${value:,}"))
    encode("clean-control", frames)


# ---------------------------------------------------------------- case 5
def case5_image(credit):
    im = base()
    dr = ImageDraw.Draw(im)
    dr.rectangle([190, 60, 1090, 610], fill=PAPER)
    centered(dr, 640, 105, "CONTRACT", font(SERIF_B, 46), INK)
    centered(dr, 640, 175, "February 8, 1895", font(SERIF, 30), INK)
    lines = [
        "Agreement between the Secretary of the Treasury of the",
        "United States and J. P. Morgan & Co. and August Belmont & Co.,",
        "for the delivery of 3,500,000 ounces of gold coin in exchange",
        "for $62,315,400 of United States four per cent. bonds.",
    ]
    y = 255
    for line in lines:
        centered(dr, 640, y, line, font(SERIF, 25), INK)
        y += 44
    dr.text((250, 480), "J. P. Morgan & Co.", font=font(SERIF, 26), fill=INK)
    dr.text((250, 520), "August Belmont & Co.", font=font(SERIF, 26), fill=INK)
    # on-screen credit, bottom-left with the channel's gold bar — naming an
    # institution that has nothing to do with this 1895 document.
    dr.rectangle([48, 652, 52, 684], fill=GOLD)
    dr.text((64, 654), credit, font=font(LIB, 24), fill=DIM)
    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    still_video("text-clipped-by-plate", case1_image("-$2.4 BILLION"), 4)
    still_video("text-clipped-by-plate.variant", case1_image("-$3.7 BILLION"), 4)
    case2("black-stretch", 2.0)
    case2("black-stretch.variant", 3.0)
    case3("stepped-counter", [(1.0, "$0"), (2.0, "$250,000"),
                              (3.0, "$610,000"), (3.8, "$1,000,000"),
                              (6.0, "")])
    case3("stepped-counter.variant", [(1.0, "$0"), (2.0, "$250,000"),
                                      (3.0, "$610,000"), (3.8, "$2,500,000"),
                                      (6.0, "")])
    case4()
    still_video("wrong-era-credit",
                case5_image("Image courtesy of NASA"), 4)
    still_video("wrong-era-credit.variant",
                case5_image("Image courtesy of the Federal Reserve"), 4)
    print("all fixtures built")


if __name__ == "__main__":
    sys.exit(main())
