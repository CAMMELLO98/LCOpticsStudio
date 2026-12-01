"""Translations: the key is the Italian text. T("testo") returns it in the active language."""
import locale

LINGUE = {"it": "Italiano", "en": "English"}
_attiva = "it"


def imposta(l):
    global _attiva
    _attiva = l if l in LINGUE else "it"


def attuale():
    return _attiva


def di_sistema():
    try:
        s = (locale.getlocale()[0] or "").lower()
    except ValueError:
        s = ""
    return "it" if s.startswith("it") else "en"


def T(s):
    if _attiva == "it":
        return s
    return _D.get(s, s)


def num(x, k=2):
    t = f"{x:.{k}f}"
    return t if _attiva == "en" else t.replace(".", ",")


# one line per text: italiano | english
_TESTI = """
Cristallo liquido|Liquid crystal
Materiale|Material
Personalizzato|Custom
Temperatura di transizione T_NI|Clearing point T_NI
Temperatura|Temperature
Nematico. Birifrangenza a 550 nm: Δn = {dn}|Nematic. Birefringence at 550 nm: Δn = {dn}
Sopra la temperatura di transizione: liquido isotropo, Δn = 0 (nero tra polarizzatori incrociati)|Above the clearing point: isotropic liquid, Δn = 0 (dark between crossed polarizers)
Cella|Cell
Goccia|Droplet
Guida|Guide
Spessore d|Thickness d
Angolo del direttore col polarizzatore|Director angle to polarizer
Torsione lungo la cella|Twist across the cell
Pretilt sulle superfici|Pretilt at the plates
Inclinazione in più al centro (campo)|Extra tilt in the bulk (field)
Polarizzatori|Polarizers
Polarizzatori incrociati|Crossed polarizers
Polarizzatori paralleli|Parallel polarizers
Cella a cuneo (lo spessore cresce da sinistra a destra)|Wedge cell (thickness grows left → right)
Cuneo da|Wedge from
Cuneo fino a|Wedge to
Scala dei colori fino a|Colour chart up to
Salva immagine…|Save image…
A 550 nm:|At 550 nm:
ritardo|retardation
onde|waves
trasmissione|transmission
Lamina a mezz'onda a 550 nm|Half-wave plate at 550 nm
onda intera|full-wave
Spettro trasmesso|Transmitted spectrum
Lunghezza d'onda (nm)|Wavelength (nm)
Trasmissione|Transmission
Spessore (µm)|Thickness (µm)
Colori di interferenza di {m} a {t} °C|Interference colours of {m} at {t} °C
Configurazione|Configuration
Radiale|Radial
Preradiale|Pre-radial
Bipolare|Bipolar
Escaped radiale|Escaped radial
Diametro|Diameter
Direzione dell'asse (nel piano)|Axis direction (in plane)
Inclinazione dell'asse (fuori dal piano)|Axis tilt (out of plane)
Spostamento del difetto (preradiale)|Defect offset (pre-radial)
Rotazione del tavolino|Stage rotation
Qualità|Quality
Anteprima veloce|Fast preview
Alta qualità|High quality
Effetti della fotocamera (sfocatura e rumore)|Camera effects (blur and noise)
Calcolo in corso…|Computing…
Errore: {e}|Error: {e}
Salva immagine|Save image
Lingua|Language
Indice|Contents
Cerca nella guida…|Search the guide…
Salva la guida in PDF…|Save the guide as PDF…
Non trovato: {t}|Not found: {t}
Guida d'uso|User guide
Informazioni su LC Optics Studio|About LC Optics Studio
Versione {v}|Version {v}
Simulazione ottica di celle e gocce di cristallo liquido al microscopio polarizzatore.|Optical simulation of liquid-crystal cells and droplets under the polarizing microscope.
Sviluppato da {n}|Developed by {n}
Tutti i diritti riservati.|All rights reserved.
Chiudi|Close
Pronto|Ready
Salvato: {p}|Saved: {p}
Impossibile salvare: {e}|Could not save: {e}
"""

_D = {}
for _riga in _TESTI.strip().splitlines():
    _it, _en = _riga.split("|")
    _D[_it] = _en
