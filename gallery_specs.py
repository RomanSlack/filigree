"""Registry of keeper specs with frozen coordinates. The promotion target + the
source for DISCOVERIES.md. Each entry: bucket, mechanism blurb, full spec."""
import formulas as F


def col(palette, source="smooth", shade="field", **k):
    d = dict(palette=palette, source=source, shade=shade, norm="hist")
    d.update(k)
    return d


KEEPERS = {
    "veil_bluegold": dict(
        bucket="veil", aspect=1.6,
        f=F.gate_blend(beta=1.9, alpha=0.55, gate="absz"),
        view=dict(center=(-0.5202864, -0.5053763), span=0.66667, plane="param"),
        color=col("blue_gold", source="trap_circ"), max_iter=420),
    "veil_aurora": dict(
        bucket="veil", aspect=1.6,
        f=F.gate_blend(beta=1.4, alpha=0.9, gate="rez", twist="argw"),
        view=dict(center=(0.5204473, -0.2763146), span=0.33333, plane="param"),
        color=col("aurora", source="trap_circ"), max_iter=420),
    "ship_antenna": dict(
        bucket="crystalline", aspect=1.6,
        f=F.abs_fold(angle=0.0),
        view=dict(center=(-1.7522375, -0.0231855), span=0.0625, plane="param"),
        color=col("ember", source="smooth", shade="field"), max_iter=600),
    "ship_drips": dict(
        bucket="crystalline", aspect=1.6,
        f=F.abs_fold(angle=0.9),
        view=dict(center=(0.1493078, -0.7713787), span=0.30000, plane="param"),
        color=col("ice", source="smooth", shade="field"), max_iter=500),
    "powd_rings": dict(
        bucket="layered", aspect=1.6,
        f=F.power_d(2.0 + 0.3j),
        view=dict(center=(-1.3597028, 0.7904737), span=0.32000, plane="param"),
        color=col("ember", source="trap_circ"), max_iter=420),
    "region_eye": dict(
        bucket="organic", aspect=1.6,
        f=F.region_switch(angle=0.6),
        view=dict(center=(0.0, 0.0), span=3.6, plane="param"),
        color=col("blue_gold", source="trap_circ"), max_iter=420),
    "sin_foam": dict(
        bucket="foam", aspect=1.6,
        f=F.transcendental("sin", lam=1.0),
        view=dict(center=(0.3664963, 0.7908192), span=0.60000, plane="param"),
        color=col("ice", source="smooth"), max_iter=240, escape_r=50.0),
    "veil_ember": dict(
        bucket="veil", aspect=1.6,
        f=F.gate_blend(beta=1.9, alpha=0.55, gate="absz"),
        view=dict(center=(-0.6678572, -1.9017858), span=0.30000, plane="param"),
        color=col("ember", source="trap_circ"), max_iter=420),
    "mirage_classic": dict(
        bucket="veil", aspect=1.6,
        f=F.mirage(0.55, 1.9),
        view=dict(center=(0.0, 0.0), span=3.2, plane="param"),
        color=col("blue_gold", source="trap_circ"), max_iter=420),
    "lace_argz": dict(
        bucket="lace", aspect=1.6,
        f=F.gate_blend(beta=1.7, alpha=0.7, gate="argz"),
        view=dict(center=(-0.8037152, 0.9351495), span=0.33333, plane="param"),
        color=col("ice", source="smooth", shade="field"), max_iter=420),
    "lace_woven": dict(
        bucket="lace", aspect=1.6,
        f=F.gate_blend(beta=1.7, alpha=0.7, gate="argz"),
        view=dict(center=(-0.30, 0.92), span=0.26000, plane="param"),
        color=col("blue_gold", source="trap_circ"), max_iter=420),
    "phoenix_param": dict(
        bucket="organic", aspect=1.6,
        f=F.phoenix(p=-0.5),
        view=dict(center=(0.0, 0.0), span=2.8, plane="param"),
        color=col("aurora", source="trap_circ"), max_iter=400),
}
