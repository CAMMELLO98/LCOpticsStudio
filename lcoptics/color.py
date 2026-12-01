"""From a transmission spectrum to the colour seen by the eye (sRGB).

The CIE 1931 colour-matching functions use the analytic multi-lobe Gaussian fit of
Wyman, Sloan & Shirley (JCGT, 2013). The light source is equal-energy white: a sample
that transmits everything (T = 1 at every wavelength) is rendered as pure white.
"""
import numpy as np

VISIBLE_NM = np.arange(400.0, 701.0, 10.0)

_XYZ_TO_RGB = np.array([[3.2406, -1.5372, -0.4986],
                        [-0.9689, 1.8758, 0.0415],
                        [0.0557, -0.2040, 1.0570]])


def _lobe(x, mu, s1, s2):
    s = np.where(x < mu, s1, s2)
    return np.exp(-0.5 * ((x - mu) / s) ** 2)


def cmf(lam_nm):
    """CIE 1931 x, y, z colour-matching functions, shape (L, 3)."""
    lam = np.asarray(lam_nm, float)
    x = 1.056 * _lobe(lam, 599.8, 37.9, 31.0) + 0.362 * _lobe(lam, 442.0, 16.0, 26.7) \
        - 0.065 * _lobe(lam, 501.1, 20.4, 26.2)
    y = 0.821 * _lobe(lam, 568.8, 46.9, 40.5) + 0.286 * _lobe(lam, 530.9, 16.3, 31.1)
    z = 1.217 * _lobe(lam, 437.0, 11.8, 36.0) + 0.681 * _lobe(lam, 459.0, 26.0, 13.8)
    return np.stack([x, y, z], axis=-1)


def _gamma(c):
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(np.maximum(c, 0), 1 / 2.4) - 0.055)


def spectrum_to_rgb(transmission, lam_nm, axis=0, exposure=1.0):
    """Spectra (wavelength along `axis`) -> sRGB values in [0, 1], wavelength axis replaced by 3."""
    weights = cmf(lam_nm) @ _XYZ_TO_RGB.T        # linear RGB contribution of each wavelength
    weights = weights / weights.sum(axis=0)      # equal-energy white -> (1, 1, 1)
    t = np.moveaxis(np.asarray(transmission, float), axis, -1)
    return _gamma(np.clip(exposure * (t @ weights), 0, 1))
