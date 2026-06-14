"""Render the README hero: lace_argz banner + dark scrim + Apple-style typography."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import fastkernel, shading

os.makedirs("assets", exist_ok=True)
W, H = 2400, 1050
LATO = "/usr/share/fonts/truetype/lato/"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def font(name, size):
    return ImageFont.truetype(LATO + name, size)


def tracked(draw, xy, text, fnt, fill, track=0, anchor_left=True):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        w = draw.textlength(ch, font=fnt)
        x += w + track
    return x


# 1. render the lace_argz banner (fast kernel)
fk = fastkernel.render_fields(
    beta=1.7, alpha=0.7, gate="argz", power=2.0, twist="absw",
    center=(-0.815, 0.949), span=0.62, width=W, height=H, max_iter=520, plane="param")
rgb = shading.colorize(fk, source="smooth", palette="ice", shade="field",
                       norm="hist", shade_strength=0.5)
img = Image.fromarray((np.clip(rgb, 0, 1) * 255 + 0.5).astype("uint8"), "RGB").convert("RGBA")

# 2. dark scrim on the left for legibility (Apple-style gradient)
scrim = np.zeros((H, W), np.float32)
xv = np.linspace(0, 1, W)
# near-opaque for the left third, fading out by ~72% width
col = np.clip(1.0 - (xv - 0.30) / 0.42, 0, 1) ** 1.25
scrim[:] = 0.30 + col[None, :] * 0.66          # floor of 0.30 across the whole frame
# slight global bottom vignette
yv = np.linspace(0, 1, H)[:, None]
scrim = np.clip(scrim + (yv ** 3) * 0.10, 0, 0.96)
dark = Image.fromarray((scrim * 255).astype("uint8"), "L")
black = Image.new("RGBA", (W, H), (3, 5, 9, 255))
img = Image.composite(black, img, dark)

draw = ImageDraw.Draw(img)
mx = 150
WHITE = (244, 247, 250)
GRAY = (176, 188, 200)
TEAL = (120, 222, 235)

# 3. eyebrow
tracked(draw, (mx, 300), "PYTHON · NUMBA · A FRACTAL STUDIO",
        font("Lato-Bold.ttf", 23), TEAL, track=6)

# 4. title
title_f = font("Lato-Hairline.ttf", 188)
draw.text((mx - 6, 350), "Filigree", font=title_f, fill=WHITE)

# 5. subtitle (two lines)
sub_f = font("Lato-Light.ttf", 38)
draw.text((mx, 588), "An engine for discovering beautiful, abstract fractals —",
          font=sub_f, fill=GRAY)
draw.text((mx, 638), "and a live studio to shape them by hand.",
          font=sub_f, fill=GRAY)

# 6. formula nod (mono)
mono = ImageFont.truetype(MONO, 24)
draw.text((mx, 742), "z ← w² · e^{iα·tanh|w|} + c      w = (1−s)z + s·z̄",
          font=mono, fill=(110, 140, 160))
draw.text((mx, 742 + 38), "the angle-gated blend  ·  s = β·½(1+cos arg z)",
          font=mono, fill=(86, 112, 130))

img.convert("RGB").save("assets/hero.png")
print("wrote assets/hero.png", img.size)
