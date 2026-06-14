"""Turn engine fields into RGB images.

Coloring sources:
  - "smooth"  : continuous escape time (classic, banding-free)
  - "trap_*"  : orbit-trap distance (organic / flowing)
  - "mean_absz": interior average magnitude
Normalization: log-compress + optional histogram equalization for balanced contrast.
Shading: distance-estimate-ish normals from tracked derivative, OR numerical gradient
of the smooth field (universal fallback). Interior gets its own treatment.
"""

import numpy as np
from PIL import Image

import palettes


def _normalize(x, mode="hist", lo=1.0, hi=99.0, gamma=1.0):
    x = np.asarray(x, np.float64)
    finite = np.isfinite(x)
    if not finite.any():
        return np.zeros_like(x)
    if mode == "log":
        x = np.log1p(np.maximum(x - x[finite].min(), 0))
    a, b = np.percentile(x[finite], [lo, hi])
    if b - a < 1e-12:
        b = a + 1e-12
    t = np.clip((x - a) / (b - a), 0, 1)
    if mode == "hist":
        flat = t[finite].ravel()
        order = np.argsort(flat)
        ranks = np.empty_like(order, np.float64)
        ranks[order] = np.linspace(0, 1, len(flat))
        out = np.zeros_like(t)
        out[finite] = ranks
        t = out
    if gamma != 1.0:
        t = np.power(t, gamma)
    return t


def _normals_from_field(field):
    """Numerical surface normal from a scalar height field. Universal fallback."""
    gy, gx = np.gradient(field.astype(np.float64))
    nz = np.ones_like(field)
    norm = np.sqrt(gx * gx + gy * gy + 1.0)
    return gx / norm, gy / norm, nz / norm


def _normals_from_deriv(fields):
    """DE-style normal: direction of z/dz (the local conformal frame)."""
    z = fields["final_z"]
    dz = fields["final_dz"]
    with np.errstate(divide="ignore", invalid="ignore"):
        u = z / dz
    u = np.where(np.isfinite(u), u, 0)
    nx, ny = u.real, u.imag
    norm = np.sqrt(nx * nx + ny * ny) + 1e-12
    return nx / norm, ny / norm, np.ones_like(nx)


def lambert(nx, ny, nz, light_az=2.3, light_el=0.9, ambient=0.45):
    lx = np.cos(light_el) * np.cos(light_az)
    ly = np.cos(light_el) * np.sin(light_az)
    lz = np.sin(light_el)
    d = nx * lx + ny * ly + nz * lz
    return np.clip(ambient + (1 - ambient) * np.clip(d, 0, 1), 0, 1)


def colorize(fields, *, source="smooth", palette="blue_gold", norm="hist",
             gamma=1.0, offset=0.0, cycles=1.0, shade=None, shade_strength=0.55,
             interior_color=(0, 0, 0), invert=False, light_az=2.3, light_el=0.9):
    """Produce an HxWx3 float image in [0,1]."""
    escaped = fields["escaped"]
    interior = ~escaped

    if source == "smooth":
        raw = fields["smooth"]
    elif source.startswith("trap"):
        raw = fields[source]
    elif source == "mean_absz":
        raw = fields["mean_absz"]
    else:
        raw = fields[source]

    t = _normalize(raw, mode=norm, gamma=gamma)
    if invert:
        t = 1.0 - t
    rgb = palettes.apply_palette(t, palette, offset=offset, cycles=cycles)

    if shade:
        if shade == "deriv" and fields.get("final_dz") is not None:
            nx, ny, nz = _normals_from_deriv(fields)
        else:
            nx, ny, nz = _normals_from_field(_normalize(raw, "log"))
        lit = lambert(nx, ny, nz, light_az, light_el)
        lit = 1.0 - shade_strength * (1.0 - lit[..., None])
        rgb = rgb * lit

    ic = np.array(interior_color, np.float64)
    rgb[interior] = ic
    return np.clip(rgb, 0, 1)


def save(rgb, path, downsample=1):
    """Save image; downsample>1 does box-average SSAA (Lanczos for the last touch)."""
    img = (np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8)
    im = Image.fromarray(img, "RGB")
    if downsample > 1:
        w, h = im.size
        im = im.resize((w // downsample, h // downsample), Image.LANCZOS)
    im.save(path)
    return im.size
