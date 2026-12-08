# -*- coding: utf-8 -*-
"""DraveSplitser deel 4 en 5 (Roger & Claudio, 08-12-2026).

Deel 4 - Songtekst met tijden: de schone stem gaat door faster-whisper (net als DraveSchrijf)
         en wordt een .srt (ondertitels) en een .lrc (songtekst met tijden, voor karaoke).
Deel 5 - Samples: de losse instrumenten worden in loops van 4 maten geknipt, in het ORIGINELE tempo
         (pa 08-12: "het moet wel origineel klinken"). Het tempo staat in de naam, bv. "(89 BPM)";
         DraveSound 0.36+ leest dat en rekt de loop goed mee naar het tempo van het project.
"""
import os
import re
import numpy as np

WHISPER = "small"                       # goed genoeg voor zang, ~470 MB, één keer downloaden
DOEL_BPM = 120.0                        # DraveSound: REFERENCE_BPM = 120

# Zinnen die Whisper soms verzint uit muziek of stilte
SPOOK = ["ondertiteld door", "ondertiteling", "bedankt voor het kijken", "bedankt voor het luisteren",
         "abonneer", "amara.org", "copyright", "thank you for watching", "subtitles by", "thanks for watching"]


# ------------------------------------------------------------------ deel 4: songtekst
def whisper_pad(modelmap):
    """Map van het whisper-model in de app-map, of None als hij er nog niet is."""
    basis = os.path.join(modelmap, "hf", "models--Systran--faster-whisper-%s" % WHISPER, "snapshots")
    if os.path.isdir(basis):
        for d in sorted(os.listdir(basis)):
            p = os.path.join(basis, d)
            if os.path.isfile(os.path.join(p, "model.bin")):
                return p
    return None


def _schoon(tekst):
    t = (tekst or "").strip()
    t = re.sub(r"[\[\(\*♪].*?[\]\)\*♪]", "", t).strip()        # [Muziek], (applaus), ♪ ... ♪
    t = t.strip("♪ ").strip()
    if not t or not re.search(r"\w", t):
        return ""
    laag = t.lower()
    if any(z in laag for z in SPOOK):
        return ""
    return t


def _srt_tijd(s):
    ms = int(round(max(0.0, s) * 1000))
    return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


