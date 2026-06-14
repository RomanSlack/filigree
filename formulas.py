"""Iteration maps. Each builder returns a callable f(z, c) -> (z_new, dfdz, dfdc).

dfdz/dfdc are the holomorphic derivative pieces used for DE-style shading. For
non-holomorphic maps (anything touching conj(z) or |.|) there is no single complex
derivative, so we return dfdz=None and shading falls back to the numerical gradient.
"""

import numpy as np


# --- standards (for sanity checks) ----------------------------------------

def mandelbrot():
    def f(z, c):
        return z * z + c, 2.0 * z, 1.0
    return f


def tricorn():
    def f(z, c):
        zc = np.conj(z)
        return zc * zc + c, None, None
    return f


def burning_ship():
    def f(z, c):
        zz = np.abs(z.real) + 1j * np.abs(z.imag)
        return zz * zz + c, None, None
    return f


def mirage(alpha=0.55, beta=1.9):
    """Fable's Mirage Set: holomorphic<->anti gate + magnitude-phase twist."""
    def f(z, c):
        s = beta / (1.0 + np.abs(z) ** 2)
        w = (1.0 - s) * z + s * np.conj(z)
        ph = np.exp(1j * alpha * np.tanh(np.abs(w)))
        return w * w * ph + c, None, None
    return f


# --- the novelty menu ------------------------------------------------------

def gate_blend(beta=1.5, alpha=0.5, gate="absz", power=2.0, twist="absw"):
    """Generalized Mirage: blend z^p and conj(z)^p via a state-dependent gate,
    then twist by a magnitude/phase-dependent rotation. The core 'veil' generator."""
    def gate_s(z):
        if gate == "absz":
            return beta / (1.0 + np.abs(z) ** 2)
        if gate == "argz":
            return beta * 0.5 * (1.0 + np.cos(np.angle(z)))
        if gate == "rez":
            return beta * 0.5 * (1.0 + np.tanh(z.real))
        return beta / (1.0 + np.abs(z) ** 2)

    def f(z, c):
        s = gate_s(z)
        w = (1.0 - s) * z + s * np.conj(z)
        if twist == "absw":
            ph = np.exp(1j * alpha * np.tanh(np.abs(w)))
        elif twist == "argw":
            ph = np.exp(1j * alpha * np.sin(np.angle(w)))
        else:
            ph = 1.0
        wp = w ** power if power == int(power) else \
            np.abs(w) ** power * np.exp(1j * power * np.angle(w))
        return wp * ph + c, None, None
    return f


def phase_twist(alpha=1.0, beta=0.0, power=2.0):
    """Holomorphic z^p but rotated by a magnitude-dependent phase: e^{i*alpha*|z|^... }."""
    def f(z, c):
        az = np.abs(z)
        theta = alpha * np.tanh(az) + beta * az
        ph = np.exp(1j * theta)
        zp = z ** 2 if power == 2 else np.abs(z) ** power * np.exp(1j * power * np.angle(z))
        return zp * ph + c, None, None
    return f


def power_d(d=2.0):
    """Continuous / complex exponent: z -> |z|^d e^{i d arg z} + c."""
    dd = complex(d)

    def f(z, c):
        az = np.abs(z)
        ang = np.angle(z)
        zp = np.exp(dd * (np.log(np.maximum(az, 1e-300)) + 1j * ang))
        # holomorphic derivative d*z^(d-1)
        zpm1 = np.exp((dd - 1) * (np.log(np.maximum(az, 1e-300)) + 1j * ang))
        return zp + c, dd * zpm1, 1.0
    return f


def phoenix(p=-0.5, power=2.0):
    """Memory term: z_{n+1} = z^p + c + p*z_{n-1}. The lag shears structure.
    Implemented by smuggling the previous z in the imaginary book-keeping is messy;
    instead we keep state via a closure reset per render call."""
    state = {"prev": None}

    def f(z, c):
        if state["prev"] is None or state["prev"].shape != z.shape:
            state["prev"] = np.zeros_like(z)
        zn = z * z + c + p * state["prev"]
        state["prev"] = z.copy()
        return zn, None, None
    f.reset = lambda: state.update(prev=None)
    return f


def abs_fold(angle=0.3, power=2.0):
    """Burning-ship-style fold, but rotate before folding so the axis isn't trivial."""
    rot = np.exp(1j * angle)

    def f(z, c):
        zr = z * rot
        zz = np.abs(zr.real) + 1j * np.abs(zr.imag)
        zp = zz * zz if power == 2 else np.abs(zz) ** power * np.exp(1j * power * np.angle(zz))
        return zp + c, None, None
    return f


def nova(relax=1.0, power=3.0):
    """Nova/Newton-relaxation on z^p - 1. Basin-boundary lace; c is an additive shift."""
    p = power

    def f(z, c):
        zp = z ** p
        num = zp - 1.0
        den = p * z ** (p - 1.0)
        with np.errstate(divide="ignore", invalid="ignore"):
            step = num / den
        znew = z - relax * step + c
        # derivative of z - relax*(z^p-1)/(p z^{p-1}) wrt z
        dfdz = 1.0 - relax * (1.0 - (p - 1.0) * (zp - 1.0) / (p * zp))
        return znew, dfdz, 1.0
    return f


def transcendental(kind="sin", lam=1.0):
    """Wild foamy boundaries. Note: these escape via large |Im z|; use small escape_r
    handling at the call site (we still threshold on |z|)."""
    def f(z, c):
        if kind == "sin":
            zn = lam * np.sin(z) + c
            return zn, lam * np.cos(z), 1.0
        if kind == "sinh":
            zn = lam * np.sinh(z) + c
            return zn, lam * np.cosh(z), 1.0
        if kind == "expz":
            e = np.exp(z)
            return c * e, c * e, e  # z -> c*e^z
        if kind == "lambda":   # lam * z * e^{-z}
            e = np.exp(-z)
            return lam * z * e + c, lam * e * (1 - z), 1.0
        raise ValueError(kind)
    return f


def conformal_wrap(inner, pre=None, post=None):
    """Compose a base map with a conformal warp on z before/after. Re-frames geometry."""
    base = inner

    def warp(w, kind):
        if kind is None:
            return w
        if kind == "tanh":
            return np.tanh(w)
        if kind == "invert":
            return 1.0 / (w + 1e-12)
        if kind == "asin":
            return np.arcsin(np.clip(w.real, -1, 1) + 1j * w.imag)
        return w

    def f(z, c):
        zp, _, _ = base(warp(z, pre), c)
        return warp(zp, post), None, None
    return f


def region_switch(angle=0.0):
    """Per-region operator switch: square where |z|<1, conj-square outside, rotated.
    The most 'alien' generator."""
    rot = np.exp(1j * angle)

    def f(z, c):
        inside = np.abs(z) < 1.0
        zr = z * rot
        sq = zr * zr
        cj = np.conj(zr) * np.conj(zr)
        zn = np.where(inside, sq, cj) + c
        return zn, None, None
    return f
