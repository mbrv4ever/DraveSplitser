# -*- coding: utf-8 -*-
"""DraveSplitser - haal een liedje uit elkaar (Dravenlock, Roger & Claudio, 07-12-2026).

Sleep een liedje erin (mp3, wav, flac, ogg) en kies:
  1. Zonder zang      -> je eigen karaoke-versie
  2. Instrumenten los -> zang, drums, bas en de rest, elk een eigen bestand
  3. Schone stem      -> alleen de stem, zonder muziek
  4. Songtekst        -> de woorden met tijden (.srt ondertitels en .lrc voor karaoke)
  5. Samples          -> loops van 4 maten in het originele tempo, klaar voor DraveSound
Het werk doet Demucs (van Meta, MIT-licentie), offline op de processor.
Alles blijft in de map van de app (cache\\) en naast je liedje. Niets gaat naar internet.
"""
import locale
import os
import sys
import time
import traceback
import webbrowser

HERE = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache")
MODELMAP = os.path.join(CACHE, "modellen")
os.makedirs(MODELMAP, exist_ok=True)
# Het model staat in de app-map (niet in AppData of op C:)
os.environ["HF_HUB_CACHE"] = os.path.join(MODELMAP, "hf")
os.environ["TORCH_HOME"] = MODELMAP
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
# Staat het model er al? Dan helemaal offline: niet eens even bij Hugging Face aankloppen
# (alleen als ook het spraakmodel voor de songtekst er al is, anders kan dat niet meer gedownload worden)
if os.path.isdir(os.path.join(MODELMAP, "hf", "models--adefossez--HTDemucs")) and \
        os.path.isdir(os.path.join(MODELMAP, "hf", "models--Systran--faster-whisper-small", "snapshots")):
    os.environ["HF_HUB_OFFLINE"] = "1"

VERSIE = "1.1.0"
DONEER = "https://paypal.me/roger076"
MAIL = "service@dravenlock.nl"


