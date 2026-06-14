<p align="center">
  <img src="assets/hero.png" width="100%" alt="Filigree — an engine for discovering beautiful, abstract fractals">
</p>

<h3 align="center">Beautiful, abstract fractals — discovered by machine, shaped by hand.</h3>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.10+-4aa3ff.svg" alt="python">
  <img src="https://img.shields.io/badge/accelerated-numba-78dEEB.svg" alt="numba">
  <img src="https://img.shields.io/badge/license-MIT-1f9d55.svg" alt="MIT">
</p>

---

**Filigree** is a small, from-scratch fractal engine; a curated gallery of twelve original
fractals; and a real-time studio for exploring them. Every fractal here comes from a
*mechanism you can explain* — a deliberate combination of reflection, gating, twist, and
fold — not a lucky formula. Each one is documented with its exact map and the intuition
for **why** it looks the way it does.

It began as an attempt to grow our own version of Fable's *Mirage Set*: a map that slides
between the holomorphic Mandelbrot iteration and the anti-holomorphic Tricorn one, shearing
the escape boundary into long folded veils. From that single idea the gallery branched out
into lace, crystal, foam, and light.

<br>

## The gallery

<table>
  <tr>
    <td width="50%"><img src="assets/shots/veil_aurora.jpg" alt="veil_aurora"></td>
    <td width="50%"><img src="assets/shots/ship_antenna.jpg" alt="ship_antenna"></td>
  </tr>
  <tr>
    <td><b>veil_aurora</b> — a real-axis gate breaks left/right symmetry, fanning the shear into feathered blades.</td>
    <td><b>ship_antenna</b> — an absolute-value fold creases the plane every step into sharp self-similar arches.</td>
  </tr>
  <tr>
    <td><img src="assets/shots/mirage_classic.jpg" alt="mirage_classic"></td>
    <td><img src="assets/shots/region_eye.jpg" alt="region_eye"></td>
  </tr>
  <tr>
    <td><b>mirage_classic</b> — the whole Mirage Set, its boundary wrapped into a single shear-folded sheet.</td>
    <td><b>region_eye</b> — orientation flips each time the orbit crosses the unit circle, settling into an iris.</td>
  </tr>
</table>

<p align="center"><img src="assets/gallery_grid.jpg" width="100%" alt="the full gallery of twelve"></p>

> Twelve keepers across **veils, lace, crystalline, organic, and foam**, all rendered at 4K.
> The complete catalogue — exact formulas, parameters, view rectangles, and a few sentences
> of intuition for each — lives in **[DISCOVERIES.md](DISCOVERIES.md)**.

<br>

## How it works

A fractal here is built from three things: a **map**, a **way of coloring the orbit**, and a
**place to look**.

- **The engine** (`engine.py`) is a vectorized escape-time renderer with continuous (banding-free)
  iteration counts, orbit traps, derivative tracking for distance-estimate shading, and SSAA.
- **The novelty menu** (`formulas.py`) is a kit of *mechanisms*, not random coefficients:
  holomorphic ↔ anti-holomorphic **gate blends**, magnitude-dependent **phase twists**,
  **absolute-value folds**, complex **continuous exponents**, **memory** terms, and
  **region-switched** operators. The favorite — the teal lace on the banner above — is the
  *angle-gated blend*: `w = (1−s)z + s·z̄` with `s = β·½(1 + cos arg z)`.
- **Discovery** (`explore.py`) renders candidates, then auto-zooms onto the richest crop by
  measuring **Laplacian texture × boundary presence** — it ignores smooth ramps and lands on
  the filaments. Final curation is done by eye.
- **Speed** (`fastkernel.py`) is a Numba-JIT, multi-core, early-escape kernel for the studio
  family — **~100× faster** than the general engine, which is what makes the studio feel live.

<br>

## The studio

<p align="center"><i>tweak the map and the color in real time — click to recenter, scroll to zoom</i></p>

A little Flask app for shaping your own variations of the lace family. Sliders for the map
(`β`, `α`, exponent, gate, twist, even a Julia mode), the full color stack (palette, orbit-trap
source, shading, gamma, palette cycling), and one-click export up to 4K. Previews render in
about a tenth of a second.

```bash
pip install -r requirements.txt
python studio.py          # then open http://127.0.0.1:5000
```

<br>

## Re-create the gallery

```bash
python render_gallery.py          # renders all twelve keepers to gallery/ at 4K (parallel)
python render_gallery.py lace_argz veil_aurora   # or just a few
```

Every keeper's frozen recipe is in `gallery_specs.py`; machine-readable configs are in `configs/`.

<br>

## Layout

```
engine.py         vectorized escape-time engine (smooth count, traps, DE shading, SSAA)
formulas.py       the novelty menu — the mechanisms you can compose
shading.py        fields -> pixels (palettes, normalization, shading)
palettes.py       smooth, shiftable color ramps
explore.py        contact sheets + texture-aware auto-zoom
fastkernel.py     Numba JIT kernel for the studio family (~100x)
studio.py         the real-time Flask studio
gallery_specs.py  the twelve keepers, frozen
render_gallery.py parallel 4K renderer
DISCOVERIES.md    the catalogue: formula + intuition per keeper
PROMPT.md         the original working brief
gallery/          the twelve, at 4K
```

<br>

## Credits

Inspired by Fable's **Mirage Set**. Engine, gallery, and studio designed and built with
[Claude Code](https://claude.com/claude-code). Typography set in Lato.

Released under the [MIT License](LICENSE) — the images are yours to use; a credit is always kind.