def _lrc_tijd(s):
    cs = int(round(max(0.0, s) * 100))
    return "%02d:%02d.%02d" % (cs // 6000, cs // 100 % 60, cs % 100)


def songtekst(stem, sr, modelmap, uitmap, basis, titel, melding, stop):
    """stem: torch-tensor (2, n) van de schone stem. Schrijft .srt en .lrc. Geeft (aantal regels, taal)."""
    import julius
    import torch
    from faster_whisper import WhisperModel
    pad = whisper_pad(modelmap)
    if pad is None:
        melding("download")
        from faster_whisper.utils import download_model
        pad = download_model(WHISPER, cache_dir=os.path.join(modelmap, "hf"))
    melding("luisteren")
    mono = stem.mean(0)
    if sr != 16000:
        mono = julius.resample_frac(mono, sr, 16000)
    audio = mono.cpu().numpy().astype(np.float32)
    piek = float(np.abs(audio).max()) if audio.size else 0.0
    if piek > 0:
        audio = audio / piek * 0.9                                  # zachte zang op sterkte
    model = WhisperModel(pad, device="cpu", compute_type="int8", cpu_threads=max(1, (os.cpu_count() or 2) - 1))
    vad = dict(threshold=0.3, min_speech_duration_ms=150, min_silence_duration_ms=800, speech_pad_ms=400)
    segs, info = model.transcribe(audio, beam_size=5, vad_filter=True, vad_parameters=vad,
                                  condition_on_previous_text=False)
    regels = []
    for s in segs:
        if stop():
            raise KeyboardInterrupt
        if getattr(s, "no_speech_prob", 0.0) >= 0.8:
            continue
        t = _schoon(s.text)
        if t:
            regels.append((s.start, s.end, t))
    with open(os.path.join(uitmap, "%s - songtekst.srt" % basis), "w", encoding="utf-8") as f:
        for i, (a, b, t) in enumerate(regels, 1):
            f.write("%d\n%s --> %s\n%s\n\n" % (i, _srt_tijd(a), _srt_tijd(b), t))
    with open(os.path.join(uitmap, "%s - songtekst.lrc" % basis), "w", encoding="utf-8") as f:
        f.write("[ti:%s]\n[by:DraveSplitser]\n" % titel)
        for a, b, t in regels:
            f.write("[%s]%s\n" % (_lrc_tijd(a), t))
    return len(regels), getattr(info, "language", "?")


# ------------------------------------------------------------------ deel 5: samples
def _onset(mono, sr, hop=512):
    """Hoe hard er 'iets begint' per stukje (spectral flux). Werkt in brokken: weinig geheugen."""
    n = 2048
    if mono.size < n * 4:
        return np.zeros(1, np.float32), hop
    ramen = (mono.size - n) // hop
    venster = np.hanning(n).astype(np.float32)[None, :]
    flux, vorige = [], None
    for b in range(0, ramen, 1500):
        idx = np.arange(n)[None, :] + hop * np.arange(b, min(ramen, b + 1500))[:, None]
        spec = np.log1p(np.abs(np.fft.rfft(mono[idx] * venster, axis=1)) * 100).astype(np.float32)
        if vorige is not None:
            spec = np.vstack([vorige, spec])
        flux.append(np.maximum(0, np.diff(spec, axis=0)).sum(1))
        vorige = spec[-1:]
    flux = np.concatenate(flux)
    flux = flux - np.convolve(flux, np.ones(16) / 16, mode="same")    # alleen de pieken
    return np.maximum(flux, 0).astype(np.float32), hop


def tempo_en_start(mono, sr):
    """Schat het tempo (BPM) en waar de eerste tel valt (in samples)."""
    stap = 2 if sr > 30000 else 1                                         # halve samplerate is genoeg
    env, hop = _onset(mono[::stap], sr // stap)
    hop *= stap
    if env.size < 100 or env.max() <= 0:
        return 120.0, 0
    fps = sr / float(hop)
    env = env - env.mean()
    m = 1 << int(np.ceil(np.log2(env.size * 2)))
    F = np.fft.rfft(env, m)
    ac = np.fft.irfft(F * np.conj(F), m)[:env.size]
    beste, score = 120.0, -1e18
    for bpm in np.arange(70.0, 180.0, 0.5):
        lag = fps * 60.0 / bpm
        s = 0.0
        for k in (1, 2, 4):                                               # tel, halve maat, hele maat
            l = int(round(lag * k))
            if l < ac.size:
                s += ac[l] / k ** 0.5
        s *= np.exp(-0.5 * (np.log2(bpm / 115.0) / 0.9) ** 2)                # liever rond de 115
        if s > score:
            beste, score = bpm, s
    periode = fps * 60.0 / beste
    fasen = np.arange(0, periode, 0.5)
    tellen = np.arange(0, env.size - periode, periode)
    sc = [env[np.clip((tellen + f).astype(int), 0, env.size - 1)].sum() for f in fasen]
    start = float(fasen[int(np.argmax(sc))]) * hop
    return float(round(beste * 2) / 2), int(start)


def _rek(x, factor):
    """WSOLA: maak audio langer/korter zonder dat de toonhoogte verandert. x: (n, 2)."""
    if abs(factor - 1.0) < 1e-3:
        return x
    win, hop_uit, zoek = 2048, 1024, 512
    n = x.shape[0]
    lengte = int(round(n * factor))
    raam = np.hanning(win).astype(np.float32)[:, None]
    uit = np.zeros((lengte + win, x.shape[1]), np.float32)
    norm = np.zeros((lengte + win, 1), np.float32)
    vorige = None
    for op in range(0, lengte, hop_uit):
        ip = int(op / factor)
        if vorige is not None:
            lo, hi = max(0, ip - zoek), min(n - win, ip + zoek)
            if hi > lo:
                doel = vorige.mean(1)
                beste, bs = ip, -1e18
                for p in range(lo, hi, 16):
                    s = float(np.dot(x[p:p + win, :].mean(1), doel))
                    if s > bs:
                        beste, bs = p, s
                ip = beste
        if ip + win > n:
            stuk = np.zeros((win, x.shape[1]), np.float32)
            if n - ip > 0:
                stuk[:n - ip] = x[ip:]
        else:
            stuk = x[ip:ip + win]
        uit[op:op + win] += stuk * raam
        norm[op:op + win] += raam[:, :1]
        volg = ip + hop_uit
        vorige = x[volg:volg + win] if volg + win <= n else None
    norm[norm < 1e-6] = 1.0
    return (uit[:lengte] / norm[:lengte]).astype(np.float32)


def samples(bronnen, namen, nl_naam, sr, uitmap, basis, schrijf_np, stop, per_stuk=4, maten=4):
    """Knip per instrument tot `per_stuk` loops van `maten` maten, in het originele tempo. Geeft (bpm, aantal)."""
    drums = bronnen[namen.index("drums")] if "drums" in namen else sum(bronnen)
    mono = drums.mean(0).cpu().numpy()
    bpm, start = tempo_en_start(mono, sr)
    tel = sr * 60.0 / bpm
    lus = int(round(tel * 4 * maten))
    bpm_naam = ("%g" % bpm).replace(".", ",")
    map_s = os.path.join(uitmap, "samples")
    os.makedirs(map_s, exist_ok=True)
    aantal = 0
    for i, n in enumerate(namen):
        if stop():
            raise KeyboardInterrupt
        a = bronnen[i].cpu().numpy().T.astype(np.float32)                 # (n, 2)
        stukken = []
        p = float(start)
        while int(p) + lus <= a.shape[0]:
            stukken.append(int(p))
            p += lus
        if not stukken:
            continue
        sterk = np.array([float(np.sqrt((a[s:s + lus] ** 2).mean())) for s in stukken])
        if sterk.max() <= 1e-4:
            continue
        # de sterkste stukken, verspreid over het liedje (niet allemaal naast elkaar)
        kandidaten = [k for k in np.argsort(-sterk) if sterk[k] > 0.25 * sterk.max()]
        gekozen = []
        for k in kandidaten:
            if all(abs(k - g) > 1 for g in gekozen):
                gekozen.append(k)
            if len(gekozen) >= per_stuk:
                break
        for nr, k in enumerate(sorted(gekozen), 1):
            stuk = a[stukken[k]:stukken[k] + lus].copy()                    # origineel tempo: niets oprekken
            piek = float(np.abs(stuk).max())
            if piek > 1e-4:
                stuk = stuk / piek * 0.89                                    # alle loops even hard (-1 dB)
            f = min(256, lus // 8)                                          # zachte randen, geen klik
            stuk[:f] *= np.linspace(0, 1, f)[:, None]
            stuk[-f:] *= np.linspace(1, 0, f)[:, None]
            schrijf_np(os.path.join(map_s, "%s - %s loop %d (%s BPM).wav" % (basis, nl_naam.get(n, n), nr, bpm_naam)), stuk)
            aantal += 1
    return bpm, aantal
