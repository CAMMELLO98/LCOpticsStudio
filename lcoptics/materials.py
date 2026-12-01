"""Liquid-crystal materials: refractive indices vs wavelength and temperature.

Model
-----
* Dispersion (Cauchy): n(lambda) = n(589 nm) + B * (1/lambda^2 - 1/0.589^2), lambda in um.
* Temperature (Haller): the birefringence follows the order parameter,
  dn(T) = dn0 * (1 - T/T_NI)^beta, with T in kelvin and beta ~ 0.2.
  The average index <n> = (n_e + 2 n_o) / 3 is kept constant, so
  n_e = <n> + 2/3 dn and n_o = <n> - 1/3 dn. Above T_NI the liquid is isotropic (dn = 0).

The preset values are indicative (about 25 C, 589 nm) and can be edited in the app.
"""
from dataclasses import dataclass, replace

import numpy as np

LAMBDA_REF_UM = 0.589
T_REF_C = 25.0
BETA = 0.2


@dataclass(frozen=True)
class Material:
    name: str
    n_o: float            # ordinary index at 589 nm, 25 C
    n_e: float            # extraordinary index at 589 nm, 25 C
    t_ni_c: float         # nematic-isotropic (clearing) temperature, C
    b_o: float = 0.0060   # Cauchy coefficient of n_o, um^2
    b_e: float = 0.0110   # Cauchy coefficient of n_e, um^2

    def with_indices(self, n_o, n_e, t_ni_c):
        return replace(self, n_o=float(n_o), n_e=float(n_e), t_ni_c=float(t_ni_c))

    def _order(self, temp_c):
        t, tc = temp_c + 273.15, self.t_ni_c + 273.15
        return (1 - t / tc) ** BETA if t < tc else 0.0

    def indices(self, lam_um, temp_c=T_REF_C):
        """(n_o, n_e) at the given wavelengths (um) and temperature (C)."""
        lam = np.asarray(lam_um, float)
        d = 1 / lam ** 2 - 1 / LAMBDA_REF_UM ** 2
        no_ref, ne_ref = self.n_o + self.b_o * d, self.n_e + self.b_e * d
        mean = (ne_ref + 2 * no_ref) / 3
        ref = self._order(T_REF_C)
        scale = self._order(temp_c) / ref if ref > 0 else float(temp_c < self.t_ni_c)
        dn = (ne_ref - no_ref) * scale
        return mean - dn / 3, mean + 2 * dn / 3

    def birefringence(self, lam_um, temp_c=T_REF_C):
        n_o, n_e = self.indices(lam_um, temp_c)
        return n_e - n_o

    def is_nematic(self, temp_c):
        return temp_c < self.t_ni_c


PRESETS = {m.name: m for m in (
    Material("5CB", 1.531, 1.710, 35.3),
    Material("E7", 1.521, 1.737, 58.0, b_e=0.0125),
    Material("MBBA", 1.549, 1.764, 47.0, b_e=0.0130),
    Material("ZLI-1132", 1.493, 1.633, 72.0, b_e=0.0090),
    Material("MLC-6608 (low dn)", 1.476, 1.558, 90.0, b_o=0.0050, b_e=0.0070),
)}
