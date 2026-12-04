"""LC Optics Studio: desktop app to explore liquid-crystal cells and droplets under polarized light."""
import sys
import traceback
from dataclasses import replace

import numpy as np
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtCore import QObject, QRunnable, QSettings, Qt, QThreadPool, QTimer, Signal
from PySide6.QtGui import QIcon, QImage, QPixmap, QTextCursor
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox,
                               QFileDialog, QFormLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                               QMainWindow, QMenu, QMessageBox, QPushButton, QSizePolicy, QSlider, QTabWidget,
                               QTextBrowser, QToolButton, QVBoxLayout, QWidget)

from lcoptics import ANNO, APP_NAME, RISORSE, SVILUPPATORE, __version__
from lcoptics import cell as C
from lcoptics import droplet as D
from lcoptics import lingua, manuale
from lcoptics.color import spectrum_to_rgb
from lcoptics.lingua import T, num
from lcoptics import materials as M
from lcoptics.materials import PRESETS

CUSTOM = "custom"
ICONA = str(RISORSE / "icon.ico")
NOMI_CONF = {"Radial": "Radiale", "Pre-radial": "Preradiale", "Bipolar": "Bipolare",
             "Escaped radial": "Escaped radiale"}


def impostazioni():
    return QSettings("LorenzoFiorentini", "LCOpticsStudio")


def to_pixmap(rgb):
    a = np.ascontiguousarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8))
    h, w, _ = a.shape
    return QPixmap.fromImage(QImage(a.data, w, h, 3 * w, QImage.Format_RGB888).copy())


def spin(name, lo, hi, value, step, decimals=2, suffix=""):
    s = QDoubleSpinBox(objectName=name)
    s.setDecimals(decimals)
    s.setRange(lo, hi)
    s.setSingleStep(step)
    s.setSuffix(suffix)
    s.setValue(value)
    s.setKeyboardTracking(False)
    return s


def combo(name, items):
    c = QComboBox(objectName=name)
    for text, data in items:
        c.addItem(text, data)
    return c


