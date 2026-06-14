# Working Brief — "Discover Beautiful Abstract Fractals"

> Paste this whole file as the prompt (or run it via `/loop` / a Workflow) when you want me
> to work autonomously for a long stretch. It is written to be self-contained and to give
> success criteria strong enough that I can iterate without babysitting.

## Mission

Discover and render a curated gallery of **gorgeous, abstract, structurally novel fractals** —
in the spirit of Fable's "Mirage Set," but genuinely *our own*. Each keeper must be (a) visually
beautiful, (b) abstract/flowing rather than an obvious Mandelbrot clone, and (c) backed by a
*mechanism I can explain* — not a random formula that happened to look ok.

The bar: a stranger scrolling past should stop. And when they ask "what is this," there should
be a one-paragraph answer about *why* it looks that way.

## Definition of done

A `gallery/` of **at least 12 distinct keepers**, each with:
- a high-resolution render (**4K — 3840 px on the long edge — preferred; 2560 px is the hard
  minimum**, anti-aliased via SSAA),
- an entry in `DISCOVERIES.md`: name, exact iteration formula, all parameters, the
  view rectangle, the palette/shading used, and a 3-5 sentence intuition for *why the
  mechanism produces that look*,
- a reproducible config (re-running the engine on that config reproduces the image bit-for-bit
  modulo nondeterministic threading).

"Distinct" means different *mechanisms or regimes*, not 12 zooms of one set. Aim for variety:
some veil/shear, some filamentary, some organic/cellular, some crystalline.

## The engine to build first (foundation, ~half a day of the run)

Python + numpy, fully vectorized over the pixel grid. GPU optional (numba/cupy) — add only if a
render is too slow to iterate on; don't speculatively optimize. One clean module set:

- `engine.py` — grid setup, the iteration driver (takes a formula callback), escape handling,
  and the per-pixel outputs needed for good coloring:
  - **continuous (smooth) iteration count** — `n + 1 - log_b(log|z| / log(R))`, generalized for
    non-power-2 maps via the actual escape-rate;
  - **distance estimate** — track the derivative `dz/dc` (or `dz/dz0` for Julia-type) alongside
    `z`; gives clean filaments and enables shading;
  - **orbit traps** — point, line, and circle traps; also min-|z| and final-angle. These produce
    the flowing organic look in the reference images;
  - **interior data** — average |z|, trap value, or period detection so the "inside" isn't a
    dead black blob unless we want it.
- `shading.py` — turn the above into pixels:
  - smooth colormap lookup (perceptually even, cyclic) with palette cycling/offset;
  - **distance-estimate normal/Lambert shading** for the embossed 3-D veil look (reference img 2);
  - histogram equalization / log compression of escape times for balanced contrast;
  - SSAA (render 2-3× then box/Lanczos downsample) for clean edges.
- `palettes.py` — a handful of strong palettes (incl. a blue/gold like the reference), each a
  smooth function `t∈[0,1] → RGB`. Make them easy to phase-shift and remap.
- `formulas.py` — a library of iteration maps (see menu below), each a small pure function.
- `explore.py` — the autonomous loop (see below).

Verify the engine on a known target before trusting it: render a standard Mandelbrot and a
Tricorn; confirm they look correct. Then reproduce the **Mirage Set** from Fable's spec
(`wₙ = (1−sₙ)zₙ + sₙ z̄ₙ`, `sₙ = β/(1+|zₙ|²)`, phase factor `e^{iα·tanh|w|}`, `α=0.55, β=1.9`)
as a sanity check that our machinery can express that class of map. If ours doesn't look like the
reference, the bug is in the engine, not the math.

## The novelty menu (how to invent maps with *mechanisms*)

Don't brute-force random coefficients. Each candidate should be a deliberate combination of
*orientation*, *gating*, *memory*, *phase*, and *geometry*. Compose from these levers:

