# Discoveries — a gallery of abstract fractals

Twelve curated keepers, each from a mechanism we can explain. All renders are 4K
(3840 px long edge) at 2× SSAA. Coordinates are `center` (complex-plane point) and
`span` (width of the view in complex units); `plane=param` means `c` varies per pixel
with seed `z₀=0`. Reproduce any image with `python3 promote_all.py <name>` (configs in
`configs/`, frozen coordinates in `gallery_specs.py`).

Common building block — the **gate blend**: given the current iterate `z`, form
`w = (1−s)·z + s·z̄` where `s` is a state-dependent *gate*, then iterate
`z ← w^p · e^{iθ} + c`. When `s=0` the step is the holomorphic `z^p` (orientation-
preserving, Mandelbrot-like); when `s=1` it is the anti-holomorphic `z̄^p` (orientation-
reversing, Tricorn-like). Letting `s` vary with the orbit makes the map *locally* slide
between the two, and the rotation `e^{iθ}` twists hardest where its argument changes
fastest. This is the engine behind the "veil" and "lace" pieces below, generalizing
Fable's Mirage Set.

---

## Veils & shear

### 1. `veil_bluegold` — Mirage gate, magnitude-gated
- **Formula:** `s = 1.9/(1+|z|²)`, `w = (1−s)z + s z̄`, `z ← w²·e^{i·0.55·tanh|w|} + c`
- **View:** center `(−0.520286, −0.505376)`, span `0.66667`, param plane
- **Palette / coloring:** `blue_gold`, orbit-trap (circle |z|=1) + field shading
- **Why it looks that way:** The magnitude gate `s>1` near the origin makes the orbit
  *overshoot* pure conjugation when it passes close to zero, so points are reflected by
  an amount that depends on how near the origin they swung. Neighboring pixels therefore
  get sheared by different amounts each pass — like dye dragged through a stirred fluid —
  and the circle orbit-trap paints each fold where the orbit grazed the unit circle,
  turning the shear history into stacked luminous veils.

### 2. `veil_aurora` — real-axis gate with argument twist
- **Formula:** `s = 1.4·½(1+tanh(Re z))`, `w = (1−s)z + s z̄`,
  `z ← w²·e^{i·0.9·sin(arg w)} + c`
- **View:** center `(0.520447, −0.276315)`, span `0.33333`, param plane
- **Palette / coloring:** `aurora`, orbit-trap (circle) + field shading
- **Why it looks that way:** Gating on `Re z` (not magnitude) breaks the left/right
  symmetry, so the conjugation strength ramps smoothly across the plane and the folds
  fan out into long leaf-like blades instead of concentric shells. The `sin(arg w)` twist
  reverses its rotation sense as the orbit crosses the imaginary axis, which is why the
  blades curl one way then counter-curl — the characteristic aurora ribboning.

### 3. `veil_ember` — magnitude gate, far southern lobe
- **Formula:** identical map to #1 (`β=1.9, α=0.55`), different region
- **View:** center `(−0.667857, −1.901786)`, span `0.30000`, param plane
- **Palette / coloring:** `ember`, orbit-trap (circle) + field shading
- **Why it looks that way:** Deep in a southern lobe the escape boundary is nearly
  one-dimensional, so the same shear mechanism produces a single dominant front of
  flame-like tongues rather than a field of veils. The ember palette maps the trap
  distance from char-black interior through oxblood to pale gold at the thinnest filaments,
  reading as molten flow.

### 4. `mirage_classic` — Fable's Mirage Set, whole-form
- **Formula:** `s = 1.9/(1+|z|²)`, `w = (1−s)z + s z̄`, `z ← w²·e^{i·0.55·tanh|w|} + c`
- **View:** center `(0, 0)`, span `3.2`, param plane
- **Palette / coloring:** `blue_gold`, orbit-trap (circle) + field shading
- **Why it looks that way:** Pulled back to the full set, the gate + twist mechanism
  wraps the entire boundary into a single shear-folded sheet with the orbit-trap veils
  draped over it. This is the reference object — included to anchor the family and show
  the mechanism at global scale before the deep crops above zoom into its skin.

## Lace & filaments

### 5. `lace_argz` — angle-gated blend (ribbons)
- **Formula:** `s = 1.7·½(1+cos(arg z))`, `w = (1−s)z + s z̄`,
  `z ← w²·e^{i·0.7·tanh|w|} + c`
- **View:** center `(−0.803715, 0.935150)`, span `0.33333`, param plane
- **Palette / coloring:** `ice`, continuous escape time + field shading
- **Why it looks that way:** The gate now depends on the *angle* of `z`, so the blend is
  maximal along one ray and vanishes along the opposite one. That angular modulation
  stretches the boundary into smooth swept ribbons (the gate is gentle there) separated
  by thin dark seams (where it snaps between holomorphic and anti-holomorphic), giving
  luminous threads on black.

