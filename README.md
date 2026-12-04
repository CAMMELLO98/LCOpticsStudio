# LC Optics Studio

A desktop app that simulates what liquid crystals look like under a polarizing microscope.
It computes the birefringence of a liquid crystal from its material parameters and temperature, the colour a cell of a given thickness shows between polarizers, and the textures of nematic droplets (radial, pre-radial, bipolar, escaped radial).

I work with liquid-crystal droplets and cells in the lab, and I wanted a tool to check quickly what we should expect to see for a given material, thickness or temperature. Everything here is computed from optics; no images are fitted or hard-coded.

![Cell tab](docs/cell_tab.png)

## What it does

**Cell tab**
- Planar, twisted and tilted cells (twist angle, pretilt, extra tilt in the bulk to mimic an applied field)
- Microscope view of a uniform cell or of a **wedge cell** whose thickness grows across the image
- Transmitted spectrum and the **interference colour chart** (Michel-Lévy) of the chosen material against thickness
- Key numbers at 550 nm: n_o, n_e, Δn, retardation Γ = Δn·d, half-wave and full-wave thickness

**Droplet tab**
- Director fields for radial, pre-radial (off-centre defect), bipolar and escaped-radial droplets
- Any diameter, axis orientation in 3D, stage rotation, crossed or parallel polarizers
- Optional camera effects (blur, stray light, noise) for more realistic images
- Rendering runs in a background thread, so the interface stays responsive

**Interface**
- Italian and English, switchable from the top-right corner without losing the current settings
- Built-in user guide (Guide tab) with search and PDF export, in both languages
- Windows installer: no Python needed (see *Packaging*)

**Materials**
- Presets for 5CB, E7, MBBA, ZLI-1132 and a low-birefringence mixture
- **Your own materials**: name, n_o and n_e at the wavelength and temperature where they were measured, clearing point, and optionally the Cauchy coefficients and the Haller exponent. They are saved, and can be exported and imported as JSON (same format as the Android app [LC Optics Pocket](https://github.com/CAMMELLO98/LCOpticsPocket))
- Dispersion with a Cauchy model and temperature dependence with the Haller law: Δn drops as the clearing point approaches and vanishes in the isotropic phase

![Droplet tab](docs/droplet_tab.png)

## How it works

1. **Material.** n_o and n_e at a reference wavelength and temperature (589 nm and 25 °C for the presets) are extended to any wavelength (Cauchy: n(λ) = n₀ + B(1/λ² − 1/λ₀²)) and to any temperature. The birefringence follows the order parameter, Δn(T) = Δn₀(1 − T/T_NI)^β with β ≈ 0.2 (adjustable per material), while the mean index stays constant.
2. **Director field.** The sample is cut into thin layers along the light path. In each layer the director is known: from the cell geometry (rubbing, twist, tilt profile) or from the droplet configuration. For example, the bipolar field is n ∝ (1 − x² + ρ²)·a − 2x·ρ, which is tangent to the droplet surface.
3. **Jones calculus.** Each layer acts as a uniaxial wave plate with effective index n_eff(θ) = n_o n_e / √(n_e² cos²θ + n_o² sin²θ). The polarization is propagated layer by layer for every pixel and wavelength at once (vectorized NumPy), and the analyzer gives the transmitted intensity.
4. **Colour.** The transmitted spectrum (400–700 nm) is converted to what the eye sees using the CIE 1931 colour-matching functions and the sRGB colour space.

## Tests

The solver is checked against closed-form results in [`tests/test_physics.py`](tests/test_physics.py):

- uniform planar cell: T = sin²(2α) sin²(πΔn d/λ)
- 90° twisted nematic cell: Gooch–Tarry formula
- energy conservation (crossed + parallel = 1)
- dark state above the clearing point
- four-fold symmetry and dark cross of radial droplets

```bash
python tests/test_physics.py      # or: pytest
```

## Running

```bash
pip install -r requirements.txt
python app.py
```

Python 3.10+, NumPy, SciPy, Matplotlib, PySide6.

## Packaging

`packaging/lcoptics.spec` builds a standalone Windows app with PyInstaller (`SRC` = project folder). `installa.ps1` / `Installa LC Optics Studio.bat` copy it to `%LOCALAPPDATA%\Programs` and create a desktop shortcut; the app has a `--autotest` switch used to check the packaged build on a clean PATH.

## Project structure

| File | Purpose |
|---|---|
| `lcoptics/materials.py` | Refractive indices vs wavelength and temperature, material presets |
| `lcoptics/optics.py` | Vectorized Jones propagation through a stack of birefringent layers |
| `lcoptics/color.py` | Spectrum → CIE XYZ → sRGB |
| `lcoptics/cell.py` | Cells: director profile, spectra, wedge image, closed-form checks |
| `lcoptics/droplet.py` | Droplet director fields and rendering |
| `lcoptics/lingua.py`, `lcoptics/manuale.py` | Translations (IT/EN) and built-in guide |
| `app.py` | PySide6 interface |

## Next steps

- Generate labelled datasets of synthetic droplets and train a PyTorch classifier on them
- Test the classifier on real microscope images (sim-to-real)
- Voltage-driven cells from the Frank elastic energy instead of an imposed tilt profile

## Notes

The material presets are indicative literature-style values; for precise work add your own material with measured or supplier data. The temperature model is simple: it is meant for trends, not for precise values near the transition.

© 2026 Lorenzo Fiorentini
