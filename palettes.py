"""Smooth palettes: each is a function t in [0,1] -> (r,g,b) in [0,1].

Built on the Inigo-Quilez cosine-palette form  c = a + b*cos(2pi*(d*t + e)),
which gives perceptually smooth, easily-shiftable gradients. Plus a couple of
hand-anchored ramps (blue/gold) keyed to the reference aesthetic.
"""

import numpy as np

TAU = 2.0 * np.pi


def _iq(t, a, b, d, e):
    t = np.asarray(t)[..., None]
    a, b, d, e = (np.asarray(x) for x in (a, b, d, e))
    return np.clip(a + b * np.cos(TAU * (d * t + e)), 0.0, 1.0)


def _ramp(t, stops):
    """Piecewise-linear ramp through (pos, rgb) stops, pos in [0,1] ascending."""
    t = np.asarray(t, np.float64)
    pos = np.array([s[0] for s in stops])
    cols = np.array([s[1] for s in stops], np.float64)
    out = np.empty(t.shape + (3,), np.float64)
    for k in range(3):
        out[..., k] = np.interp(t, pos, cols[:, k])
    return out


# --- the catalog -----------------------------------------------------------

def blue_gold(t):
    """Deep navy -> electric blue -> white-hot -> gold. The reference anchor."""
    return _ramp(t, [
        (0.00, (0.012, 0.020, 0.055)),
        (0.30, (0.043, 0.180, 0.560)),
        (0.55, (0.250, 0.520, 0.950)),
        (0.72, (0.880, 0.940, 1.000)),
        (0.85, (1.000, 0.820, 0.300)),
        (1.00, (0.620, 0.380, 0.050)),
    ])


def ice(t):
    """Black -> teal -> cyan -> white. Cold, filamentary."""
    return _ramp(t, [
        (0.00, (0.000, 0.000, 0.000)),
        (0.35, (0.020, 0.140, 0.180)),
        (0.65, (0.130, 0.620, 0.720)),
        (0.85, (0.560, 0.920, 0.970)),
        (1.00, (0.960, 0.995, 1.000)),
    ])


def ember(t):
    """Black -> oxblood -> orange -> pale yellow. Warm crystalline."""
    return _ramp(t, [
        (0.00, (0.000, 0.000, 0.000)),
        (0.30, (0.230, 0.030, 0.060)),
        (0.58, (0.760, 0.190, 0.040)),
        (0.80, (0.980, 0.620, 0.110)),
        (1.00, (1.000, 0.960, 0.780)),
    ])


def magma_cos(t):
    return _iq(t, [0.18, 0.06, 0.10], [0.55, 0.45, 0.55],
               [1.0, 1.0, 1.0], [0.00, 0.18, 0.40])


def aurora(t):
    """Black -> violet -> green -> gold. Organic."""
    return _ramp(t, [
        (0.00, (0.010, 0.000, 0.030)),
        (0.28, (0.260, 0.060, 0.420)),
        (0.52, (0.120, 0.520, 0.420)),
        (0.74, (0.560, 0.880, 0.380)),
        (1.00, (0.990, 0.900, 0.420)),
    ])


def mono_gold(t):
    return _ramp(t, [
        (0.00, (0.000, 0.000, 0.000)),
        (0.60, (0.430, 0.300, 0.060)),
        (0.85, (0.960, 0.760, 0.220)),
        (1.00, (1.000, 0.970, 0.860)),
    ])


CATALOG = {
    "blue_gold": blue_gold,
    "ice": ice,
    "ember": ember,
    "magma_cos": magma_cos,
    "aurora": aurora,
    "mono_gold": mono_gold,
}


def apply_palette(t, name="blue_gold", offset=0.0, cycles=1.0):
    """Map scalar field t in [0,1] through a palette, with phase offset and cycling."""
    pal = CATALOG[name]
    tt = np.mod(t * cycles + offset, 1.0)
    return pal(tt)
