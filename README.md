# DraveSplitser

![DraveSplitser](gids/scherm.png)

**NL** · Haal een liedje uit elkaar: de zang, de drums, de bas en de rest.
Maak je eigen karaoke-versie (zonder zang), luister naar de instrumenten los, of houd alleen een schone stem over.
Nieuw in 1.1: schrijf de **songtekst met tijden** uit (.srt en .lrc) en knip **samples** (loops van 4 maten) voor DraveSound.
Alles gebeurt **offline** op je eigen pc. Er gaat niets naar internet.

**EN** · Take a song apart: vocals, drums, bass and the rest.
Make your own karaoke version (without vocals), listen to the instruments separately, or keep only a clean voice.
New in 1.1: write out the **lyrics with timing** (.srt and .lrc) and cut **samples** (4-bar loops) for DraveSound.
Everything runs **offline** on your own pc. Nothing is sent to the internet.

## Downloaden / Download

Pak de zip van de [nieuwste release](https://github.com/mbrv4ever/DraveSplitser/releases/latest), pak hem uit en start **DraveSplitser.exe**.
Windows, geen Python nodig. Het model zit er al in. Voor de songtekst wordt één keer een spraakmodel gedownload (ongeveer 470 MB).

Download the zip from the [latest release](https://github.com/mbrv4ever/DraveSplitser/releases/latest), unzip it and start **DraveSplitser.exe**.
Windows, no Python needed. The model is included. For lyrics a speech model is downloaded once (about 470 MB).

## Hoe werkt het / How it works

1. Sleep een liedje in het venster (mp3, wav, flac, ogg) / Drag a song into the window.
2. Kies: **zonder zang**, **instrumenten los**, **schone stem**, **songtekst** of **samples** / Choose: without vocals, instruments apart, clean voice, lyrics or samples.
3. Klik op **Start**. De balk laat zien hoe lang het nog duurt / Click Start. The bar shows how long it takes.
4. De wav-bestanden staan in de map **Gesplitst** naast de app / The wav files are in the **Split** folder next to the app.
5. De .lrc werkt in **DraveKaraoke** (tekst loopt mee). De samples hebben het tempo in de naam, bv. *(89 BPM)*: DraveSound 0.36+ leest dat. / The .lrc works in DraveKaraoke; the samples carry their tempo in the name, which DraveSound 0.36+ reads.

Werkt het best met moderne liedjes met een duidelijke zanger. Bij oude of zwaar bewerkte opnames kan de stem vervormd klinken.
Works best with modern songs with a clear singer. Old or heavily processed recordings may sound distorted.

Gebruik het alleen met muziek die je zelf mag gebruiken. / Only use it with music you are allowed to use.

## Met dank aan / Credits

Het splitsen gebeurt met **[Demucs](https://github.com/adefossez/demucs)** (Meta, MIT-licentie), model *htdemucs*.
De songtekst met **[faster-whisper](https://github.com/SYSTRAN/faster-whisper)** (MIT-licentie), model *small* van OpenAI Whisper.

---

Dravenlock (Roger & Claudio) · gratis / free · [dravenlock.nl](https://dravenlock.nl) · steun / support: [paypal.me/roger076](https://paypal.me/roger076) · service@dravenlock.nl

Licentie / Licence: GPL-3.0
