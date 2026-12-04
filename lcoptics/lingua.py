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
Nuovo…|New…
Modifica…|Edit…
Elimina|Delete
Altre azioni|More actions
Crea un materiale con i valori attuali|Create a material from the current values
Modifica il materiale scelto|Edit the selected material
Elimina il materiale scelto|Delete the selected material
Importa materiali…|Import materials…
Esporta materiali…|Export materials…
Importa materiali|Import materials
Esporta materiali|Export materials
Nuovo materiale|New material
Modifica materiale|Edit material
Nome|Name
es. Miscela del laboratorio|e.g. Lab mixture
n_o (indice ordinario)|n_o (ordinary index)
n_e (indice straordinario)|n_e (extraordinary index)
Lunghezza d'onda a cui valgono n_o e n_e|Wavelength of n_o and n_e
Temperatura a cui valgono n_o e n_e|Temperature of n_o and n_e
Avanzate: se non le conosci, lascia questi valori|Advanced: if you don't know them, keep these values
Dispersione di Cauchy B_o|Cauchy dispersion B_o
Dispersione di Cauchy B_e|Cauchy dispersion B_e
Esponente di Haller β|Haller exponent β
Salva|Save
Annulla|Cancel
Δn = {dn} a 550 nm e {t} °C|Δn = {dn} at 550 nm and {t} °C
Esiste già un materiale con questo nome|A material with this name already exists
Manca il nome|Enter a name
n_o e n_e devono essere tra 1 e 3|n_o and n_e must be between 1 and 3
La lunghezza d'onda di riferimento deve essere tra 300 e 2000 nm|The reference wavelength must be between 300 and 2000 nm
Temperatura sotto lo zero assoluto|Temperature below absolute zero
La temperatura di riferimento deve essere sotto T_NI|The reference temperature must be below T_NI
L'esponente β deve essere tra 0,05 e 1|The exponent β must be between 0.05 and 1
I coefficienti di Cauchy devono essere tra -0,05 e 0,1 µm²|Cauchy coefficients must be between -0.05 and 0.1 µm²
Eliminare «{n}»?|Delete “{n}”?
Importati {n} materiali.|Imported {n} materials.
Voci non valide ignorate: {n}.|Invalid entries skipped: {n}.
Esportati {n} materiali in {p}|Exported {n} materials to {p}
Non ci sono materiali personalizzati da esportare.|There are no custom materials to export.
File non valido: {e}|Invalid file: {e}
"""

_D = {}
for _riga in _TESTI.strip().splitlines():
    _it, _en = _riga.split("|")
    _D[_it] = _en