### 6. `lace_woven` — angle-gated blend (basket weave)
- **Formula:** same map as #5 (`argz` gate, `β=1.7, α=0.7`), different region
- **View:** center `(−0.30, 0.92)`, span `0.26000`, param plane
- **Palette / coloring:** `blue_gold`, orbit-trap (circle) + field shading
- **Why it looks that way:** Where two angular ribbon families cross near a boundary
  cusp, their seams interleave into a regular over-under lattice. The circle orbit-trap
  records both families at once, so the crossings read as a woven blue-and-gold textile —
  order emerging from two superposed shear directions.

## Crystalline

### 7. `ship_antenna` — rotated absolute-value fold
- **Formula:** `z ← (|Re z| + i·|Im z|)² + c` (rotation angle 0), classic burning-ship fold
- **View:** center `(−1.752237, −0.023185)`, span `0.06250`, param plane
- **Palette / coloring:** `ember`, continuous escape time + field shading
- **Why it looks that way:** Taking absolute values of both components before squaring is
  a non-smooth fold: it creases the plane along both axes every iteration. Those creases
  stack into sharp self-similar "antenna" walls with hard right-angle structure utterly
  unlike the smooth Mandelbrot boundary — here lit as a copper canyon.

### 8. `ship_drips` — rotated fold, off-axis
- **Formula:** `z ← (|Re z'| + i·|Im z'|)² + c` with `z' = z·e^{i·0.9}` (pre-rotated by 0.9 rad)
- **View:** center `(0.149308, −0.771379)`, span `0.30000`, param plane
- **Palette / coloring:** `ice`, continuous escape time + field shading
- **Why it looks that way:** Rotating before the fold tilts the crease axes off the real
  and imaginary lines, so the right-angle masts shear into hanging stalactite "drips."
  The fold still quantizes structure into hard edges, but the broken axis-symmetry makes
  them drape downward — crystalline texture with gravity.

## Layered

### 9. `powd_rings` — complex continuous exponent
- **Formula:** `z ← |z|^d · e^{i·d·arg z} + c` with `d = 2 + 0.3i`
- **View:** center `(−1.359703, 0.790474)`, span `0.32000`, param plane
- **Palette / coloring:** `ember`, orbit-trap (circle) + field shading
- **Why it looks that way:** A complex exponent splits into a real part (raise the
  modulus to a power) and an imaginary part (rotate by an amount proportional to
  `log|z|`). That log-spiral rotation wraps the escape bands into nested rings whose
  spacing tightens toward the boundary, with the modulus power pinching them into the
  lobed blobs — a layered, onion-like structure.

## Organic

### 10. `region_eye` — region-switched operator
- **Formula:** `z' = z·e^{i·0.6}`; then `z ← z'² + c` if `|z|<1`, else `z ← z̄'² + c`
- **View:** center `(0, 0)`, span `3.6`, param plane
- **Palette / coloring:** `blue_gold`, orbit-trap (circle) + field shading
- **Why it looks that way:** A hard switch — holomorphic squaring inside the unit disk,
  anti-holomorphic outside — means orbits flip orientation every time they cross `|z|=1`.
  Trajectories that straddle the circle accumulate alternating reflections and settle into
  a concentric "iris," while the rotation by 0.6 rad tilts the petals, producing a single
  large organic eye ringed by veils.

### 11. `phoenix_param` — memory term
- **Formula:** `z_{n+1} = z_n² + c − 0.5·z_{n−1}` (Phoenix map; orbit carries one step of memory)
- **View:** center `(0, 0)`, span `2.8`, param plane
- **Palette / coloring:** `aurora`, orbit-trap (circle) + field shading
- **Why it looks that way:** The lag term `−0.5·z_{n−1}` couples each step to the previous
  one, so the dynamics are second-order: the orbit has momentum. That memory shears the
  set off the usual cardioid symmetry into a swept, off-center body with a soft eye, while
  the trap veils trail behind the motion like a wake.

## Foam

### 12. `sin_foam` — transcendental sine
- **Formula:** `z ← sin(z) + c` (escape radius 50; sine sends large |Im z| to infinity)
- **View:** center `(0.366496, 0.790819)`, span `0.60000`, param plane
- **Palette / coloring:** `ice`, continuous escape time
- **Why it looks that way:** `sin` is periodic along the real axis and grows exponentially
  along the imaginary axis, so the escape structure repeats horizontally and blows up
  vertically. Near the transition this packs space with countless nested bulbs and cells —
  a dense bubbly foam, the signature of transcendental (rather than polynomial) iteration.
