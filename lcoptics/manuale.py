"""User guide in Italian and English: shown in the Guide tab and exportable as PDF."""
from pathlib import Path

from . import APP_NAME, ANNO, SVILUPPATORE, __version__, lingua

IT = [
("Cosa fa LC Optics Studio", """
<p>LC Optics Studio <b>simula come appaiono i cristalli liquidi al microscopio a luce polarizzata</b>. Non usa fotografie: ogni immagine è calcolata dalle leggi dell'ottica a partire dal materiale, dallo spessore, dalla temperatura e dall'orientazione delle molecole.</p>
<p>Ci sono due ambienti di lavoro:</p>
<ul><li><b>Cella</b>: uno strato di cristallo liquido tra due vetrini (planare, twisted, inclinato o a cuneo). Ottieni il colore al microscopio, lo spettro trasmesso, la scala dei colori di interferenza e i valori di Δn e del ritardo.</li>
<li><b>Goccia</b>: gocce nematiche disperse in un liquido isotropo, nelle configurazioni radiale, preradiale, bipolare ed escaped radiale.</li></ul>
<p>Serve a prevedere cosa ci si aspetta di vedere in laboratorio, a capire un'immagine osservata e a preparare figure e materiale didattico.</p>"""),
("La finestra principale", """
<ul><li><b>A sinistra</b>: il pannello <b>Cristallo liquido</b>, comune a tutte le schede.</li>
<li><b>Schede</b>: Cella, Goccia, Guida.</li>
<li><b>In alto a destra</b>: la scelta della <b>lingua</b> (italiano o inglese). Le impostazioni scelte restano.</li>
<li><b>In basso a destra</b>: versione e sviluppatore; un clic apre le informazioni sul programma.</li></ul>
<p>Ogni modifica aggiorna subito l'immagine. Per le gocce il calcolo avviene in secondo piano, così la finestra non si blocca.</p>"""),
("Il cristallo liquido: materiale e temperatura", """
<table border="1" cellspacing="0" cellpadding="5">
<tr><td><b>Materiale</b></td><td>Valori pronti per 5CB, E7, MBBA, ZLI-1132 e una miscela a bassa birifrangenza, più i materiali che aggiungi tu. Se cambi un valore il materiale diventa «Personalizzato».</td></tr>
<tr><td><b>n_o, n_e</b></td><td>Indici di rifrazione ordinario e straordinario alla lunghezza d'onda e alla temperatura di riferimento del materiale, scritte accanto (589 nm e 25 °C per quelli pronti).</td></tr>
<tr><td><b>T_NI</b></td><td>Temperatura di transizione nematico → isotropo (clearing point).</td></tr>
<tr><td><b>Temperatura</b></td><td>Temperatura del campione. Avvicinandosi a T_NI la birifrangenza cala; sopra T_NI il cristallo liquido diventa isotropo e tra polarizzatori incrociati si vede nero.</td></tr></table>
<p>Sotto il pannello compare la birifrangenza Δn a 550 nm alla temperatura scelta.</p>
<p><b>Nota:</b> i valori dei materiali pronti sono indicativi. Per un calcolo preciso aggiungi un materiale con i valori misurati o del fornitore.</p>
<p>La temperatura va da −50 a 250 °C.</p>"""),
("I tuoi materiali", """
<p>Con <b>Nuovo…</b> crei un materiale partendo dai valori che stai usando: dagli un nome e inserisci i dati.</p>
<table border="1" cellspacing="0" cellpadding="5">
<tr><td><b>n_o, n_e</b></td><td>Indici ordinario e straordinario (n_e può anche essere minore di n_o, per i materiali a birifrangenza negativa).</td></tr>
<tr><td><b>Lunghezza d'onda e temperatura</b></td><td>Quelle a cui valgono n_o e n_e, per esempio 633 nm e 20 °C se li hai misurati con un laser He-Ne. Il programma li riporta alle altre lunghezze d'onda e temperature.</td></tr>
<tr><td><b>T_NI</b></td><td>Temperatura di transizione nematico → isotropo. Deve essere sopra la temperatura di riferimento.</td></tr>
<tr><td><b>Avanzate</b></td><td>Coefficienti di dispersione di Cauchy B_o e B_e e esponente di Haller β (di solito tra 0,15 e 0,25). Se non li conosci lascia i valori proposti.</td></tr></table>
<p>Mentre scrivi, in fondo alla finestra compare il Δn a 550 nm, oppure cosa c'è da correggere.</p>
<p>I materiali restano salvati sul PC e compaiono nell'elenco dopo quelli pronti. <b>Modifica…</b> ed <b>Elimina</b> agiscono sul materiale scelto. Dal pulsante <b>⋯</b> puoi <b>esportarli</b> in un file JSON e <b>importarli</b> su un altro PC o in LC Optics Pocket per Android, che usa lo stesso formato.</p>"""),
("Scheda Cella", """
<table border="1" cellspacing="0" cellpadding="5">
<tr><td><b>Spessore d</b></td><td>Spessore dello strato di cristallo liquido (casella o cursore).</td></tr>
<tr><td><b>Angolo del direttore col polarizzatore</b></td><td>Orientazione delle molecole sul primo vetrino. A 45° la luce trasmessa è massima, a 0° e 90° è nulla.</td></tr>
<tr><td><b>Torsione lungo la cella</b></td><td>0° = cella planare; 90° = cella twisted nematic, come nei display LCD.</td></tr>
<tr><td><b>Pretilt</b> e <b>inclinazione in più al centro</b></td><td>Inclinano il direttore fuori dal piano, come un campo elettrico applicato: il Δn efficace cala e il colore cambia.</td></tr>
<tr><td><b>Polarizzatori</b></td><td>Incrociati (fondo nero) o paralleli (fondo bianco).</td></tr>
<tr><td><b>Cella a cuneo</b></td><td>Lo spessore cresce da sinistra a destra tra i due valori scelti: si vedono tutte le frange di interferenza insieme.</td></tr>
<tr><td><b>Scala dei colori fino a</b></td><td>Spessore massimo del grafico dei colori di interferenza.</td></tr></table>
<p><b>Cosa vedi:</b> in alto la vista al microscopio; sotto i numeri a 550 nm (n_o, n_e, <b>Δn</b>, <b>ritardo Γ = Δn·d</b>, trasmissione, spessore per una lamina a mezz'onda e a onda intera); in basso lo <b>spettro trasmesso</b> e la <b>scala dei colori di interferenza</b> del materiale in funzione dello spessore, con una linea sullo spessore attuale.</p>
<p><b>Salva immagine…</b> salva la vista al microscopio in PNG.</p>"""),
("Scheda Goccia", """
<table border="1" cellspacing="0" cellpadding="5">
<tr><td><b>Radiale</b></td><td>Il direttore punta dal centro verso la superficie; al centro c'è un difetto puntiforme. Si vede una croce nera con anelli colorati.</td></tr>
<tr><td><b>Preradiale</b></td><td>Come la radiale, ma con il difetto spostato verso il bordo (<b>Spostamento del difetto</b>, da 0 a 1).</td></tr>
<tr><td><b>Bipolare</b></td><td>Due difetti ai poli; il direttore segue dei cerchi che li uniscono ed è tangente alla superficie.</td></tr>
<tr><td><b>Escaped radiale</b></td><td>Radiale in superficie, ma al centro il direttore «scappa» lungo un asse invece di formare il difetto.</td></tr></table>
<ul><li><b>Diametro</b>: dimensione della goccia. Gocce più grandi mostrano più anelli.</li>
<li><b>Direzione</b> e <b>inclinazione dell'asse</b>: orientazione dell'asse delle gocce bipolari ed escaped, anche fuori dal piano dell'immagine.</li>
<li><b>Rotazione del tavolino</b>: come ruotare il campione sul microscopio.</li>
<li><b>Qualità</b>: anteprima veloce o alta qualità (più pixel e più strati, qualche secondo).</li>
<li><b>Effetti della fotocamera</b>: sfocatura, luce diffusa e rumore, per immagini simili a quelle reali.</li></ul>"""),
("Polarizzatori incrociati e paralleli", """
<p>Con i <b>polarizzatori incrociati</b> l'analizzatore è ruotato di 90°: senza campione non passa luce. Si illumina solo dove il cristallo liquido cambia la polarizzazione.</p>
<p>Con i <b>polarizzatori paralleli</b> l'analizzatore ha la stessa direzione del polarizzatore: senza campione passa tutta la luce. Dove il cristallo liquido cambia la polarizzazione, una parte della luce viene tolta.</p>
<p>Le due immagini sono complementari: T(paralleli) = 1 − T(incrociati). La birifrangenza si vede in entrambi i casi, ma su fondo bianco i colori sono più pallidi. Non si vede invece con un solo polarizzatore, senza analizzatore.</p>
<p>Dove il direttore è parallelo o perpendicolare al polarizzatore la polarizzazione non cambia: per questo nella goccia radiale compare la croce.</p>"""),
("La fisica: birifrangenza e ritardo", """
<p>Un nematico ha due indici di rifrazione: <b>n_o</b> per la luce che vibra perpendicolare alle molecole e <b>n_e</b> per quella che vibra parallela. La <b>birifrangenza</b> è <b>Δn = n_e − n_o</b>: è una proprietà del materiale e dipende dalla lunghezza d'onda e dalla temperatura, non dallo spessore.</p>
<p>Lo spessore entra nel <b>ritardo Γ = Δn · d</b>, cioè quanto una componente della luce resta indietro rispetto all'altra. È il ritardo a determinare il colore tra polarizzatori incrociati (scala di Michel-Lévy). Per una cella planare a un angolo α:</p>
<p align="center"><b>T = sin²(2α) · sin²(π Δn d / λ)</b></p>
<p><b>Dispersione:</b> gli indici sono più alti nel blu che nel rosso (formula di Cauchy, n(λ) = n₀ + B(1/λ² − 1/λ₀²)).</p>
<p><b>Temperatura:</b> la birifrangenza segue l'ordine delle molecole (legge di Haller, Δn(T) = Δn₀(1 − T/T_NI)^β con β ≈ 0,2 e temperature in kelvin). L'indice medio (n_e + 2n_o)/3 resta costante.</p>"""),
("Come funziona il calcolo", """
<ol><li>Il campione viene diviso in <b>strati sottili</b> lungo il percorso della luce.</li>
<li>In ogni strato è nota l'orientazione delle molecole (il <b>direttore</b>), dalla geometria della cella o dalla configurazione della goccia.</li>
<li>Ogni strato si comporta come una piccola lamina birifrangente con indice efficace n_eff(θ) = n_o n_e / √(n_e² cos²θ + n_o² sin²θ). Lo stato di polarizzazione viene aggiornato strato dopo strato (<b>calcolo di Jones</b>), per tutti i pixel e tutte le lunghezze d'onda insieme.</li>
<li>L'analizzatore dà l'intensità trasmessa a ogni lunghezza d'onda tra 400 e 700 nm.</li>
<li>Lo spettro viene convertito nel colore percepito con le funzioni colorimetriche <b>CIE 1931</b> e lo spazio colore <b>sRGB</b>.</li></ol>
<p>Il calcolo è verificato con test automatici sulle formule esatte: cella planare, cella twisted nematic (formula di Gooch-Tarry), conservazione dell'energia, buio sopra T_NI, simmetria delle gocce radiali.</p>"""),
("Esempi da provare", """
<ol><li><b>Lamina a mezz'onda</b>: scheda Cella, imposta lo spessore indicato come «lamina a mezz'onda» (per il 5CB circa 1,5 µm). Con polarizzatori paralleli la cella diventa quasi nera.</li>
<li><b>Scala di Michel-Lévy</b>: attiva la cella a cuneo da 0 a 6 µm e confronta 5CB con il materiale a bassa birifrangenza.</li>
<li><b>Transizione</b>: porta la temperatura vicino a T_NI e guarda i colori «scendere» nella scala fino al nero.</li>
<li><b>Display LCD</b>: torsione 90°, angolo 0°, polarizzatori incrociati. Per alcuni spessori la luce passa quasi tutta (primo minimo di Gooch-Tarry).</li>
<li><b>Goccia bipolare</b>: ruota il tavolino e guarda come cambiano le zone scure quando l'asse è parallelo a un polarizzatore.</li></ol>"""),
("Limiti del modello", """
<ul><li>I valori dei materiali sono indicativi; il modello di temperatura descrive l'andamento, non valori precisi vicino alla transizione.</li>
<li>L'inclinazione dovuta al campo elettrico è imposta, non calcolata dall'energia elastica.</li>
<li>Non sono considerati diffrazione, riflessioni sulle superfici, assorbimento e diffusione della luce.</li>
<li>I campi del direttore delle gocce sono modelli analitici semplificati delle configurazioni reali.</li></ul>"""),
]

