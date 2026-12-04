"""Physics checks: the numerical solver must agree with known closed-form results.

Run with `pytest` or simply `python tests/test_physics.py`.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from lcoptics import cell as C          # noqa: E402
from lcoptics import droplet as D       # noqa: E402
from lcoptics.color import VISIBLE_NM, spectrum_to_rgb   # noqa: E402
from lcoptics.materials import PRESETS  # noqa: E402

LC = PRESETS["5CB"]


def test_planar_cell_matches_closed_form():
    lam = VISIBLE_NM / 1000
    dn = LC.birefringence(lam, 25)
    for rubbing in (10.0, 30.0, 45.0):
        c = C.Cell(thickness_um=3.2, rubbing_deg=rubbing)
        layered = C.spectra(c, LC, 25, 3.2, layers=50)[:, 0]
        c.twist_deg = 1e-12                         # force the layered solver with many layers
        many = C.spectra(c, LC, 25, 3.2, layers=50)[:, 0]
        exact = C.planar_analytic(dn, 3.2, lam, np.radians(rubbing))
        assert np.allclose(layered, exact, atol=1e-9)
        assert np.allclose(many, exact, atol=1e-6)


def test_crossed_plus_parallel_is_one():
    c = C.Cell(thickness_um=4.0, rubbing_deg=25, twist_deg=70, field_tilt_deg=30)
    crossed = C.spectrum(c, LC, 25)
    c.crossed = False
    parallel = C.spectrum(c, LC, 25)
    assert np.allclose(crossed + parallel, 1.0, atol=1e-9)


def test_director_along_polarizer_is_dark():
    c = C.Cell(thickness_um=5.0, rubbing_deg=0.0)
    assert np.allclose(C.spectrum(c, LC, 25), 0.0, atol=1e-12)


def test_twisted_nematic_matches_gooch_tarry():
    lam_nm = 550.0
    dn = float(LC.birefringence(lam_nm / 1000, 25))
    for u in (0.5, 1.0, np.sqrt(3), 3.0):
        d = u * lam_nm / 1000 / (2 * dn)
        c = C.Cell(thickness_um=d, rubbing_deg=0.0, twist_deg=90.0)
        t = C.spectra(c, LC, 25, d, lam_nm=[lam_nm], layers=400)[0, 0]
        assert abs(t - C.gooch_tarry(u)) < 2e-3, (u, t, C.gooch_tarry(u))


def test_isotropic_above_clearing_point():
    c = C.Cell(thickness_um=5.0)
    assert np.allclose(C.spectrum(c, LC, LC.t_ni_c + 5), 0.0, atol=1e-12)
    assert LC.birefringence(0.55, 30) < LC.birefringence(0.55, 25)


def test_dispersion_blue_has_higher_index():
    n_o, n_e = LC.indices([0.45, 0.65])
    assert n_e[0] > n_e[1] and n_o[0] > n_o[1]


def test_white_and_black():
    assert np.allclose(spectrum_to_rgb(np.ones_like(VISIBLE_NM), VISIBLE_NM), 1.0, atol=1e-6)
    assert np.allclose(spectrum_to_rgb(np.zeros_like(VISIBLE_NM), VISIBLE_NM), 0.0, atol=1e-6)


def test_radial_droplet_has_fourfold_symmetry_and_dark_cross():
    img = D.render(D.Droplet("Radial", diameter_um=8), LC, 25, pixels=65, layers=30)
    assert np.allclose(img, np.rot90(img), atol=0.03)
    mid = img.shape[0] // 2
    assert img[mid].mean() < 0.02 and img[:, mid].mean() < 0.02   # director along the polarizers
    assert img.mean() > 0.1


def test_bipolar_droplet_dark_when_axis_along_polarizer():
    img = D.render(D.Droplet("Bipolar", diameter_um=8, axis_azimuth_deg=0), LC, 25, pixels=65, layers=30)
    mid = img.shape[0] // 2
    assert img[mid].mean() < 0.02            # the director in the midplane row is along x


def test_custom_material_reference_and_json():
    from lcoptics import materials as M
    u = M.Material("Mine", 1.502, 1.781, 104.0, b_o=0.0071, b_e=0.0152, lam_ref_um=0.633, t_ref_c=20.0, beta=0.24)
    n_o, n_e = u.indices(0.633, 20.0)                   # the entered values hold at the reference point
    assert abs(n_o - 1.502) < 1e-12 and abs(n_e - 1.781) < 1e-12
    assert u.birefringence(0.633, 60) < u.birefringence(0.633, 20) and u.birefringence(0.633, 105) == 0
    good, bad = M.loads(M.dumps([u]))
    assert good == [u] and bad == 0
    text = '{"materials": [{"name": "ok", "n_o": 1.5, "n_e": 1.6, "t_ni_c": 50}, {"name": "bad", "n_o": 5, "n_e": 1.6, "t_ni_c": 50}, {"n_o": 1}]}'
    good, bad = M.loads(text)
    assert [m.name for m in good] == ["ok"] and bad == 2
    assert good[0].lam_ref_um == 0.589 and good[0].beta == 0.2
    assert M.Material("x", 1.5, 1.6, 20.0).problem() is not None        # T_ref = 25 C above T_NI


if __name__ == "__main__":
    failed = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("PASS", name)
            except AssertionError as e:
                failed += 1
                print("FAIL", name, e)
    print("failed:", failed)
    sys.exit(1 if failed else 0)
