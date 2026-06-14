"""Exploration harness: render candidate thumbnails and assemble contact sheets
for visual judging. A *spec* is a dict:

    dict(name=str, f=callable, view=dict(center,span,plane[,z0|c]),
         color=dict(...colorize kwargs...), max_iter=int, escape_r=float)
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import engine
import shading

for d in ("thumbs", "gallery", "configs", "log", "sheets"):
    os.makedirs(d, exist_ok=True)


def render_thumb(spec, size=480):
    view = dict(spec["view"])
    plane = view.get("plane", "param")
    aspect = spec.get("aspect", 1.5)
    w = size
    h = int(size / aspect)
    fields = engine.render_fields(
        spec["f"], width=w, height=h,
        max_iter=spec.get("max_iter", 320),
        escape_r=spec.get("escape_r", 1e6),
        center=view["center"], span=view["span"], plane=plane,
        z0=view.get("z0", 0.0), c=view.get("c", None))
    rgb = shading.colorize(fields, **spec.get("color", {}))
    stats = dict(escaped=float(fields["escaped"].mean()))
    return rgb, fields, stats


def save_thumb(spec, size=480, prefix="thumbs"):
    rgb, fields, stats = render_thumb(spec, size)
    path = f"{prefix}/{spec['name']}.png"
    shading.save(rgb, path)
    return path, stats


def contact_sheet(specs, path, size=380, cols=4, ssaa=1):
    """Render every spec to a thumbnail and tile into a labeled grid image."""
    tiles, labels, stats_all = [], [], {}
    for sp in specs:
        rgb, fields, stats = render_thumb(sp, size * ssaa)
        img = (np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8)
        im = Image.fromarray(img, "RGB")
        if ssaa > 1:
            im = im.resize((im.width // ssaa, im.height // ssaa), Image.LANCZOS)
        tiles.append(im)
        labels.append(f"{sp['name']}  esc={stats['escaped']:.2f}")
        stats_all[sp["name"]] = stats
        print(f"  {sp['name']:28s} esc={stats['escaped']:.3f}")
    if not tiles:
        return stats_all
    tw, th = tiles[0].size
    pad, lab = 6, 16
    rows = (len(tiles) + cols - 1) // cols
    W = cols * (tw + pad) + pad
    H = rows * (th + lab + pad) + pad
    sheet = Image.new("RGB", (W, H), (20, 20, 24))
    draw = ImageDraw.Draw(sheet)
    for i, (im, label) in enumerate(zip(tiles, labels)):
        r, cc = divmod(i, cols)
        x = pad + cc * (tw + pad)
        y = pad + r * (th + lab + pad)
        sheet.paste(im, (x, y))
        draw.text((x + 2, y + th + 2), label, fill=(210, 210, 215))
    sheet.save(path)
    print(f"-> {path}  ({W}x{H}, {len(tiles)} tiles)")
    return stats_all


def find_detail_box(spec, probe=420, zoom=4.0, source="smooth"):
    """Render the full view, find the sub-window of width span/zoom with the most
    boundary detail (local variance of the chosen field), return (center, span)."""
    from scipy.ndimage import uniform_filter, laplace
    view = dict(spec["view"])
    plane = view.get("plane", "param")
    aspect = spec.get("aspect", 1.5)
    w, h = probe, int(probe / aspect)
    fields = engine.render_fields(
        spec["f"], width=w, height=h, max_iter=spec.get("max_iter", 320),
        escape_r=spec.get("escape_r", 1e6), center=view["center"], span=view["span"],
        plane=plane, z0=view.get("z0", 0.0), c=view.get("c", None))
    f = fields.get(source, fields["smooth"]).astype(float)
    f = np.where(np.isfinite(f), f, 0.0)
    # rank-normalize so absolute scale of the field doesn't bias the metric
    order = f.ravel().argsort()
    rank = np.empty(f.size); rank[order] = np.linspace(0, 1, f.size)
    f = rank.reshape(f.shape)
    # texture (Laplacian) is ~0 on smooth ramps, high on filaments/veils/foam
    detail = np.abs(laplace(f))
    win = max(8, w // int(zoom))
    score = uniform_filter(detail, size=win, mode="constant")
    # prefer windows that actually contain boundary (mix of escaped & interior),
    # not pure exterior ramps — weight by local activity of the escape mask
    esc = fields["escaped"].astype(float)
    mix = uniform_filter(esc, size=win, mode="constant")
    presence = 1.0 - np.abs(mix - 0.5) * 1.4   # peak when ~half-and-half
    score = score * np.clip(presence, 0.15, 1.0)
    # avoid borders
    m = win // 2
    score[:m] = score[-m:] = 0
    score[:, :m] = score[:, -m:] = 0
    iy, ix = np.unravel_index(np.argmax(score), score.shape)
    half_w = view["span"] / 2
    half_h = half_w * aspect
    cx = view["center"][0] - half_w + (ix / (w - 1)) * view["span"]
    cy = view["center"][1] - half_h + (iy / (h - 1)) * (view["span"] * aspect)
    return (float(cx), float(cy)), view["span"] / zoom


def auto_zoom(spec, zoom=4.0, source="smooth", name=None, verbose=False):
    center, span = find_detail_box(spec, zoom=zoom, source=source)
    out = dict(spec)
    out["view"] = dict(spec["view"])
    out["view"]["center"] = center
    out["view"]["span"] = span
    if name:
        out["name"] = name
    if verbose:
        print(f"    [{out['name']}] center={center} span={span:.5f}")
    return out


def auto_zoom_iter(spec, total_zoom=8.0, stages=3, source="smooth",
                   name=None, verbose=False):
    """Zoom in stages, re-probing at each scale so fine detail stays resolved
    (single-shot zoom misses structure invisible at the coarse probe res)."""
    per = total_zoom ** (1.0 / stages)
    cur = dict(spec)
    cur["view"] = dict(spec["view"])
    for _ in range(stages):
        center, span = find_detail_box(cur, zoom=per, source=source)
        cur["view"] = dict(cur["view"])
        cur["view"]["center"] = center
        cur["view"]["span"] = span
    if name:
        cur["name"] = name
    if verbose:
        print(f"    [{cur['name']}] center={cur['view']['center']} "
              f"span={cur['view']['span']:.5f}")
    return cur


def promote(spec, long_edge=3840, ssaa=2, max_iter=None, prefix="gallery"):
    """Render a keeper at high resolution with SSAA and save to gallery/ + configs/."""
    aspect = spec.get("aspect", 1.5)
    w = long_edge * ssaa
    h = int(w / aspect)
    view = dict(spec["view"])
    plane = view.get("plane", "param")
    fields = engine.render_fields(
        spec["f"], width=w, height=h,
        max_iter=max_iter or spec.get("max_iter", 700),
        escape_r=spec.get("escape_r", 1e6),
        center=view["center"], span=view["span"], plane=plane,
        z0=view.get("z0", 0.0), c=view.get("c", None),
        tile_rows=384)
    rgb = shading.colorize(fields, **spec.get("color", {}))
    path = f"{prefix}/{spec['name']}.png"
    sz = shading.save(rgb, path, downsample=ssaa)
    print(f"promoted {spec['name']} -> {path} {sz}")
    return path, sz