EN = [
("What LC Optics Studio does", """
<p>LC Optics Studio <b>simulates what liquid crystals look like under a polarizing microscope</b>. It uses no photographs: every image is computed from optics, starting from the material, the thickness, the temperature and the orientation of the molecules.</p>
<p>There are two workspaces:</p>
<ul><li><b>Cell</b>: a liquid-crystal layer between two glass plates (planar, twisted, tilted or wedge-shaped). You get the colour under the microscope, the transmitted spectrum, the interference colour chart and the values of Δn and retardation.</li>
<li><b>Droplet</b>: nematic droplets dispersed in an isotropic liquid, in the radial, pre-radial, bipolar and escaped-radial configurations.</li></ul>
<p>It helps to predict what to expect in the lab, to interpret an observed image and to prepare figures and teaching material.</p>"""),
("The main window", """
<ul><li><b>Left</b>: the <b>Liquid crystal</b> panel, shared by all tabs.</li>
<li><b>Tabs</b>: Cell, Droplet, Guide.</li>
<li><b>Top right</b>: the <b>language</b> (Italian or English). Your settings are kept.</li>
<li><b>Bottom right</b>: version and developer; click to open the About window.</li></ul>
<p>Every change updates the image immediately. Droplets are computed in the background, so the window never freezes.</p>"""),
("The liquid crystal: material and temperature", """
<table border="1" cellspacing="0" cellpadding="5">
<tr><td><b>Material</b></td><td>Presets for 5CB, E7, MBBA, ZLI-1132 and a low-birefringence mixture, plus the materials you add. Changing a value turns the material into «Custom».</td></tr>
<tr><td><b>n_o, n_e</b></td><td>Ordinary and extraordinary refractive indices at the reference wavelength and temperature of the material, shown next to them (589 nm and 25 °C for the presets).</td></tr>
<tr><td><b>T_NI</b></td><td>Nematic → isotropic transition temperature (clearing point).</td></tr>
<tr><td><b>Temperature</b></td><td>Sample temperature. Close to T_NI the birefringence drops; above T_NI the liquid crystal becomes isotropic and looks dark between crossed polarizers.</td></tr></table>
<p>Below the panel you can read the birefringence Δn at 550 nm at the chosen temperature.</p>
<p><b>Note:</b> the preset values are indicative. For precise work, add a material with measured or supplier values.</p>
<p>The temperature goes from −50 to 250 °C.</p>"""),
("Your own materials", """
<p><b>New…</b> creates a material starting from the values you are using: give it a name and enter the data.</p>
<table border="1" cellspacing="0" cellpadding="5">
<tr><td><b>n_o, n_e</b></td><td>Ordinary and extraordinary indices (n_e can be smaller than n_o, for negative-birefringence materials).</td></tr>
<tr><td><b>Wavelength and temperature</b></td><td>The ones at which n_o and n_e hold, for example 633 nm and 20 °C if you measured them with a He-Ne laser. The program scales them to the other wavelengths and temperatures.</td></tr>
<tr><td><b>T_NI</b></td><td>Nematic → isotropic transition temperature. It must be above the reference temperature.</td></tr>
<tr><td><b>Advanced</b></td><td>Cauchy dispersion coefficients B_o and B_e and Haller exponent β (usually 0.15–0.25). If you don't know them, keep the proposed values.</td></tr></table>
<p>While you type, the bottom of the window shows Δn at 550 nm, or what needs fixing.</p>
<p>Materials are saved on the PC and listed after the presets. <b>Edit…</b> and <b>Delete</b> act on the selected material. From the <b>⋯</b> button you can <b>export</b> them to a JSON file and <b>import</b> them on another PC or in LC Optics Pocket for Android, which uses the same format.</p>"""),
("Cell tab", """
<table border="1" cellspacing="0" cellpadding="5">
<tr><td><b>Thickness d</b></td><td>Thickness of the liquid-crystal layer (box or slider).</td></tr>
<tr><td><b>Director angle to polarizer</b></td><td>Orientation of the molecules on the first plate. At 45° the transmitted light is maximum, at 0° and 90° it is zero.</td></tr>
<tr><td><b>Twist across the cell</b></td><td>0° = planar cell; 90° = twisted nematic cell, as in LCD displays.</td></tr>
<tr><td><b>Pretilt</b> and <b>extra tilt in the bulk</b></td><td>Tilt the director out of the plane, as an applied electric field does: the effective Δn decreases and the colour changes.</td></tr>
<tr><td><b>Polarizers</b></td><td>Crossed (dark background) or parallel (bright background).</td></tr>
<tr><td><b>Wedge cell</b></td><td>The thickness grows from left to right between the two chosen values: all interference fringes are visible at once.</td></tr>
<tr><td><b>Colour chart up to</b></td><td>Maximum thickness of the interference colour chart.</td></tr></table>
<p><b>What you see:</b> at the top the microscope view; below it the numbers at 550 nm (n_o, n_e, <b>Δn</b>, <b>retardation Γ = Δn·d</b>, transmission, half-wave and full-wave thickness); at the bottom the <b>transmitted spectrum</b> and the <b>interference colour chart</b> of the material against thickness, with a line at the current thickness.</p>
<p><b>Save image…</b> saves the microscope view as PNG.</p>"""),
("Droplet tab", """
<table border="1" cellspacing="0" cellpadding="5">
<tr><td><b>Radial</b></td><td>The director points from the centre to the surface, with a point defect in the centre. You see a dark cross with coloured rings.</td></tr>
<tr><td><b>Pre-radial</b></td><td>Like radial, but with the defect moved towards the edge (<b>Defect offset</b>, from 0 to 1).</td></tr>
<tr><td><b>Bipolar</b></td><td>Two defects at the poles; the director follows circles joining them and is tangent to the surface.</td></tr>
<tr><td><b>Escaped radial</b></td><td>Radial at the surface, but in the centre the director «escapes» along an axis instead of forming a defect.</td></tr></table>
<ul><li><b>Diameter</b>: size of the droplet. Larger droplets show more rings.</li>
<li><b>Axis direction</b> and <b>tilt</b>: orientation of the axis of bipolar and escaped droplets, also out of the image plane.</li>
<li><b>Stage rotation</b>: like rotating the sample on the microscope.</li>
<li><b>Quality</b>: fast preview or high quality (more pixels and layers, a few seconds).</li>
<li><b>Camera effects</b>: blur, stray light and noise, for images closer to real ones.</li></ul>"""),
("Crossed and parallel polarizers", """
<p>With <b>crossed polarizers</b> the analyzer is rotated by 90°: without a sample no light passes. Only the regions where the liquid crystal changes the polarization light up.</p>
<p>With <b>parallel polarizers</b> the analyzer has the same direction as the polarizer: without a sample all the light passes. Where the liquid crystal changes the polarization, part of the light is removed.</p>
<p>The two images are complementary: T(parallel) = 1 − T(crossed). Birefringence is visible in both cases, but on a bright background the colours are paler. It is not visible with a single polarizer and no analyzer.</p>
<p>Where the director is parallel or perpendicular to the polarizer the polarization does not change: this is why the radial droplet shows a cross.</p>"""),
("The physics: birefringence and retardation", """
<p>A nematic has two refractive indices: <b>n_o</b> for light vibrating perpendicular to the molecules and <b>n_e</b> for light vibrating parallel to them. The <b>birefringence</b> is <b>Δn = n_e − n_o</b>: it is a property of the material and depends on wavelength and temperature, not on thickness.</p>
<p>Thickness enters the <b>retardation Γ = Δn · d</b>, i.e. how far one component of the light lags behind the other. The retardation sets the colour between crossed polarizers (Michel-Lévy chart). For a planar cell at angle α:</p>
<p align="center"><b>T = sin²(2α) · sin²(π Δn d / λ)</b></p>
<p><b>Dispersion:</b> the indices are higher in the blue than in the red (Cauchy formula, n(λ) = n₀ + B(1/λ² − 1/λ₀²)).</p>
<p><b>Temperature:</b> the birefringence follows the molecular order (Haller law, Δn(T) = Δn₀(1 − T/T_NI)^β with β ≈ 0.2 and temperatures in kelvin). The mean index (n_e + 2n_o)/3 is kept constant.</p>"""),
("How the computation works", """
<ol><li>The sample is cut into <b>thin layers</b> along the light path.</li>
<li>In each layer the orientation of the molecules (the <b>director</b>) is known, from the cell geometry or the droplet configuration.</li>
<li>Each layer acts as a small birefringent plate with effective index n_eff(θ) = n_o n_e / √(n_e² cos²θ + n_o² sin²θ). The polarization state is updated layer by layer (<b>Jones calculus</b>), for all pixels and wavelengths at once.</li>
<li>The analyzer gives the transmitted intensity at each wavelength between 400 and 700 nm.</li>
<li>The spectrum is converted into the perceived colour with the <b>CIE 1931</b> colour-matching functions and the <b>sRGB</b> colour space.</li></ol>
<p>The computation is checked by automated tests against exact formulas: planar cell, twisted nematic cell (Gooch–Tarry formula), energy conservation, dark state above T_NI, symmetry of radial droplets.</p>"""),
("Things to try", """
<ol><li><b>Half-wave plate</b>: Cell tab, set the thickness shown as «half-wave plate» (about 1.5 µm for 5CB). With parallel polarizers the cell turns almost black.</li>
<li><b>Michel-Lévy chart</b>: turn on the wedge cell from 0 to 6 µm and compare 5CB with the low-birefringence material.</li>
<li><b>Transition</b>: bring the temperature close to T_NI and watch the colours move down the chart to black.</li>
<li><b>LCD display</b>: twist 90°, angle 0°, crossed polarizers. For some thicknesses almost all the light passes (first Gooch–Tarry minimum).</li>
<li><b>Bipolar droplet</b>: rotate the stage and watch the dark regions change when the axis is parallel to a polarizer.</li></ol>"""),
("Limits of the model", """
<ul><li>Material values are indicative; the temperature model describes trends, not precise values near the transition.</li>
<li>The tilt due to an electric field is imposed, not computed from the elastic energy.</li>
<li>Diffraction, surface reflections, absorption and scattering are not included.</li>
<li>The droplet director fields are simplified analytic models of the real configurations.</li></ul>"""),
]