class ImageView(QLabel):
    """Shows an image scaled to the available space, keeping its proportions."""

    def __init__(self, min_h=200):
        super().__init__(alignment=Qt.AlignCenter)
        self.setMinimumHeight(min_h)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setStyleSheet("background:#111; border-radius:6px;")
        self._pix = None

    def show_rgb(self, rgb):
        self._pix = to_pixmap(rgb)
        self._rescale()

    def _rescale(self):
        if self._pix:
            self.setPixmap(self._pix.scaled(self.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._rescale()


def save_image(parent, image, default_name):
    if image is None:
        return
    path, _ = QFileDialog.getSaveFileName(parent, T("Salva immagine"), default_name, "PNG (*.png)")
    if path:
        ok = to_pixmap(image).save(path)
        parent.window().statusBar().showMessage(
            T("Salvato: {p}").format(p=path) if ok else T("Impossibile salvare: {e}").format(e=path), 6000)


def num_g(x):
    """Number without useless zeros, with the decimal comma in Italian."""
    t = f"{x:g}"
    return t if lingua.attuale() == "en" else t.replace(".", ",")


def carica_materiali_utente():
    try:
        return M.loads(impostazioni().value("materiali_utente") or "[]")[0]
    except (ValueError, TypeError):
        return []


def salva_materiali_utente(lista):
    impostazioni().setValue("materiali_utente", M.dumps(lista))


class MaterialDialog(QDialog):
    """Create or edit a material. The fields start from `base`; names in `taken` are not allowed."""

    def __init__(self, parent, base, title, name, taken):
        super().__init__(parent, windowTitle=title)
        self.taken = {n.lower() for n in taken}
        self.result_material = None
        f = QFormLayout(self)
        self.name = QLineEdit(name, placeholderText=T("es. Miscela del laboratorio"))
        self.n_o = spin("", 1.0, 3.0, base.n_o, 0.001, 4)
        self.n_e = spin("", 1.0, 3.0, base.n_e, 0.001, 4)
        self.lam = spin("", 300, 2000, base.lam_ref_um * 1000, 1, 1, " nm")
        self.t_ref = spin("", -100, 300, base.t_ref_c, 0.5, 1, " °C")
        self.t_ni = spin("", -100, 400, base.t_ni_c, 0.5, 1, " °C")
        self.b_o = spin("", -0.05, 0.1, base.b_o, 0.0005, 4, " µm²")
        self.b_e = spin("", -0.05, 0.1, base.b_e, 0.0005, 4, " µm²")
        self.beta = spin("", 0.05, 1.0, base.beta, 0.01, 3)
        f.addRow(T("Nome"), self.name)
        f.addRow(T("n_o (indice ordinario)"), self.n_o)
        f.addRow(T("n_e (indice straordinario)"), self.n_e)
        f.addRow(T("Lunghezza d'onda a cui valgono n_o e n_e"), self.lam)
        f.addRow(T("Temperatura a cui valgono n_o e n_e"), self.t_ref)
        f.addRow(T("Temperatura di transizione T_NI"), self.t_ni)
        adv = QLabel(T("Avanzate: se non le conosci, lascia questi valori"))
        adv.setStyleSheet("font-weight:600; padding-top:8px;")
        f.addRow(adv)
        f.addRow(T("Dispersione di Cauchy B_o"), self.b_o)
        f.addRow(T("Dispersione di Cauchy B_e"), self.b_e)
        f.addRow(T("Esponente di Haller β"), self.beta)
        self.esito = QLabel(wordWrap=True)
        f.addRow(self.esito)
        bb = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Save).setText(T("Salva"))
        bb.button(QDialogButtonBox.Cancel).setText(T("Annulla"))
        bb.accepted.connect(self._ok)
        bb.rejected.connect(self.reject)
        f.addRow(bb)
        for w in (self.n_o, self.n_e, self.lam, self.t_ref, self.t_ni, self.b_o, self.b_e, self.beta):
            w.setKeyboardTracking(True)
            w.valueChanged.connect(self._preview)
        self.name.textChanged.connect(self._preview)
        self.setMinimumWidth(460)
        self._preview()

    def material(self):
        return M.Material(self.name.text().strip(), self.n_o.value(), self.n_e.value(), self.t_ni.value(),
                          b_o=self.b_o.value(), b_e=self.b_e.value(), lam_ref_um=self.lam.value() / 1000,
                          t_ref_c=self.t_ref.value(), beta=self.beta.value())

    def _show_error(self, key):
        self.esito.setText(T(key))
        self.esito.setStyleSheet("color:#ffb74d;")

    def _preview(self):
        m = self.material()
        err = replace(m, name=m.name or "?").problem()
        if err:
            self._show_error(err)
            return
        self.esito.setText(T("Δn = {dn} a 550 nm e {t} °C").format(
            dn=num(float(m.birefringence(0.55, m.t_ref_c)), 4), t=num_g(m.t_ref_c)))
        self.esito.setStyleSheet("color:#8a8a8a;")

    def _ok(self):
        m = self.material()
        err = m.problem()
        if not err and m.name.lower() in self.taken:
            err = "Esiste già un materiale con questo nome"
        if err:
            self._show_error(err)
            return
        self.result_material = m
        self.accept()


class MaterialPanel(QGroupBox):
    changed = Signal()

    def __init__(self):
        super().__init__(T("Cristallo liquido"))
        self.user = carica_materiali_utente()
        self._base = PRESETS["5CB"]          # material whose reference data the fields refer to
        f = self.form = QFormLayout(self)
        self.preset = QComboBox(objectName="materiale")
        self._fill(None)

        buttons = QHBoxLayout()
        buttons.setSpacing(4)
        self.b_new = QPushButton(T("Nuovo…"), toolTip=T("Crea un materiale con i valori attuali"))
        self.b_edit = QPushButton(T("Modifica…"), toolTip=T("Modifica il materiale scelto"))
        self.b_del = QPushButton(T("Elimina"), toolTip=T("Elimina il materiale scelto"))
        more = QToolButton(text="⋯", toolTip=T("Altre azioni"), popupMode=QToolButton.InstantPopup)
        menu = QMenu(more)
        menu.addAction(T("Importa materiali…"), self.import_materials)
        menu.addAction(T("Esporta materiali…"), self.export_materials)
        more.setMenu(menu)
        self.b_new.clicked.connect(self.new_material)
        self.b_edit.clicked.connect(self.edit_material)
        self.b_del.clicked.connect(self.delete_material)
        for b in (self.b_new, self.b_edit, self.b_del, more):
            buttons.addWidget(b)

        self.n_o = spin("n_o", 1.0, 3.0, 1.5, 0.001, 3)
        self.n_e = spin("n_e", 1.0, 3.0, 1.7, 0.001, 3)
        self.t_ni = spin("t_ni", -50, 300, 35.0, 0.5, 1, " °C")
        self.temp = spin("temperatura", -50, 250, 25.0, 0.5, 1, " °C")
        self.info = QLabel(wordWrap=True)
        self.info.setStyleSheet("color:#8a8a8a;")
        f.addRow(T("Materiale"), self.preset)
        f.addRow(buttons)
        f.addRow("n_o", self.n_o)
        f.addRow("n_e", self.n_e)
        f.addRow(T("Temperatura di transizione T_NI"), self.t_ni)
        f.addRow(T("Temperatura"), self.temp)
        f.addRow(self.info)
        self.preset.currentIndexChanged.connect(lambda _: self._load())
        for w in (self.n_o, self.n_e, self.t_ni):
            w.valueChanged.connect(self._edited)
        self.temp.valueChanged.connect(self._emit)
        self._loading = False
        self._load()

    # --- list of materials ---------------------------------------------------------------
    def _fill(self, select):
        self.preset.blockSignals(True)
        self.preset.clear()
        for n in PRESETS:
            self.preset.addItem(n, n)
        for m in self.user:
            self.preset.addItem(m.name, "u:" + m.name)
        self.preset.addItem(T("Personalizzato"), CUSTOM)
        i = self.preset.findData(select) if select else -1
        self.preset.setCurrentIndex(max(i, 0))
        self.preset.blockSignals(False)

    def _lookup(self, data):
        if isinstance(data, str) and data.startswith("u:"):
            return next((m for m in self.user if m.name == data[2:]), None)
        return PRESETS.get(data)

    def _status(self, text):
        self.window().statusBar().showMessage(text, 8000)

    def _taken(self, exclude=None):
        return list(PRESETS) + [m.name for m in self.user if m is not exclude]

    def _labels(self):
        ref = f"({num_g(round(self._base.lam_ref_um * 1000, 1))} nm, {num_g(self._base.t_ref_c)} °C)"
        self.form.labelForField(self.n_o).setText("n_o " + ref)
        self.form.labelForField(self.n_e).setText("n_e " + ref)

    def _load(self):
        data = self.preset.currentData()
        mine = isinstance(data, str) and data.startswith("u:")
        self.b_edit.setEnabled(mine)
        self.b_del.setEnabled(mine)
        m = self._lookup(data)
        if m is None:
            self._labels()
            self._emit()
            return
        self._base = m
        self._loading = True
        self.n_o.setValue(m.n_o)
        self.n_e.setValue(m.n_e)
        self.t_ni.setValue(m.t_ni_c)
        self._loading = False
        self._labels()
        self._emit()

    def _edited(self):
        if self._loading:
            return
        m = self._lookup(self.preset.currentData())
        if m and (round(m.n_o, 3), round(m.n_e, 3), m.t_ni_c) != \
                (round(self.n_o.value(), 3), round(self.n_e.value(), 3), self.t_ni.value()):
            self.preset.blockSignals(True)
            self.preset.setCurrentIndex(self.preset.findData(CUSTOM))
            self.preset.blockSignals(False)
            self.b_edit.setEnabled(False)
            self.b_del.setEnabled(False)
        self._emit()

    def _save_and_select(self, name):
        salva_materiali_utente(self.user)
        self._fill("u:" + name if name else None)
        self._load()

    # --- actions -------------------------------------------------------------------------
    def new_material(self):
        d = MaterialDialog(self, self.material(), T("Nuovo materiale"), "", self._taken())
        if d.exec() and d.result_material:
            self.user.append(d.result_material)
            self._save_and_select(d.result_material.name)
        d.deleteLater()

    def edit_material(self):
        m = self._lookup(self.preset.currentData())
        if m is None or m not in self.user:
            return
        d = MaterialDialog(self, m, T("Modifica materiale"), m.name, self._taken(exclude=m))
        if d.exec() and d.result_material:
            self.user[self.user.index(m)] = d.result_material
            self._save_and_select(d.result_material.name)
        d.deleteLater()

    def delete_material(self):
        m = self._lookup(self.preset.currentData())
        if m is None or m not in self.user:
            return
        box = QMessageBox(QMessageBox.Question, T("Elimina"), T("Eliminare «{n}»?").format(n=m.name),
                          QMessageBox.Yes | QMessageBox.No, self)
        box.button(QMessageBox.Yes).setText(T("Elimina"))
        box.button(QMessageBox.No).setText(T("Annulla"))
        if box.exec() == QMessageBox.Yes:
            self.user.remove(m)
            self._save_and_select(None)

    def import_materials(self):
        path, _ = QFileDialog.getOpenFileName(self, T("Importa materiali"), "", "JSON (*.json);;* (*)")
        if not path:
            return
        try:
            with open(path, encoding="utf-8") as fh:
                new, bad = M.loads(fh.read())
        except (OSError, ValueError, UnicodeDecodeError) as e:
            self._status(T("File non valido: {e}").format(e=e))
            return
        self.merge(new)
        text = T("Importati {n} materiali.").format(n=len(new))
        if bad:
            text += " " + T("Voci non valide ignorate: {n}.").format(n=bad)
        self._status(text)

    def merge(self, new):
        """Adds imported materials: same name as one of yours replaces it, same name as a preset gets a *."""
        last = None
        for m in new:
            old = next((x for x in self.user if x.name.lower() == m.name.lower()), None)
            if old is not None:
                self.user[self.user.index(old)] = m
            else:
                while m.name.lower() in {n.lower() for n in self._taken()}:
                    m = replace(m, name=m.name + " *")
                self.user.append(m)
            last = m.name
        self._save_and_select(last)

    def export_materials(self):
        if not self.user:
            self._status(T("Non ci sono materiali personalizzati da esportare."))
            return
        path, _ = QFileDialog.getSaveFileName(self, T("Esporta materiali"), "lcoptics_materials.json", "JSON (*.json)")
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(M.dumps(self.user))
            self._status(T("Esportati {n} materiali in {p}").format(n=len(self.user), p=path))
        except OSError as e:
            self._status(T("Impossibile salvare: {e}").format(e=e))

    def material(self):
        return self._base.with_indices(self.n_o.value(), self.n_e.value(), self.t_ni.value())

    def name(self):
        return self.preset.currentText()

    def temperature(self):
        return self.temp.value()

    def _emit(self):
        m, t = self.material(), self.temperature()
        if m.is_nematic(t):
            self.info.setText(T("Nematico. Birifrangenza a 550 nm: Δn = {dn}").format(
                dn=num(float(m.birefringence(0.55, t)), 4)))
        else:
            self.info.setText(T("Sopra la temperatura di transizione: liquido isotropo, Δn = 0 (nero tra polarizzatori incrociati)"))
        self.changed.emit()


class Plot(FigureCanvasQTAgg):
    def __init__(self, rows=1, cols=2, height=3.0):
        self.fig = Figure(figsize=(7, height), tight_layout=True)
        super().__init__(self.fig)
        self.axes = self.fig.subplots(rows, cols)


class CellTab(QWidget):
    def __init__(self, materials):
        super().__init__()
        self.mat = materials
        self.thick = spin("spessore", 0.05, 60, 5.0, 0.1, 2, " µm")
        self.thick_slider = QSlider(Qt.Horizontal)
        self.thick_slider.setRange(5, 3000)
        self.thick_slider.setValue(500)
        self.rubbing = spin("rubbing", 0, 90, 45, 1, 1, " °")
        self.twist = spin("twist", -360, 360, 0, 5, 1, " °")
        self.pretilt = spin("pretilt", 0, 89, 0, 1, 1, " °")
        self.field = spin("campo", 0, 89, 0, 1, 1, " °")
        self.pol = combo("pol_cella", [(T("Polarizzatori incrociati"), True), (T("Polarizzatori paralleli"), False)])
        self.wedge = QCheckBox(T("Cella a cuneo (lo spessore cresce da sinistra a destra)"), objectName="cuneo")
        self.d_min = spin("cuneo_da", 0, 60, 0.0, 0.5, 2, " µm")
        self.d_max = spin("cuneo_a", 0.1, 60, 6.0, 0.5, 2, " µm")
        self.scan_max = spin("scala", 1, 60, 8.0, 1, 1, " µm")

        g = QGroupBox(T("Cella"))
        f = QFormLayout(g)
        f.addRow(T("Spessore d"), self.thick)
        f.addRow("", self.thick_slider)
        f.addRow(T("Angolo del direttore col polarizzatore"), self.rubbing)
        f.addRow(T("Torsione lungo la cella"), self.twist)
        f.addRow(T("Pretilt sulle superfici"), self.pretilt)
        f.addRow(T("Inclinazione in più al centro (campo)"), self.field)
        f.addRow(T("Polarizzatori"), self.pol)
        f.addRow(self.wedge)
        f.addRow(T("Cuneo da"), self.d_min)
        f.addRow(T("Cuneo fino a"), self.d_max)
        f.addRow(T("Scala dei colori fino a"), self.scan_max)
        save = QPushButton(T("Salva immagine…"))
        save.clicked.connect(lambda: save_image(self, self.image, "cell.png"))
        f.addRow(save)

        self.view = ImageView(160)
        self.numbers = QLabel(textFormat=Qt.RichText)
        self.numbers.setStyleSheet("font-size:13px;")
        self.plot = Plot()
        right = QVBoxLayout()
        right.addWidget(self.view, 2)
        right.addWidget(self.numbers)
        right.addWidget(self.plot, 3)
        lay = QHBoxLayout(self)
        left = QVBoxLayout()
        left.addWidget(g)
        left.addStretch()
        lay.addLayout(left, 0)
        lay.addLayout(right, 1)

        self.timer = QTimer(singleShot=True, interval=60)
        self.timer.timeout.connect(self.update_view)
        for w in (self.thick, self.rubbing, self.twist, self.pretilt, self.field, self.d_min, self.d_max,
                  self.scan_max):
            w.valueChanged.connect(self.timer.start)
        self.pol.currentIndexChanged.connect(self.timer.start)
        self.wedge.toggled.connect(self.timer.start)
        self.thick_slider.valueChanged.connect(lambda v: self.thick.setValue(v / 100))
        self.thick.valueChanged.connect(self._sync_slider)
        materials.changed.connect(self.timer.start)
        self.image = None

    def _sync_slider(self, v):
        self.thick_slider.blockSignals(True)
        self.thick_slider.setValue(int(round(v * 100)))
        self.thick_slider.blockSignals(False)

    def cell(self):
        return C.Cell(self.thick.value(), self.rubbing.value(), self.twist.value(), self.pretilt.value(),
                      self.field.value(), bool(self.pol.currentData()))

    def update_view(self):
        m, t, c = self.mat.material(), self.mat.temperature(), self.cell()
        if self.wedge.isChecked():
            img, _ = C.wedge_image(c, m, t, self.d_min.value(), max(self.d_max.value(), self.d_min.value() + 0.01))
        else:
            rgb = C.colors(c, m, t, c.thickness_um)[0]
            img = np.broadcast_to(rgb, (150, 480, 3)).copy()
        self.image = img
        self.view.show_rgb(img)

        s = C.summary(c, m, t)
        half = T("Lamina a mezz'onda a 550 nm")
        self.numbers.setText(
            f"<b>{T('A 550 nm:')}</b> n<sub>o</sub> = {num(s['n_o'], 4)}, n<sub>e</sub> = {num(s['n_e'], 4)}, "
            f"<b>Δn = {num(s['dn'], 4)}</b> &nbsp;·&nbsp; {T('ritardo')} Γ = Δn·d = <b>{s['retardation_nm']:.0f} nm</b> "
            f"({num(s['order'])} {T('onde')}) &nbsp;·&nbsp; {T('trasmissione')} T = {num(s['transmission'], 3)}<br>"
            f"{half}: d ={num(s['half_wave_um'])} µm &nbsp;·&nbsp; "
            f"{T('onda intera')}: d = {num(s['full_wave_um'])} µm")

        a1, a2 = self.plot.axes
        a1.clear()
        a2.clear()
        lam = np.arange(400.0, 701.0, 2.0)
        T_ = C.spectrum(c, m, t, lam)
        cols = spectrum_to_rgb(np.eye(len(lam)), lam, exposure=len(lam) / 4)   # hue of each wavelength
        a1.scatter(lam, T_, c=np.clip(cols * 0.9 + 0.1, 0, 1), s=6)
        a1.plot(lam, T_, color="#444", lw=1)
        a1.set_ylim(-0.02, 1.02)
        a1.set_xlabel(T("Lunghezza d'onda (nm)"))
        a1.set_ylabel(T("Trasmissione"))
        a1.set_title(T("Spettro trasmesso"))
        d = np.linspace(0, self.scan_max.value(), 400)
        strip = C.colors(c, m, t, d)
        a2.imshow(strip[None], aspect="auto", extent=(0, d[-1], 0, 1))
        a2.axvline(c.thickness_um, color="white", lw=2)
        a2.axvline(c.thickness_um, color="black", lw=1, ls="--")
        a2.set_yticks([])
        a2.set_xlabel(T("Spessore (µm)"))
        a2.set_title(T("Colori di interferenza di {m} a {t} °C").format(m=self.mat.name(), t=num(t, 1)), fontsize=10)
        a1.title.set_fontsize(10)
        self.plot.draw_idle()


class _Signals(QObject):
    done = Signal(int, object)


class _Job(QRunnable):
    def __init__(self, rid, fn, signals):
        super().__init__()
        self.rid, self.fn, self.signals = rid, fn, signals

    def run(self):
        try:
            result = self.fn()
        except Exception as e:      # noqa: BLE001 - report in the UI instead of crashing the worker
            result = e
        try:
            self.signals.done.emit(self.rid, result)
        except RuntimeError:        # the window was closed (or rebuilt) while computing
            pass


class DropletTab(QWidget):
    def __init__(self, materials):
        super().__init__()
        self.mat = materials
        self.conf = combo("configurazione", [(T(NOMI_CONF[c]), c) for c in D.CONFIGURATIONS])
        self.diam = spin("diametro", 1, 60, 10, 0.5, 1, " µm")
        self.az = spin("asse_dir", -180, 180, 45, 5, 1, " °")
        self.inc = spin("asse_incl", -90, 90, 0, 5, 1, " °")
        self.offset = spin("difetto", 0, 0.95, 0.6, 0.05, 2)
        self.stage = spin("tavolino", -180, 180, 0, 5, 1, " °")
        self.pol = combo("pol_goccia", [(T("Polarizzatori incrociati"), True), (T("Polarizzatori paralleli"), False)])
        self.quality = combo("qualita", [(T("Anteprima veloce"), False), (T("Alta qualità"), True)])
        self.camera = QCheckBox(T("Effetti della fotocamera (sfocatura e rumore)"), objectName="fotocamera")
        self.status = QLabel()
        self.status.setStyleSheet("color:#8a8a8a;")

        g = QGroupBox(T("Goccia"))
        f = QFormLayout(g)
        f.addRow(T("Configurazione"), self.conf)
        f.addRow(T("Diametro"), self.diam)
        f.addRow(T("Direzione dell'asse (nel piano)"), self.az)
        f.addRow(T("Inclinazione dell'asse (fuori dal piano)"), self.inc)
        f.addRow(T("Spostamento del difetto (preradiale)"), self.offset)
        f.addRow(T("Rotazione del tavolino"), self.stage)
        f.addRow(T("Polarizzatori"), self.pol)
        f.addRow(T("Qualità"), self.quality)
        f.addRow(self.camera)
        save = QPushButton(T("Salva immagine…"))
        save.clicked.connect(lambda: save_image(self, self.image, "droplet.png"))
        f.addRow(save)
        f.addRow(self.status)

        self.view = ImageView(320)
        lay = QHBoxLayout(self)
        left = QVBoxLayout()
        left.addWidget(g)
        left.addStretch()
        lay.addLayout(left, 0)
        lay.addWidget(self.view, 1)

        self.pool = QThreadPool.globalInstance()
        self.signals = _Signals(self)
        self.signals.done.connect(self._done)
        self.rid = 0
        self.image = None
        self.timer = QTimer(singleShot=True, interval=150)
        self.timer.timeout.connect(self.request)
        for w in (self.diam, self.az, self.inc, self.offset, self.stage):
            w.valueChanged.connect(self.timer.start)
        for w in (self.conf, self.pol, self.quality):
            w.currentIndexChanged.connect(self.timer.start)
        self.camera.toggled.connect(self.timer.start)
        materials.changed.connect(self.timer.start)

    def droplet(self):
        return D.Droplet(self.conf.currentData(), self.diam.value(), self.az.value(), self.inc.value(),
                         self.offset.value(), self.stage.value(), bool(self.pol.currentData()))

    def request(self):
        self.rid += 1
        d, m, t = self.droplet(), self.mat.material(), self.mat.temperature()
        px, layers = (240, 56) if self.quality.currentData() else (140, 36)
        cam = self.camera.isChecked()

        def work():
            img = D.render(d, m, t, pixels=px, layers=layers)
            return D.add_camera_effects(img, blur_px=px / 140) if cam else img

        self.status.setText(T("Calcolo in corso…"))
        self.pool.start(_Job(self.rid, work, self.signals))

    def _done(self, rid, result):
        if rid != self.rid:
            return                                  # a newer request is already running
        if isinstance(result, Exception):
            self.status.setText(T("Errore: {e}").format(e=result))
            return
        self.image = result
        self.view.show_rgb(result)
        self.status.setText(f"{result.shape[1]}×{result.shape[0]} px")


class GuideTab(QWidget):
    """Guide: contents on the left, text on the right, search and PDF export."""

    def __init__(self):
        super().__init__()
        h = QHBoxLayout(self)
        left = QVBoxLayout()
        left.addWidget(QLabel(f"<b>{T('Indice')}</b>"))
        self.l = QListWidget()
        self.l.setWordWrap(True)
        self.l.setFixedWidth(280)
        for i, (t, _) in enumerate(manuale.capitoli()):
            self.l.addItem(f"{i + 1}. {t}")
        self.l.itemClicked.connect(lambda _: self.g.scrollToAnchor(f"c{self.l.currentRow() + 1}"))
        left.addWidget(self.l, 1)
        self.search = QLineEdit(placeholderText=T("Cerca nella guida…"))
        self.search.setClearButtonEnabled(True)
        self.search.returnPressed.connect(self.find)
        left.addWidget(self.search)
        b = QPushButton(T("Salva la guida in PDF…"))
        b.clicked.connect(self.pdf)
        left.addWidget(b)
        h.addLayout(left)
        self.g = QTextBrowser()
        self.g.setHtml(manuale.html())
        self.g.document().setDocumentMargin(22)
        h.addWidget(self.g, 1)

    def find(self):
        t = self.search.text().strip()
        if t and not self.g.find(t):
            self.g.moveCursor(QTextCursor.Start)
            if not self.g.find(t):
                self.window().statusBar().showMessage(T("Non trovato: {t}").format(t=t), 5000)

    def pdf(self):
        name = f"LC_Optics_Studio_{'guida' if lingua.attuale() == 'it' else 'guide'}.pdf"
        p, _ = QFileDialog.getSaveFileName(self, T("Salva la guida in PDF…"), name, "PDF (*.pdf)")
        if p:
            try:
                manuale.salva_pdf(p)
                self.window().statusBar().showMessage(T("Salvato: {p}").format(p=p), 6000)
            except OSError as e:
                self.window().statusBar().showMessage(T("Impossibile salvare: {e}").format(e=e), 8000)


class MainWindow(QMainWindow):
    def __init__(self, state=None, tab=0):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} {__version__}")
        self.setWindowIcon(QIcon(ICONA))
        self.materials = MaterialPanel()
        self.tabs = QTabWidget()
        self.cell_tab = CellTab(self.materials)
        self.drop_tab = DropletTab(self.materials)
        self.tabs.addTab(self.cell_tab, T("Cella"))
        self.tabs.addTab(self.drop_tab, T("Goccia"))
        self.tabs.addTab(GuideTab(), T("Guida"))
        self.lang = combo("lingua", [(n, k) for k, n in lingua.LINGUE.items()])
        self.lang.setToolTip(T("Lingua"))
        self.lang.setCurrentIndex(self.lang.findData(lingua.attuale()))
        self.lang.activated.connect(lambda _: self.change_language(self.lang.currentData()))
        self.tabs.setCornerWidget(self.lang, Qt.TopRightCorner)

        central = QWidget()
        lay = QHBoxLayout(central)
        side = QVBoxLayout()
        side.addWidget(self.materials)
        side.addStretch()
        lay.addLayout(side, 0)
        lay.addWidget(self.tabs, 1)
        self.setCentralWidget(central)

        credit = QPushButton(f"{APP_NAME} {__version__}  ·  © {ANNO} {SVILUPPATORE}", flat=True)
        credit.setStyleSheet("QPushButton{border:none;color:#9a9a9a;padding:1px 8px;}QPushButton:hover{color:white;}")
        credit.setCursor(Qt.PointingHandCursor)
        credit.clicked.connect(self.about)
        self.statusBar().addPermanentWidget(credit)
        self.statusBar().showMessage(T("Pronto"), 3000)

        if state:
            self.set_state(state)
        self.tabs.setCurrentIndex(tab)
        self.resize(1400, 820)
        self.cell_tab.update_view()
        self.drop_tab.request()

    # --- state kept when the language changes ---------------------------------------------
    def get_state(self):
        st = {"_base": self.materials._base}
        for w in self.findChildren(QDoubleSpinBox):
            if w.objectName():
                st[w.objectName()] = w.value()
        for w in self.findChildren(QComboBox):
            if w.objectName() and w.objectName() != "lingua":
                st[w.objectName()] = w.currentIndex()
        for w in self.findChildren(QCheckBox):
            if w.objectName():
                st[w.objectName()] = w.isChecked()
        return st

    def set_state(self, st):
        if "materiale" in st:
            self.materials.preset.setCurrentIndex(st["materiale"])
        if "_base" in st:
            self.materials._base = st["_base"]
            self.materials._labels()
        for w in self.findChildren(QDoubleSpinBox):
            if w.objectName() in st:
                w.setValue(st[w.objectName()])
        for w in self.findChildren(QComboBox):
            if w.objectName() in st and w.objectName() != "materiale":
                w.setCurrentIndex(st[w.objectName()])
        for w in self.findChildren(QCheckBox):
            if w.objectName() in st:
                w.setChecked(st[w.objectName()])

    def change_language(self, code):
        if code == lingua.attuale():
            return
        lingua.imposta(code)
        impostazioni().setValue("lingua", code)
        new = MainWindow(self.get_state(), self.tabs.currentIndex())
        new.setGeometry(self.geometry())
        new.showMaximized() if self.isMaximized() else new.show()
        QApplication.instance().finestra = new
        self.close()
        self.deleteLater()

    def about(self):
        d = QDialog(self, windowTitle=T("Informazioni su LC Optics Studio"))
        d.setFixedWidth(430)
        v = QVBoxLayout(d)
        v.setContentsMargins(28, 24, 28, 20)
        v.setSpacing(8)

        def row(text, style):
            l = QLabel(text, alignment=Qt.AlignCenter, wordWrap=True)
            l.setStyleSheet(style)
            v.addWidget(l)
        icon = QLabel(alignment=Qt.AlignCenter)
        icon.setPixmap(QIcon(ICONA).pixmap(96, 96))
        v.addWidget(icon)
        row(APP_NAME, "font-size:20pt;font-weight:700;")
        row(T("Versione {v}").format(v=__version__), "color:#b8a8ff;")
        row(T("Simulazione ottica di celle e gocce di cristallo liquido al microscopio polarizzatore."), "")
        v.addSpacing(6)
        row(T("Sviluppato da {n}").format(n=SVILUPPATORE), "color:#ffe58a;font-size:12pt;font-weight:600;")
        row(f"© {ANNO} {SVILUPPATORE}. " + T("Tutti i diritti riservati."), "color:#9a9a9a;font-size:9pt;")
        v.addSpacing(6)
        b = QPushButton(T("Chiudi"))
        b.clicked.connect(d.accept)
        v.addWidget(b)
        d.exec()


