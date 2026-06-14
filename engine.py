"""Core fractal iteration engine — vectorized over the pixel grid.

A *formula* is a callable `f(z, c) -> (z_new, dfdz, dfdc)` where:
  - z_new : next iterate (complex array)
  - dfdz  : holomorphic-ish derivative df/dz (complex array) or None
  - dfdc  : derivative df/dc (complex array/scalar) or None

If dfdz is None we skip analytic-derivative tracking and shading falls back to the
numerical gradient of the smooth field (see shading.py). The derivative is exact for
holomorphic maps and a perfectly serviceable surrogate for the rest — it only drives
the look, not any theorem.

Two planes:
  - "param"   : Mandelbrot-style. c varies per pixel, z0 fixed (usually 0). dz/dc.
  - "dynamic" : Julia-style. c fixed, z0 varies per pixel. dz/dz0.
"""

import numpy as np


def make_grid(center, span, width, height):
    """Complex coordinate grid. `span` is the width in complex units; height scales by aspect."""
    cx, cy = center
    aspect = height / width
    half_w = span / 2.0
    half_h = half_w * aspect
    xs = np.linspace(cx - half_w, cx + half_w, width)
    ys = np.linspace(cy - half_h, cy + half_h, height)
    re, im = np.meshgrid(xs, ys)
    return re + 1j * im


def iterate_tile(c, z0, formula, max_iter, escape_r, plane, traps):
    """Iterate one tile on full arrays, freezing pixels as they escape. Full-array
    iteration (rather than subsetting the live set) keeps memory-term maps correct and
    the code simple; escaped pixels are pinned so they never overflow."""
    shape = np.broadcast(c, z0).shape
    z = np.broadcast_to(z0, shape).astype(np.complex128).copy()
    c = np.broadcast_to(c, shape).astype(np.complex128).copy()

    if plane == "param":
        dz = np.zeros(shape, np.complex128)
    else:  # dynamic
        dz = np.ones(shape, np.complex128)

    escaped = np.zeros(shape, bool)
    smooth = np.zeros(shape, np.float64)
    n_esc = np.full(shape, max_iter, np.float64)
    final_dz = np.ones(shape, np.complex128)
    final_z = z.copy()

    # orbit traps
    trap_pt = np.full(shape, 1e30)       # min |z - trap_point|
    trap_x = np.full(shape, 1e30)        # min |Im z|  (line y=0)
    trap_y = np.full(shape, 1e30)        # min |Re z|  (line x=0)
    trap_circ = np.full(shape, 1e30)     # min ||z| - 1|
    sum_absz = np.zeros(shape)           # interior: mean |z|
    trap_point = 0.0 + 0.0j
    R2 = escape_r * escape_r
    if hasattr(formula, "reset"):
        formula.reset()

    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        for n in range(max_iter):
            live = ~escaped
            if not live.any():
                break
            znew, dfdz, dfdc = formula(z, c)
            # freeze escaped pixels (pin z so it can't overflow)
            znew = np.where(live, znew, z)
            if dfdz is not None:
                if plane == "param":
                    upd = dfdz * dz + (1.0 if dfdc is None else dfdc)
                else:
                    upd = dfdz * dz
                dz = np.where(live, upd, dz)
            z = znew

            if traps:
                az = np.abs(z)
                np.minimum(trap_pt, np.abs(z - trap_point), out=trap_pt, where=live)
                np.minimum(trap_x, np.abs(z.imag), out=trap_x, where=live)
                np.minimum(trap_y, np.abs(z.real), out=trap_y, where=live)
                np.minimum(trap_circ, np.abs(az - 1.0), out=trap_circ, where=live)
                sum_absz += np.where(live, az, 0.0)

            mag2 = z.real * z.real + z.imag * z.imag
            now_esc = live & ((mag2 > R2) | ~np.isfinite(mag2))
            if now_esc.any():
                mz = np.sqrt(np.maximum(mag2[now_esc], 1.0 + 1e-12))
                nu = np.log(np.log(mz)) / np.log(2.0)
                smooth[now_esc] = n + 1 - nu
                n_esc[now_esc] = n + 1
                final_dz[now_esc] = dz[now_esc]
                final_z[now_esc] = z[now_esc]
                escaped |= now_esc

    interior = ~escaped
    smooth[interior] = max_iter
    final_z[interior] = z[interior]
    final_dz[interior] = dz[interior]
    n_iter_safe = np.maximum(n_esc, 1.0)

    return {
        "escaped": escaped,
        "smooth": smooth,
        "n_esc": n_esc,
        "final_z": final_z,
        "final_dz": final_dz,
        "trap_pt": trap_pt,
        "trap_x": trap_x,
        "trap_y": trap_y,
        "trap_circ": trap_circ,
        "mean_absz": sum_absz / n_iter_safe,
        "max_iter": max_iter,
    }


def render_fields(formula, *, center, span, width, height, max_iter=400,
                  escape_r=1e6, plane="param", z0=0.0, c=None, traps=True,
                  tile_rows=256):
    """Render all per-pixel fields for a view. Tiled over rows to bound memory.

    plane="param":  grid is c; z0 is the fixed seed (scalar).
    plane="dynamic": grid is z0; c is the fixed parameter (scalar, required).
    """
    grid = make_grid(center, span, width, height)
    if plane == "param":
        c_grid = grid
        z0_grid = np.full(grid.shape, z0, np.complex128)
    else:
        if c is None:
            raise ValueError("dynamic plane requires c")
        c_grid = np.full(grid.shape, c, np.complex128)
        z0_grid = grid

    fields = None
    for r0 in range(0, height, tile_rows):
        r1 = min(r0 + tile_rows, height)
        out = iterate_tile(c_grid[r0:r1], z0_grid[r0:r1], formula,
                           max_iter, escape_r, plane, traps)
        if fields is None:
            fields = {k: (np.empty((height,) + v.shape[1:], v.dtype)
                          if isinstance(v, np.ndarray) else v)
                      for k, v in out.items()}
        for k, v in out.items():
            if isinstance(v, np.ndarray):
                fields[k][r0:r1] = v
    fields["view"] = {"center": center, "span": span,
                      "width": width, "height": height}
    return fields