TESTI = {"it": IT, "en": EN}


def capitoli():
    return TESTI[lingua.attuale()]


def html(stampa=False):
    titoli, testo = ("#3b1d8f", "#111111") if stampa else ("#c9b5ff", "#e8e8e8")
    bordo = "#9a8fc7" if stampa else "#5a4a8f"
    nome = lingua.T("Guida d'uso")
    o = [f"<style>body,td,li,p{{color:{testo};font-family:'Segoe UI';}} h1,h2{{color:{titoli};font-family:'Segoe UI';}}</style>",
         f"<h1>{APP_NAME} {__version__} – {nome}</h1><p>© {ANNO} {SVILUPPATORE}</p>"]
    for i, (t, c) in enumerate(capitoli(), 1):
        capo = ' style="page-break-before:always"' if stampa and i > 1 else ""
        o.append(f'<h2{capo}><a name="c{i}"></a>{i}. {t}</h2>'
                 + c.replace('<table border="1"', f'<table border="1" style="border-collapse:collapse;border-color:{bordo}" width="100%"')
                 .replace("<tr><td>", '<tr><td width="30%">'))
    return "".join(o)


def salva_pdf(p):
    from PySide6.QtCore import QMarginsF
    from PySide6.QtGui import QPageLayout, QPageSize, QPdfWriter, QTextDocument
    open(p, "wb").close()          # fails at once if the file is open elsewhere
    w = QPdfWriter(str(p))
    w.setPageSize(QPageSize(QPageSize.A4))
    w.setPageMargins(QMarginsF(0, 0, 0, 0), QPageLayout.Millimeter)
    w.setTitle(APP_NAME)
    d = QTextDocument()
    f = d.defaultFont()
    f.setPointSize(10)
    d.setDefaultFont(f)
    d.setHtml(html(True))
    d.print_(w)
    del d, w
    if not Path(p).stat().st_size:
        raise OSError(str(p))