def dark_palette(app):
    """Same dark look on every PC, whatever the Windows theme."""
    from PySide6.QtGui import QColor, QPalette
    p = QPalette()
    for role, color in ((QPalette.Window, "#202020"), (QPalette.WindowText, "#f0f0f0"),
                        (QPalette.Base, "#2b2b2b"), (QPalette.AlternateBase, "#333333"),
                        (QPalette.Text, "#f0f0f0"), (QPalette.Button, "#3a3a3a"),
                        (QPalette.ButtonText, "#f0f0f0"), (QPalette.ToolTipBase, "#2b2b2b"),
                        (QPalette.ToolTipText, "#f0f0f0"), (QPalette.Highlight, "#0067c0"),
                        (QPalette.HighlightedText, "#ffffff"), (QPalette.Link, "#8ab4ff"),
                        (QPalette.PlaceholderText, "#8a8a8a"), (QPalette.Light, "#4a4a4a"),
                        (QPalette.Mid, "#3a3a3a"), (QPalette.Dark, "#151515")):
        p.setColor(role, QColor(color))
    for role in (QPalette.WindowText, QPalette.Text, QPalette.ButtonText):
        p.setColor(QPalette.Disabled, role, QColor("#777777"))
    app.setPalette(p)


def autotest(out_path):
    """Packaging check: computes a cell, a droplet and the guide PDF, then writes the result."""
    try:
        m = PRESETS["5CB"]
        s = C.summary(C.Cell(5.0), m, 25)
        img = D.render(D.Droplet("Radial", 8), m, 25, pixels=48, layers=16)
        assert 0.17 < s["dn"] < 0.19 and img.shape == (48, 48, 3) and img.mean() > 0.05
        app = QApplication.instance() or QApplication(sys.argv)
        w = MainWindow()
        app.processEvents()
        manuale.salva_pdf(out_path + ".pdf")
        QThreadPool.globalInstance().waitForDone()
        w.close()
        text = "OK"
    except Exception:                       # noqa: BLE001
        text = "ERRORE\n" + traceback.format_exc()
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(text)


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--autotest":
        autotest(sys.argv[2])
        return
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("LCOpticsStudio")
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    dark_palette(app)
    app.setWindowIcon(QIcon(ICONA))
    lingua.imposta(impostazioni().value("lingua") or lingua.di_sistema())
    app.finestra = MainWindow()
    app.finestra.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
