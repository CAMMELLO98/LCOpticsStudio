"""Liquid-crystal materials: refractive indices vs wavelength and temperature.

Model
-----
* Dispersion (Cauchy): n(lambda) = n(lambda_ref) + B * (1/lambda^2 - 1/lambda_ref^2), lambda in um.
* Temperature (Haller): the birefringence follows the order parameter,
  dn(T) = dn0 * (1 - T/T_NI)^beta, with T in kelvin.
  The average index <n> = (n_e + 2 n_o) / 3 is kept constant, so
  n_e = <n> + 2/3 dn and n_o = <n> - 1/3 dn. Above T_NI the liquid is isotropic (dn = 0).

n_o and n_e are given at a reference wavelength and temperature (589 nm and 25 C for the
presets). The preset values are indicative; the user can add materials with their own data,
which are stored as JSON (same format as LC Optics Pocket on Android).
"""
import json
from dataclasses import dataclass, replace

import numpy as np

LAMBDA_REF_UM = 0.589
T_REF_C = 25.0
BETA = 0.2
FORMATO = "lcoptics-materials"


@dataclass(frozen=True)
class Material:
    name: str
    n_o: float            # ordinary index at lam_ref_um, t_ref_c
    n_e: float            # extraordinary index at lam_ref_um, t_ref_c
    t_ni_c: float         # nematic-isotropic (clearing) temperature, C
    b_o: float = 0.0060   # Cauchy coefficient of n_o, um^2
    b_e: float = 0.0110   # Cauchy coefficient of n_e, um^2
    lam_ref_um: float = LAMBDA_REF_UM
    t_ref_c: float = T_REF_C
    beta: float = BETA    # Haller exponent

    def with_indices(self, n_o, n_e, t_ni_c):
        return replace(self, n_o=float(n_o), n_e=float(n_e), t_ni_c=float(t_ni_c))

    def _order(self, temp_c):
        t, tc = temp_c + 273.15, self.t_ni_c + 273.15
        return (1 - t / tc) ** self.beta if t < tc else 0.0

    def indices(self, lam_um, temp_c=T_REF_C):
        """(n_o, n_e) at the given wavelengths (um) and temperature (C)."""
        lam = np.asarray(lam_um, float)
        d = 1 / lam ** 2 - 1 / self.lam_ref_um ** 2
        no_ref, ne_ref = self.n_o + self.b_o * d, self.n_e + self.b_e * d
        mean = (ne_ref + 2 * no_ref) / 3
        ref = self._order(self.t_ref_c)
        scale = self._order(temp_c) / ref if ref > 0 else float(temp_c < self.t_ni_c)
        dn = (ne_ref - no_ref) * scale
        return mean - dn / 3, mean + 2 * dn / 3

    def birefringence(self, lam_um, temp_c=T_REF_C):
        n_o, n_e = self.indices(lam_um, temp_c)
        return n_e - n_o

    def is_nematic(self, temp_c):
        return temp_c < self.t_ni_c

    # --- JSON (shared with LC Optics Pocket) -------------------------------------------------
    def to_dict(self):
        return {"name": self.name, "n_o": self.n_o, "n_e": self.n_e,
                "lambda_ref_nm": round(self.lam_ref_um * 1000, 3), "t_ref_c": self.t_ref_c,
                "t_ni_c": self.t_ni_c, "b_o": self.b_o, "b_e": self.b_e, "beta": self.beta}

    @classmethod
    def from_dict(cls, d):
        m = cls(name=str(d["name"]).strip(), n_o=float(d["n_o"]), n_e=float(d["n_e"]),
                t_ni_c=float(d["t_ni_c"]), b_o=float(d.get("b_o", 0.0060)), b_e=float(d.get("b_e", 0.0110)),
                lam_ref_um=float(d.get("lambda_ref_nm", 589.0)) / 1000, t_ref_c=float(d.get("t_ref_c", T_REF_C)),
                beta=float(d.get("beta", BETA)))
        err = m.problem()
        if err:
            raise ValueError(f"{m.name or '?'}: {err}")
        return m

    def problem(self):
        """None if the values make sense, otherwise the Italian key of the message (see lingua)."""
        if not self.name:
            return "Manca il nome"
        if not (1.0 < self.n_o < 3.0 and 1.0 < self.n_e < 3.0):
            return "n_o e n_e devono essere tra 1 e 3"
        if not 0.3 <= self.lam_ref_um <= 2.0:
            return "La lunghezza d'onda di riferimento deve essere tra 300 e 2000 nm"
        if self.t_ref_c <= -273.0:
            return "Temperatura sotto lo zero assoluto"
        if self.t_ref_c >= self.t_ni_c:
            return "La temperatura di riferimento deve essere sotto T_NI"
        if not 0.05 <= self.beta <= 1.0:
            return "L'esponente β deve essere tra 0,05 e 1"
        if not (-0.05 <= self.b_o <= 0.1 and -0.05 <= self.b_e <= 0.1):
            return "I coefficienti di Cauchy devono essere tra -0,05 e 0,1 µm²"
        return None


def dumps(materials):
    return json.dumps({"format": FORMATO, "version": 1, "materials": [m.to_dict() for m in materials]},
                      ensure_ascii=False, indent=2)


def loads(text):
    """(valid materials, number of invalid entries) from a JSON text; also accepts a bare list.
    Raises ValueError if the text is not JSON or has no list of materials."""
    data = json.loads(text)
    items = data.get("materials") if isinstance(data, dict) else data
    if not isinstance(items, list):
        raise ValueError("no list of materials")
    good, bad = [], 0
    for d in items:
        try:
            good.append(Material.from_dict(d))
        except (ValueError, KeyError, TypeError, AttributeError):
            bad += 1
    return good, bad


PRESETS = {m.name: m for m in (
    Material("5CB", 1.531, 1.710, 35.3),
    Material("E7", 1.521, 1.737, 58.0, b_e=0.0125),
    Material("MBBA", 1.549, 1.764, 47.0, b_e=0.0130),
    Material("ZLI-1132", 1.493, 1.633, 72.0, b_e=0.0090),
    Material("MLC-6608 (low dn)", 1.476, 1.558, 90.0, b_o=0.0050, b_e=0.0070),
)}
