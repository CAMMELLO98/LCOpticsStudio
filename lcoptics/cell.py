"""Liquid-crystal cells between two glass plates.

The director lies at angle `rubbing_deg` from the polarizer on the first plate and rotates
by `twist_deg` across the thickness (0 = planar, 90 = twisted nematic). Its tilt out of the
plane is `pretilt_deg` at the plates plus `field_tilt_deg * sin(pi z / d)` in the bulk, which
mimics the reorientation produced by an applied voltage.
"""
from dataclasses import dataclass

import numpy as np

from .color import VISIBLE_NM, spectrum_to_rgb
from .optics import transmit


@dataclass
class Cell:
    thickness_um: float = 5.0
    rubbing_deg: float = 45.0
    twist_deg: float = 0.0
    pretilt_deg: float = 0.0
    field_tilt_deg: float = 0.0
    crossed: bool = True

    @property
    def uniform(self):
        return self.twist_deg == 0 and self.field_tilt_deg == 0

    def profile(self, layers):
        """Director azimuth and polar angle (from the light direction) in each layer."""
        z = (np.arange(layers) + 0.5) / layers
        phi = np.radians(self.rubbing_deg + self.twist_deg * z)
        tilt = np.radians(self.pretilt_deg + self.field_tilt_deg * np.sin(np.pi * z))
        return phi, np.pi / 2 - tilt

    def _layers(self, layers):
        return 1 if self.uniform else layers


def spectra(cell, material, temp_c, thickness_um, lam_nm=VISIBLE_NM, layers=60):
    """Transmission (L, n) for an array of thicknesses (um)."""
    d = np.atleast_1d(np.asarray(thickness_um, float))
    lam_um = np.asarray(lam_nm, float) / 1000
    n_o, n_e = material.indices(lam_um, temp_c)
    nz = cell._layers(layers)
    phi, theta = cell.profile(nz)
    phi = np.broadcast_to(phi[:, None], (nz, d.size))
    theta = np.broadcast_to(theta[:, None], (nz, d.size))
    analyzer = np.pi / 2 if cell.crossed else 0.0
    return transmit(phi, theta, d / nz, n_o, n_e, lam_um, 0.0, analyzer)


def spectrum(cell, material, temp_c, lam_nm=VISIBLE_NM, layers=60):
    return spectra(cell, material, temp_c, cell.thickness_um, lam_nm, layers)[:, 0]


def colors(cell, material, temp_c, thickness_um, layers=60):
    """sRGB colour (n, 3) seen through the microscope for each thickness."""
    return spectrum_to_rgb(spectra(cell, material, temp_c, thickness_um, VISIBLE_NM, layers), VISIBLE_NM)


def wedge_image(cell, material, temp_c, d_min_um, d_max_um, width=480, height=150):
    """Microscope view of a wedge cell whose thickness grows linearly from left to right."""
    d = np.linspace(d_min_um, d_max_um, width)
    row = colors(cell, material, temp_c, d)
    return np.broadcast_to(row[None], (height, width, 3)).copy(), d


def summary(cell, material, temp_c, lam_nm=550.0):
    """Key numbers at one wavelength."""
    lam_um = lam_nm / 1000
    n_o, n_e = (float(v) for v in material.indices(lam_um, temp_c))
    dn = n_e - n_o
    retardation_nm = dn * cell.thickness_um * 1000
    return {
        "n_o": n_o, "n_e": n_e, "dn": dn,
        "retardation_nm": retardation_nm,
        "order": retardation_nm / lam_nm,
        "half_wave_um": lam_um / (2 * dn) if dn > 0 else float("inf"),
        "full_wave_um": lam_um / dn if dn > 0 else float("inf"),
        "transmission": float(spectrum(cell, material, temp_c, [lam_nm])[0]),
    }


def planar_analytic(dn, thickness_um, lam_um, rubbing_rad, crossed=True):
    """Closed form for a uniform planar cell: T = sin^2(2a) sin^2(pi dn d / lambda)."""
    t = np.sin(2 * rubbing_rad) ** 2 * np.sin(np.pi * dn * thickness_um / lam_um) ** 2
    return t if crossed else 1 - t


def gooch_tarry(u):
    """90 degree twisted nematic between crossed polarizers (input parallel to the director)."""
    return 1 - np.sin(np.pi / 2 * np.sqrt(1 + u ** 2)) ** 2 / (1 + u ** 2)
