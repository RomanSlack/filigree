"""Numba-JIT kernel for the gate_blend family (the studio's map). Per-pixel iteration
with early escape, parallelized across rows. ~100-1000x faster than the full-array
numpy engine for interactive preview. Produces the same fields shading.colorize wants.

gate_blend math, with z = x+iy:
  s = gate(z)                       # 0:absz  1:argz  2:rez
  w = (1-s)z + s·z̄  ==>  w = x + i·y·(1-2s)
  θ = twist(w)                      # 0:absw  1:argw  2:none
  z' = (w^p · e^{iθ}) + c
"""
import math
import numpy as np
from numba import njit, prange

GATE = {"absz": 0, "argz": 1, "rez": 2}
TWIST = {"absw": 0, "argw": 1, "none": 2}


@njit(parallel=True, fastmath=True, cache=True)
def _kernel(cx, cy, span, width, height, max_iter, R2,
            beta, alpha, power, gate_t, twist_t, plane, c_re, c_im, z0_re, z0_im):
    escaped = np.zeros((height, width), np.uint8)
    smooth = np.empty((height, width), np.float64)
    nesc = np.empty((height, width), np.float64)
    fz_re = np.empty((height, width), np.float64)
    fz_im = np.empty((height, width), np.float64)
    trap_pt = np.empty((height, width), np.float64)
    trap_x = np.empty((height, width), np.float64)
    trap_y = np.empty((height, width), np.float64)
    trap_circ = np.empty((height, width), np.float64)
    meanz = np.empty((height, width), np.float64)

    half_w = span * 0.5
    aspect = height / width
    half_h = half_w * aspect
    span_h = span * aspect
    ln2 = math.log(2.0)
    is_p2 = (power == 2.0)

    for j in prange(height):
        py = cy - half_h + (j / (height - 1)) * span_h
        for i in range(width):
            px = cx - half_w + (i / (width - 1)) * span
            if plane == 0:        # param plane: c varies, z0 fixed
                cr = px; ci = py
                zx = z0_re; zy = z0_im
            else:                 # dynamic plane: z0 varies, c fixed
                cr = c_re; ci = c_im
                zx = px; zy = py

            tp = 1e30; tx = 1e30; ty = 1e30; tc = 1e30; sumz = 0.0
            esc = 0; sm = float(max_iter); ne = float(max_iter)
            n = 0
            while n < max_iter:
                az2 = zx * zx + zy * zy
                if gate_t == 0:
                    s = beta / (1.0 + az2)
                elif gate_t == 1:
                    s = beta * 0.5 * (1.0 + math.cos(math.atan2(zy, zx)))
                else:
                    s = beta * 0.5 * (1.0 + math.tanh(zx))

                wx = zx
                wy = zy * (1.0 - 2.0 * s)

                if twist_t == 0:
                    th = alpha * math.tanh(math.sqrt(wx * wx + wy * wy))
                elif twist_t == 1:
                    th = alpha * math.sin(math.atan2(wy, wx))
                else:
                    th = 0.0
                pc = math.cos(th); ps = math.sin(th)

                if is_p2:
                    wpx = wx * wx - wy * wy
                    wpy = 2.0 * wx * wy
                else:
                    mod = wx * wx + wy * wy
                    r = mod ** (0.5 * power)
                    aa = math.atan2(wy, wx) * power
                    wpx = r * math.cos(aa)
                    wpy = r * math.sin(aa)

                zx = (wpx * pc - wpy * ps) + cr
                zy = (wpx * ps + wpy * pc) + ci

                azz = math.sqrt(zx * zx + zy * zy)
                if azz < tp: tp = azz
                ay = zy if zy >= 0.0 else -zy
                if ay < tx: tx = ay
                ax = zx if zx >= 0.0 else -zx
                if ax < ty: ty = ax
                dc = azz - 1.0
                if dc < 0.0: dc = -dc
                if dc < tc: tc = dc
                sumz += azz
                n += 1

                if zx * zx + zy * zy > R2:
                    esc = 1
                    if azz > 1.0:
                        sm = n - math.log(math.log(azz)) / ln2
                    else:
                        sm = float(n)
                    ne = float(n)
                    break

            escaped[j, i] = esc
            smooth[j, i] = sm
            nesc[j, i] = ne
            fz_re[j, i] = zx
            fz_im[j, i] = zy
            trap_pt[j, i] = tp
            trap_x[j, i] = tx
            trap_y[j, i] = ty
            trap_circ[j, i] = tc
            meanz[j, i] = sumz / ne
    return (escaped, smooth, nesc, fz_re, fz_im,
            trap_pt, trap_x, trap_y, trap_circ, meanz)


def render_fields(*, beta, alpha, gate, power, twist, center, span, width, height,
                  max_iter, escape_r=1e6, plane="param", c=None, z0=0.0):
    gate_t = GATE.get(gate, 1)
    twist_t = TWIST.get(twist, 0)
    plane_i = 0 if plane == "param" else 1
    c = c if c is not None else 0j
    z0 = complex(z0)
    out = _kernel(center[0], center[1], span, width, height, int(max_iter),
                  escape_r * escape_r, beta, alpha, float(power), gate_t, twist_t,
                  plane_i, c.real, c.imag, z0.real, z0.imag)
    (escaped, smooth, nesc, fz_re, fz_im,
     trap_pt, trap_x, trap_y, trap_circ, meanz) = out
    return {
        "escaped": escaped.astype(bool),
        "smooth": smooth,
        "n_esc": nesc,
        "final_z": fz_re + 1j * fz_im,
        "final_dz": np.ones((height, width), np.complex128),  # gate maps: no DE
        "trap_pt": trap_pt,
        "trap_x": trap_x,
        "trap_y": trap_y,
        "trap_circ": trap_circ,
        "mean_absz": meanz,
        "view": {"center": center, "span": span, "width": width, "height": height},
    }


def warmup():
    """Trigger JIT compilation once (a few seconds) so the first real render is fast."""
    render_fields(beta=1.7, alpha=0.7, gate="argz", power=2.0, twist="absw",
                  center=(0.0, 0.0), span=3.0, width=32, height=20, max_iter=50)
