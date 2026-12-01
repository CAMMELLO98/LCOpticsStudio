"""Nematic droplets dispersed in an isotropic medium, seen between polarizers.

The droplet (radius 1 in reduced units) is cut into thin layers along the light path. In each
point the director follows one of the classic configurations below; the Jones propagation then
gives the transmitted spectrum of every pixel, which is turned into a colour.
"""
from dataclasses import dataclass

import numpy as np

from .color import spectrum_to_rgb
from .optics import transmit

CONFIGURATIONS = ("Radial", "Pre-radial", "Bipolar", "Escaped radial")


def _unit(v):
    return v / (np.linalg.norm(v, axis=0, keepdims=True) + 1e-12)


def _vec(v):
    return np.reshape(np.asarray(v, float), (3,) + (1,) * 3)


def radial(r, center=(0.0, 0.0, 0.0)):
    """Point defect (hedgehog): the director points away from the centre."""
    return _unit(r - _vec(center))


def bipolar(r, axis=(1.0, 0.0, 0.0)):
    """Two surface defects at the poles; the director follows circles through them and is
    tangent to the droplet surface: n ~ (1 - x^2 + rho^2) a - 2 x rho."""
    a = _unit(_vec(axis))
    x = (r * a).sum(axis=0, keepdims=True)
    rho = r - x * a
    return _unit((1 - x ** 2 + (rho ** 2).sum(axis=0, keepdims=True)) * a - 2 * x * rho)


def escaped_radial(r, axis=(1.0, 0.0, 0.0), strength=1.5):
    """Radial at the surface, but near the centre the director escapes along an axis."""
    s = np.linalg.norm(r, axis=0, keepdims=True)
    return _unit(r + strength * (1 - s) * _unit(_vec(axis)))


@dataclass
class Droplet:
    configuration: str = "Radial"
    diameter_um: float = 10.0
    axis_azimuth_deg: float = 45.0      # direction of the bipolar / escape axis in the image plane
    axis_inclination_deg: float = 0.0   # tilt of that axis out of the image plane
    defect_offset: float = 0.6          # pre-radial: distance of the defect from the centre (0-1)
    stage_rotation_deg: float = 0.0     # rotation of the sample relative to the polarizers
    crossed: bool = True

    def axis(self):
        az, inc = np.radians(self.axis_azimuth_deg), np.radians(self.axis_inclination_deg)
        return np.cos(inc) * np.cos(az), np.cos(inc) * np.sin(az), np.sin(inc)

    def director(self, r):
        if self.configuration == "Radial":
            return radial(r)
        if self.configuration == "Pre-radial":
            az = np.radians(self.axis_azimuth_deg)
            return radial(r, (self.defect_offset * np.cos(az), self.defect_offset * np.sin(az), 0.0))
        if self.configuration == "Bipolar":
            return bipolar(r, self.axis())
        if self.configuration == "Escaped radial":
            return escaped_radial(r, self.axis())
        raise ValueError(self.configuration)


def render(droplet, material, temp_c, pixels=128, layers=40, lam_nm=np.arange(400.0, 701.0, 25.0),
           margin=1.15):
    """sRGB image (pixels, pixels, 3) of the droplet with some background around it."""
    t = np.linspace(-margin, margin, pixels)
    X, Y = np.meshgrid(t, -t)                        # y up, as in a microscope image
    half = np.sqrt(np.clip(1 - X ** 2 - Y ** 2, 0, None))
    k = (np.arange(layers) + 0.5) / layers
    Z = -half[None] + 2 * half[None] * k[:, None, None]
    r = np.stack([np.broadcast_to(X, Z.shape), np.broadcast_to(Y, Z.shape), Z])
    n = droplet.director(r)
    phi = np.arctan2(n[1], n[0])
    theta = np.arcsin(np.clip(np.sqrt(n[0] ** 2 + n[1] ** 2), 0, 1))
    dz_um = 2 * half * (droplet.diameter_um / 2) / layers
    lam_um = np.asarray(lam_nm, float) / 1000
    n_o, n_e = material.indices(lam_um, temp_c)
    rot = np.radians(droplet.stage_rotation_deg)     # rotating the stage = rotating the polarizers back
    analyzer = -rot + (np.pi / 2 if droplet.crossed else 0.0)
    spectra = transmit(phi, theta, dz_um, n_o, n_e, lam_um, -rot, analyzer)
    return spectrum_to_rgb(spectra, lam_nm)


def add_camera_effects(img, blur_px=1.0, noise=0.02, background=0.02, seed=0):
    """Optical blur, stray light and camera noise, for more realistic images."""
    from scipy.ndimage import gaussian_filter
    rng = np.random.default_rng(seed)
    out = gaussian_filter(img, (blur_px, blur_px, 0)) if blur_px > 0 else img
    out = out + background + rng.normal(0, noise, img.shape)
    return np.clip(out, 0, 1)