def log_fout(tekst):
    try:
        with open(os.path.join(CACHE, "error.log"), "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + tekst + "\n")
    except Exception:
        pass


def _uitzondering(t, v, tb):
    log_fout("".join(traceback.format_exception(t, v, tb)))
    sys.__excepthook__(t, v, tb)


sys.excepthook = _uitzondering

# ---------------------------------------------------------------- taal
try:
    _taal = (locale.getdefaultlocale()[0] or "").lower()
except Exception:
    _taal = ""
NL = _taal.startswith("nl") or not _taal

TX = {
    "titel": ("DraveSplitser", "DraveSplitser"),
    "sub": ("Haal een liedje uit elkaar: zang, drums, bas en de rest.",
            "Take a song apart: vocals, drums, bass and the rest."),
    "sleep": ("Sleep je liedje hierheen", "Drag your song here"),
    "kies": ("Kies liedje", "Choose song"),
    "wat": ("Wat wil je maken?", "What do you want to make?"),
    "o1": ("Zonder zang  (je eigen karaoke)", "Without vocals  (your own karaoke)"),
    "o2": ("Instrumenten los  (zang, drums, bas, rest)", "Instruments apart  (vocals, drums, bass, rest)"),
    "o3": ("Schone stem  (alleen de stem)", "Clean voice  (vocals only)"),
    "o4": ("Songtekst met tijden  (ondertitels + karaoke)", "Lyrics with timing  (subtitles + karaoke)"),
    "o5": ("Samples voor DraveSound  (loops van 4 maten)", "Samples for DraveSound  (4-bar loops)"),
    "download": ("Het spraakmodel wordt gedownload (eenmalig, ongeveer 470 MB)…",
                 "Downloading the speech model (once, about 470 MB)…"),
    "luisteren": ("De songtekst wordt uitgeschreven… (dit duurt even)", "Writing out the lyrics… (this takes a while)"),
    "knippen": ("Samples knippen…", "Cutting samples…"),
    "res_tekst": ("Songtekst: %d regels (taal: %s)", "Lyrics: %d lines (language: %s)"),
    "geen_tekst": ("Songtekst: geen woorden gevonden.", "Lyrics: no words found."),
    "res_samples": ("Samples: %d loops in de map 'samples' (tempo %s BPM)", "Samples: %d loops in the 'samples' folder (tempo %s BPM)"),
    "geen_spraakmodel": ("Het spraakmodel voor de songtekst kon niet worden gedownload. Zet internet aan en probeer opnieuw (één keer, ongeveer 470 MB).",
                         "The speech model for the lyrics could not be downloaded. Connect to the internet and try again (once, about 470 MB)."),
    "start": ("▶  Start", "▶  Start"),
    "stop": ("■  Stop", "■  Stop"),
    "open": ("Open de map", "Open folder"),
    "info": ("ⓘ  Info", "ⓘ  Info"),
    "doneer": ("♥  Doneer", "♥  Donate"),
    "geen": ("Nog geen liedje gekozen.", "No song chosen yet."),
    "gekozen": ("%s  (%s)\nAnder liedje? Sleep het hierheen of kies opnieuw.", "%s  (%s)\nAnother song? Drag it here or choose again."),
    "tip_start": ("Start  (Enter)", "Start  (Enter)"),
    "tip_stop": ("Stop  (Esc)", "Stop  (Esc)"),
    "tip_kies": ("Kies een liedje  (Ctrl+O)", "Choose a song  (Ctrl+O)"),
    "niets_aan": ("Zet minstens één keuze aan.", "Turn on at least one choice."),
    "laden": ("Het oor wordt geladen…", "Loading the model…"),
    "lezen": ("Het liedje wordt gelezen…", "Reading the song…"),
    "bezig": ("Bezig: %d%%   (nog ongeveer %s)", "Working: %d%%   (about %s left)"),
    "opslaan": ("Bestanden opslaan…", "Saving files…"),
    "klaar": ("Klaar! De bestanden staan in:\n%s", "Done! The files are in:\n%s"),
    "weinig_zang": ("Let op: er is maar weinig zang gevonden. De schone stem is daarom zacht of stil.",
                    "Note: only a little singing was found. The clean voice is therefore quiet or silent."),
    "gestopt": ("Gestopt.", "Stopped."),
    "fout": ("Dat lukte niet:\n%s", "That did not work:\n%s"),
    "geen_model": ("Het model is er nog niet en kan niet worden gedownload. Zet internet aan en probeer opnieuw (één keer, 80 MB).",
                   "The model is missing and could not be downloaded. Connect to the internet and try again (once, 80 MB)."),
    "kies_titel": ("Kies een liedje", "Choose a song"),
    "filter": ("Muziek (*.mp3 *.wav *.flac *.ogg)", "Music (*.mp3 *.wav *.flac *.ogg)"),
    "min": ("%d min", "%d min"),
    "sec": ("%d sec", "%d sec"),
    "info_tekst": ("DraveSplitser %s\n\nHaalt een liedje uit elkaar met Demucs (Meta, MIT-licentie).\n"
                   "Werkt offline op je eigen pc. Er gaat niets naar internet.\n\n"
                   "Gebruik het alleen met muziek die je zelf mag gebruiken.\n\n"
                   "Dravenlock (Roger & Claudio) - gratis.\nSteun: paypal.me/roger076\n%s",
                   "DraveSplitser %s\n\nTakes a song apart with Demucs (Meta, MIT licence).\n"
                   "Works offline on your own pc. Nothing is sent to the internet.\n\n"
                   "Only use it with music you are allowed to use.\n\n"
                   "Dravenlock (Roger & Claudio) - free.\nSupport: paypal.me/roger076\n%s"),
    "snelgids": ("?  Snelgids", "?  Quick guide"),
}


def T(k):
    return TX[k][0 if NL else 1]


from PyQt6.QtCore import Qt, QThread, pyqtSignal, QUrl, QSize
from PyQt6.QtGui import QIcon, QFont, QDesktopServices, QPixmap, QKeySequence, QShortcut
from PyQt6.QtWidgets import (QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QCheckBox,
                             QFileDialog, QProgressBar, QMessageBox, QFrame)

STIJL = """
QWidget { background:#16131f; color:#ece8f5; font-family:'Segoe UI'; }
QLabel#titel { font-size:30px; font-weight:bold; color:#b59cff; }
QLabel#sub { font-size:17px; color:#c9c1dd; }
QFrame#sleep { border:3px dashed #4a3d66; border-radius:16px; background:#1d1929; }
QFrame#sleep[actief="true"] { border-color:#b59cff; background:#251f36; }
QFrame#sleep:focus { border:3px solid #f0c850; }
QLabel#sleeptekst { font-size:20px; color:#ece8f5; background:transparent; }
QPushButton { background:#2a2340; border:2px solid #4a3d66; border-radius:12px; padding:12px 20px; font-size:18px; }
QPushButton:hover { border-color:#b59cff; }
QPushButton:focus { border:3px solid #f0c850; }
QPushButton:disabled { color:#a59fbf; border-color:#3d3356; background:#1f1a2d; }
QPushButton#start { background:#7F77DD; color:#ffffff; font-weight:bold; font-size:21px; border-color:#9d95f0; }
QPushButton#start:focus { border:3px solid #f0c850; }
QPushButton#start:disabled { background:#2c2645; color:#b3acd0; border-color:#3d3356; }
QPushButton#klein { font-size:15px; padding:8px 14px; }
QCheckBox { font-size:19px; spacing:12px; padding:6px; }
QCheckBox::indicator { width:28px; height:28px; border:2px solid #7F77DD; border-radius:6px; background:#1d1929; }
QCheckBox::indicator:checked { background:#7F77DD; image:url(VINKJE_PAD); }
QCheckBox:focus { border:2px solid #f0c850; border-radius:8px; }
QCheckBox:disabled { color:#a59fbf; }
QProgressBar { border:2px solid #4a3d66; border-radius:10px; text-align:center; height:30px; font-size:16px; background:#1d1929; }
QProgressBar::chunk { background:#7F77DD; border-radius:8px; }
QLabel#status { font-size:18px; color:#ece8f5; }
"""
STIJL = STIJL.replace("VINKJE_PAD", os.path.join(HERE, "assets", "vinkje.png").replace("\\", "/"))


def nette_tijd(s):
    s = max(0, int(s))
    return T("min") % round(s / 60.0) if s >= 90 else T("sec") % s


class Werker(QThread):
    voortgang = pyqtSignal(int, str)
    klaar = pyqtSignal(str, str)
    fout = pyqtSignal(str)

    def __init__(self, pad, karaoke, los, stem, tekst=False, samp=False):
        super().__init__()
        self.pad, self.karaoke, self.los, self.stem = pad, karaoke, los, stem
        self.tekst, self.samp = tekst, samp
        self._stop = False

    def stop(self):
        self._stop = True

    def run(self):
        try:
            self.voortgang.emit(0, T("laden"))
            import numpy as np
            import soundfile as sf
            import torch
            from demucs.pretrained import get_model
            from demucs.apply import apply_model
            import julius
            torch.set_num_threads(max(1, (os.cpu_count() or 2) - 1))
            try:
                model = get_model("htdemucs")
            except Exception as e:
                log_fout("model: %r" % e)
                self.fout.emit(T("geen_model"))
                return
            model.eval()
            self.voortgang.emit(0, T("lezen"))
            data, sr = sf.read(self.pad, dtype="float32", always_2d=True)       # (n, kanalen)
            wav = torch.from_numpy(data.T.copy())
            if wav.shape[0] == 1:
                wav = wav.repeat(2, 1)
            elif wav.shape[0] > 2:
                wav = wav[:2]
            if sr != model.samplerate:
                wav = julius.resample_frac(wav, sr, model.samplerate)
            ref = wav.mean(0)
            gem, sd = ref.mean(), ref.std() + 1e-8
            wav = (wav - gem) / sd
            begin = time.time()
            lengte = wav.shape[-1]
            self.voortgang.emit(1, T("bezig") % (1, nette_tijd(lengte / model.samplerate * 0.7)))

            def terug(d):
                if self._stop:
                    raise KeyboardInterrupt
                try:
                    if d.get("state") != "end":
                        return
                    totaal = d.get("audio_length") or lengte
                    stuk = int(model.segment * model.samplerate) if hasattr(model, "segment") else 0
                    pct = min(98, int(100 * (int(d.get("segment_offset", 0)) + stuk) / max(1, totaal)))
                except Exception:
                    return
                verstreken = time.time() - begin
                rest = verstreken / max(pct, 1) * (100 - pct) if pct >= 3 else lengte / model.samplerate * 0.7
                self.voortgang.emit(pct, T("bezig") % (pct, nette_tijd(rest)))

            with torch.no_grad():
                bronnen = apply_model(model, wav[None], device="cpu", split=True, overlap=0.25, shifts=1,
                                      progress=False, callback=terug)[0]
            bronnen = bronnen * sd + gem
            namen = list(model.sources)                                           # drums, bass, other, vocals
            self.voortgang.emit(99, T("opslaan"))
            basis = os.path.splitext(os.path.basename(self.pad))[0]
            uitmap = os.path.join(HERE, "Gesplitst" if NL else "Split", basis)          # in de map van de app zelf
            os.makedirs(uitmap, exist_ok=True)
            sr_uit = model.samplerate

            def schrijf(naam, t):
                a = t.cpu().numpy().T
                piek = float(np.abs(a).max()) if a.size else 0.0
                if piek > 0.999:
                    a = a / piek * 0.999
                sf.write(os.path.join(uitmap, "%s - %s.wav" % (basis, naam)), a, sr_uit, subtype="PCM_16")

            nl_naam = {"drums": "drums", "bass": "bas", "other": "rest", "vocals": "zang"} if NL else \
                {"drums": "drums", "bass": "bass", "other": "other", "vocals": "vocals"}
            if self.karaoke:
                zonder = sum(bronnen[i] for i, n in enumerate(namen) if n != "vocals")
                schrijf("zonder zang" if NL else "without vocals", zonder)
            if self.stem:
                schrijf("schone stem" if NL else "clean voice", bronnen[namen.index("vocals")])
            if self.los:
                for i, n in enumerate(namen):
                    schrijf(nl_naam.get(n, n), bronnen[i])
            # zit er wel zang in? (zang veel zachter dan de muziek = waarschijnlijk geen zanger)
            def sterkte(t):
                return float(t.pow(2).mean().sqrt())
            zang_s = sterkte(bronnen[namen.index("vocals")])
            muziek_s = sterkte(sum(bronnen[i] for i, n in enumerate(namen) if n != "vocals"))
            weinig = muziek_s > 0 and zang_s < 0.15 * muziek_s
            extra_regels = []
            if self.samp:
                import extra
                self.voortgang.emit(-1, T("knippen"))
                bpm, n = extra.samples(bronnen, namen, nl_naam, sr_uit, uitmap, basis,
                                       lambda p, a: sf.write(p, np.clip(a, -0.999, 0.999), sr_uit, subtype="PCM_16"),
                                       lambda: self._stop)
                extra_regels.append(T("res_samples") % (n, ("%g" % bpm).replace(".", ",") if NL else "%g" % bpm))
            if self.tekst:
                import extra
                def melding(k):
                    self.voortgang.emit(-1, T(k))
                try:
                    n, taal = extra.songtekst(bronnen[namen.index("vocals")], sr_uit, MODELMAP, uitmap, basis,
                                              os.path.basename(self.pad), melding, lambda: self._stop)
                except KeyboardInterrupt:
                    raise
                except Exception:
                    log_fout("songtekst: " + traceback.format_exc())
                    if extra.whisper_pad(MODELMAP) is None:
                        raise RuntimeError(T("geen_spraakmodel"))
                    raise
                extra_regels.append(T("res_tekst") % (n, taal) if n else T("geen_tekst"))
            if weinig:
                extra_regels.append(T("weinig_zang"))
            self.klaar.emit(uitmap, "\n".join(extra_regels))
        except KeyboardInterrupt:
            self.fout.emit("__stop__")
        except Exception as e:
            log_fout(traceback.format_exc())
            self.fout.emit(T("fout") % e)


class Sleepvak(QFrame):
    def __init__(self, venster):
        super().__init__()
        self.venster = venster
        self.setObjectName("sleep")
        self.setAcceptDrops(True)
        self.setMinimumHeight(170)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        lay = QVBoxLayout(self)
        self.tekst = QLabel(T("sleep"))
        self.tekst.setObjectName("sleeptekst")
        self.tekst.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.tekst.setWordWrap(True)
        lay.addWidget(self.tekst)
        self.knop = QPushButton("  " + T("kies"))
        self.knop.setToolTip(T("tip_kies"))
        mp = os.path.join(HERE, "assets", "map.png")
        if os.path.exists(mp):
            self.knop.setIcon(QIcon(mp)); self.knop.setIconSize(QSize(26, 26))
        self.knop.clicked.connect(venster.kies)
        rij = QHBoxLayout(); rij.addStretch(1); rij.addWidget(self.knop); rij.addStretch(1)
        lay.addLayout(rij)

    def keyPressEvent(self, e):
        if e.key() in (Qt.Key.Key_Space, Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.venster.kies()
        else:
            super().keyPressEvent(e)

    def _actief(self, aan):
        self.setProperty("actief", "true" if aan else "false")
        self.style().unpolish(self)
        self.style().polish(self)

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()
            self._actief(True)

    def dragLeaveEvent(self, e):
        self._actief(False)

    def dropEvent(self, e):
        self._actief(False)
        for u in e.mimeData().urls():
            p = u.toLocalFile()
            if p and os.path.isfile(p):
                self.venster.zet_liedje(p)
                break

    def mousePressEvent(self, e):
        self.venster.kies()


class Venster(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DraveSplitser")
        ico = os.path.join(HERE, "assets", "icon.ico")
        if os.path.exists(ico):
            self.setWindowIcon(QIcon(ico))
        self.setStyleSheet(STIJL)
        self.resize(780, 820)
        self.pad = None
        self.werker = None
        self.uitmap = None

        lay = QVBoxLayout(self)
        lay.setContentsMargins(26, 20, 26, 20)
        lay.setSpacing(12)
        kop = QHBoxLayout()
        logo = QLabel()
        lp = os.path.join(HERE, "assets", "logo_t.png")
        if os.path.exists(lp):
            logo.setPixmap(QPixmap(lp).scaled(64, 64, Qt.AspectRatioMode.KeepAspectRatio,
                                              Qt.TransformationMode.SmoothTransformation))
        kop.addWidget(logo)
        tk = QVBoxLayout()
        t = QLabel(T("titel")); t.setObjectName("titel")
        s = QLabel(T("sub")); s.setObjectName("sub"); s.setWordWrap(True)
        tk.addWidget(t); tk.addWidget(s)
        kop.addLayout(tk, 1)
        lay.addLayout(kop)

        self.sleep = Sleepvak(self)
        lay.addWidget(self.sleep)
        self.lied = self.sleep.tekst          # de naam van het gekozen liedje staat in het vak zelf

        w = QLabel(T("wat")); w.setObjectName("sub")
        lay.addWidget(w)
        self.c1 = QCheckBox(T("o1")); self.c1.setChecked(True)
        self.c2 = QCheckBox(T("o2"))
        self.c3 = QCheckBox(T("o3")); self.c3.setChecked(True)
        self.c4 = QCheckBox(T("o4"))
        self.c5 = QCheckBox(T("o5"))
        self.keuzes = (self.c1, self.c2, self.c3, self.c4, self.c5)
        for c in self.keuzes:
            lay.addWidget(c)

        rij2 = QHBoxLayout()
        self.bstart = QPushButton(T("start")); self.bstart.setObjectName("start"); self.bstart.setEnabled(False)
        self.bstart.clicked.connect(self.start)
        self.bstart.setToolTip(T("tip_start"))
        self.bstop = QPushButton(T("stop")); self.bstop.setEnabled(False); self.bstop.clicked.connect(self.stop)
        self.bstop.setToolTip(T("tip_stop"))
        self.bopen = QPushButton("  " + T("open")); self.bopen.setEnabled(False); self.bopen.clicked.connect(self.open_map)
        mp = os.path.join(HERE, "assets", "map.png")
        if os.path.exists(mp):
            self.bopen.setIcon(QIcon(mp)); self.bopen.setIconSize(QSize(26, 26))
        rij2.addWidget(self.bstart, 2); rij2.addWidget(self.bstop, 1); rij2.addWidget(self.bopen, 2)
        lay.addLayout(rij2)

        self.balk = QProgressBar(); self.balk.setRange(0, 100); self.balk.setValue(0)
        lay.addWidget(self.balk)
        self.status = QLabel(""); self.status.setObjectName("status"); self.status.setWordWrap(True)
        lay.addWidget(self.status)
        lay.addSpacing(6)

        onder = QHBoxLayout()
        for k, f in (("snelgids", self.snelgids), ("info", self.info), ("doneer", lambda: webbrowser.open(DONEER))):
            bb = QPushButton(T(k)); bb.setObjectName("klein"); bb.clicked.connect(f)
            onder.addWidget(bb)
        onder.addStretch(1)
        lay.addLayout(onder)
        lay.addStretch(1)

        # sneltoetsen
        QShortcut(QKeySequence("Ctrl+O"), self, self.kies)
        for k in ("Return", "Enter"):
            QShortcut(QKeySequence(k), self, self._enter)
        QShortcut(QKeySequence("Esc"), self, self.stop)
        self.sleep.setFocus()

    def _enter(self):
        if self.bstart.isEnabled():
            self.start()

    def kies(self):
        if self.werker:
            return
        p, _ = QFileDialog.getOpenFileName(self, T("kies_titel"), os.path.expanduser("~\\Music"), T("filter"))
        if p:
            self.zet_liedje(p)

    def zet_liedje(self, p):
        if self.werker:
            return
        self.pad = p
        duur = ""
        try:
            import soundfile as sf
            i = sf.info(p)
            sec = int(i.frames / float(i.samplerate))
            duur = "%d:%02d" % (sec // 60, sec % 60)
        except Exception:
            duur = "?"
        self.lied.setText(T("gekozen") % (os.path.basename(p), duur))
        self.bstart.setEnabled(True)
        self.status.setText("")
        self.balk.setValue(0)

    def start(self):
        if not self.pad:
            return
        if not any(c.isChecked() for c in self.keuzes):
            self.status.setText(T("niets_aan"))
            return
        self.werker = Werker(self.pad, self.c1.isChecked(), self.c2.isChecked(), self.c3.isChecked(),
                             self.c4.isChecked(), self.c5.isChecked())
        self.werker.voortgang.connect(self._voortgang)
        self.werker.klaar.connect(self._klaar)
        self.werker.fout.connect(self._fout)
        self.bstart.setEnabled(False); self.bstop.setEnabled(True); self.bopen.setEnabled(False)
        for c in self.keuzes:
            c.setEnabled(False)
        self.werker.start()

    def stop(self):
        if self.werker:
            self.werker.stop()
            self.bstop.setEnabled(False)

    def _voortgang(self, pct, tekst):
        if pct < 0:                          # bezig, maar zonder procent (songtekst, samples)
            self.balk.setRange(0, 0)
        else:
            self.balk.setRange(0, 100)
            self.balk.setValue(pct)
        self.status.setText(tekst)

    def _klaar_knoppen(self):
        self.werker = None
        self.bstart.setEnabled(bool(self.pad)); self.bstop.setEnabled(False)
        for c in self.keuzes:
            c.setEnabled(True)

    def _klaar(self, uitmap, opmerking=""):
        self.uitmap = uitmap
        self.balk.setRange(0, 100)
        self.balk.setValue(100)
        try:
            kort = os.path.relpath(uitmap, HERE)
        except ValueError:
            kort = uitmap
        self.status.setText(T("klaar") % kort + ("\n\n" + opmerking if opmerking else ""))
        self._klaar_knoppen()
        self.bopen.setEnabled(True)
        QApplication.beep()

    def _fout(self, tekst):
        self.balk.setRange(0, 100)
        self.balk.setValue(0)
        self.status.setText(T("gestopt") if tekst == "__stop__" else tekst)
        self._klaar_knoppen()

    def open_map(self):
        if self.uitmap and os.path.isdir(self.uitmap):
            os.startfile(self.uitmap)

    def snelgids(self):
        p = os.path.join(HERE, "DraveSplitser-Snelgids.pdf")
        if os.path.exists(p):
            os.startfile(p)

    def info(self):
        QMessageBox.information(self, "DraveSplitser", T("info_tekst") % (VERSIE, MAIL))

    def closeEvent(self, e):
        if self.werker:
            self.werker.stop()
            self.werker.wait(5000)
        e.accept()


def zelftest(pad):
    """Stille test van de exe zelf (geen venster): DraveSplitser.exe --zelftest liedje.wav -> cache\\zelftest.txt"""
    app = QApplication(sys.argv)
    uit = []
    w = Werker(pad, True, True, True, True, True)
    w.klaar.connect(lambda m, o: (uit.append("KLAAR " + m + (" | " + o if o else "")), app.quit()))
    w.fout.connect(lambda f: (uit.append("FOUT " + f), app.quit()))
    w.start()
    app.exec()
    w.wait()
    with open(os.path.join(CACHE, "zelftest.txt"), "w", encoding="utf-8") as f:
        f.write((uit[0] if uit else "GEEN UITKOMST") + "\n")


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--zelftest":
        zelftest(sys.argv[2])
        return
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 11))
    v = Venster()
    v.show()
    if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]):
        v.zet_liedje(sys.argv[1])
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