- **Holomorphic ↔ anti-holomorphic blends** — interpolate `z²` and `z̄²` by a state-dependent
  gate `s(z)` (Mirage's core trick). Vary the gate: `s(|z|)`, `s(arg z)`, `s(Re z)`, smooth-step
  vs. overshoot (`s>1`), etc.
- **Phase twists** — multiply by `e^{iθ}` where `θ = f(|z|, arg z, n)`. Twist concentrates detail
  wherever `θ` changes fastest; aim it at the escape boundary for curl, or at the interior for
  spirals.
- **Continuous exponent** — `z → |z|^d · e^{i·d·arg z} + c` with non-integer / complex `d`.
- **Memory terms** — Phoenix-style `z_{n+1} = z_n² + c + p·z_{n-1}`; the lag term shears structure.
- **Absolute-value folds** — Burning-Ship-style `(|Re z| + i|Im z|)²`, optionally rotated before
  folding so the symmetry axis isn't trivial.
- **Rational / Newton / Nova maps** — roots of novel polynomials; relaxation parameter; these give
  basin-boundary lace very unlike Mandelbrot.
- **Transcendental maps** — `sin`, `sinh`, `exp`, `λ·z·e^{-z}` — wild, foamy boundaries (escape
  test differs; handle carefully).
- **Conformal pre/post transforms** — apply a Möbius map or `tanh`/`arcsin` warp to `z` or to the
  parameter plane to re-frame familiar structure into unfamiliar geometry.
- **Per-region operator switching** — choose a different operator depending on which region the
  orbit is in (this is the most "alien" generator and the most likely to produce something new).

Both the **parameter plane** (Mandelbrot-style, `c` varies per pixel) and the **dynamical plane**
(Julia-style, fixed `c`, `z₀` varies) are fair game — Julia slices of a novel map are often more
beautiful than its parameter map, so always check both.

## The autonomous discovery loop (this is where most of the run goes)

Loop until "done" criteria are met:

1. **Propose** 6-12 candidates: pick a mechanism from the menu + a parameter regime + a plane.
   Keep a `log/tried.md` so we don't repeat dead ends and can chart what works.
2. **Thumbnail** each at low res (~500 px) with a default palette and a sensible auto-framed view
   (auto-center on the active boundary; pick a zoom where escaped/trapped fractions are both
   meaningful — neither all-black nor all-noise).
3. **Judge — actually look.** Read the thumbnail PNGs back and rate them honestly on:
   beauty, abstractness, structural richness, and novelty vs. standard sets. Cheap pre-filters
   (escape-fraction sanity, edge density, color entropy) can cull obvious duds *before* I spend a
   look, but the final call is visual, not a metric.
4. **Refine winners**: zoom into the most interesting boundary region; try the Julia slice; sweep
   the key parameter to find the sweet spot; try 2-3 palettes and shading modes; add DE shading.
5. **Promote** the best framing of each genuinely distinct winner to a full-res keeper; write its
   `DISCOVERIES.md` entry (formula + params + view + intuition).
6. Repeat, deliberately steering toward *unfilled variety buckets* (veil / filament / organic /
   crystalline) rather than more of whatever just worked.

Parallelism: exploration is embarrassingly parallel — rendering many candidates at once is a good
fit for a Workflow fan-out (render/score many, then I curate the survivors). Use it if available.

## Taste / aesthetic guardrails

- **Frame the detail, not the whole set.** The reference images are deep crops where one
  structure fills the frame. Whole-set "bug on white" shots are almost never keepers.
- **Restrained palettes.** 2-3 hues with a luminance ramp (the blue/gold is a great anchor) beats
  rainbow vomit. Let structure, not hue count, carry it.
- **Black is a color.** Negative space and a true-black ground (reference img 3) make filaments sing.
- **Smooth everything.** No iteration banding. If you see contour stair-steps, the smooth count or
  the palette mapping is wrong.
- **No kitsch.** No lens flares, no fake bloom, no "nebula" gradients. The math should look like it
  means it.

## Output layout

```
fractals/
  engine.py  shading.py  palettes.py  formulas.py  explore.py
  gallery/            # full-res keepers, named after the set
  thumbs/             # working thumbnails (can be gitignored later)
  configs/            # one reproducible config per keeper
  DISCOVERIES.md      # the catalog — the real deliverable, Fable-style writeups
  log/tried.md        # what was explored, what worked, what didn't
```

## Working rules

- Keep the engine simple and surgical (per my global CLAUDE.md): vectorized numpy, no speculative
  abstraction, no config framework — just functions and dicts.
- Commit progress to `DISCOVERIES.md` as I go so a long run is checkpointed, not all-or-nothing.
- When I find something exceptional, name it and write the intuition *immediately* while the
  mechanism is fresh — that paragraph is the point, not just the pixels.
- Stop and show the user the gallery once the done-criteria are met, or sooner if I hit something
  spectacular worth reacting to.

---
**Open knobs to confirm before kickoff** (sensible defaults chosen; override if you care):
Python+numpy (GPU only if needed) · keeper count 12 · long-edge 4K (3840 px), 2K min · anchor palette blue/gold
plus a few others · both parameter and dynamical planes in scope.
