"""Jones-matrix propagation of polarized light through a stack of birefringent layers.

Each layer is a uniaxial slab whose optic axis is the local director. Light travels along z.
For a director at polar angle theta from z, the extraordinary wave sees the effective index

    n_eff = n_o n_e / sqrt(n_e^2 cos^2 theta + n_o^2 sin^2 theta)

and, relative to the ordinary wave, picks up the phase 2 pi (n_eff - n_o) dz / lambda.
The extraordinary axis lies along the projection of the director on the xy plane (azimuth phi).
"""
import numpy as np


def transmit(phi, theta, dz_um, n_o, n_e, lam_um, polarizer=0.0, analyzer=np.pi / 2):
    """Intensity behind the analyzer.

    phi, theta : arrays (Nz, *S), azimuth and polar angle (from z) of the director in each layer
    dz_um      : thickness of one layer, broadcastable to S
    n_o, n_e, lam_um : arrays (L,), indices at each wavelength
    polarizer, analyzer : transmission axes in radians (crossed = pi/2 apart)
    Returns an array (L, *S) with values in [0, 1].
    """
    phi, theta = np.asarray(phi, float), np.asarray(theta, float)
    lam = np.atleast_1d(np.asarray(lam_um, float))
    spatial = phi.shape[1:]
    shape = (lam.size,) + (1,) * len(spatial)
    no, ne, lam = (np.asarray(v, float).reshape(shape) for v in (n_o, n_e, lam))
    k_dz = 2 * np.pi * np.asarray(dz_um, float) / lam           # (L, *S)
    ex = np.full((lam.size,) + spatial, np.cos(polarizer), complex)
    ey = np.full((lam.size,) + spatial, np.sin(polarizer), complex)
    for p, t in zip(phi, theta):
        s2 = np.sin(t) ** 2
        n_eff = no * ne / np.sqrt(ne ** 2 * (1 - s2) + no ** 2 * s2)
        half = 0.5 * k_dz * (n_eff - no)
        c, s = np.cos(p), np.sin(p)
        a = (c * ex + s * ey) * np.exp(-1j * half)              # extraordinary component
        b = (-s * ex + c * ey) * np.exp(1j * half)              # ordinary component
        ex, ey = c * a - s * b, s * a + c * b
    return np.abs(np.cos(analyzer) * ex + np.sin(analyzer) * ey) ** 2
