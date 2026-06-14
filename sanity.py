"""Sanity checks: render standards + reproduce the Mirage Set."""
import os
import engine
import shading
import formulas as F

os.makedirs("thumbs", exist_ok=True)

checks = [
    ("mandelbrot", F.mandelbrot(), dict(center=(-0.5, 0.0), span=3.2, plane="param"),
     dict(source="smooth", palette="blue_gold", shade="deriv")),
    ("tricorn", F.tricorn(), dict(center=(-0.25, 0.0), span=3.4, plane="param"),
     dict(source="smooth", palette="ice", shade="field")),
    ("burning_ship", F.burning_ship(), dict(center=(-0.5, -0.5), span=3.6, plane="param"),
     dict(source="smooth", palette="ember", shade="field")),
    ("mirage_full", F.mirage(0.55, 1.9), dict(center=(0.0, 0.0), span=4.0, plane="param"),
     dict(source="smooth", palette="blue_gold", shade="field")),
]

for name, f, view, color in checks:
    fields = engine.render_fields(f, width=700, height=500, max_iter=300,
                                  escape_r=1e6, **view)
    rgb = shading.colorize(fields, **color)
    sz = shading.save(rgb, f"thumbs/sanity_{name}.png")
    esc = fields["escaped"].mean()
    print(f"{name:14s} {sz}  escaped={esc:.3f}")
print("done")
