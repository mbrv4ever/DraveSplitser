# DraveSplitser - snelgids (PDF) met een echte schermafbeelding van de app.  Draaien: py -3.12 maak_snelgids.py
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(HERE)
G = os.path.join(HERE, "gids")
os.makedirs(G, exist_ok=True)

# 1. schermafbeelding: het venster met een voorbeeld-liedje, halverwege
import main
from PyQt6.QtWidgets import QApplication
app = QApplication([])
v = main.Venster()
v.resize(780, 820)
v.lied.setText(main.T("gekozen") % ("Mijn liedje.mp3", "3:30"))
v.bstart.setEnabled(False); v.bstop.setEnabled(True)
v.balk.setValue(42)
v.status.setText(main.T("bezig") % (42, main.nette_tijd(95)))
app.processEvents()
v.grab().save(os.path.join(G, "scherm.png"))


# 2. de gids
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
t = ParagraphStyle('t', fontName='Helvetica-Bold', fontSize=26, leading=32, textColor='#4a3d8f', spaceAfter=8)
h = ParagraphStyle('h', fontName='Helvetica-Bold', fontSize=18, leading=24, textColor='#4a3d8f', spaceBefore=10, spaceAfter=4, keepWithNext=1)
b = ParagraphStyle('b', fontName='Helvetica', fontSize=14, leading=18, spaceAfter=4)
k = ParagraphStyle('k', parent=b, fontSize=11, leading=14, alignment=1, textColor='#555555')
L = [Image(os.path.join(HERE, 'assets', 'icon_512.png'), 2.6 * cm, 2.6 * cm, hAlign='LEFT'), Paragraph('DraveSplitser - snelgids', t),
     Paragraph('Versie 1.1.0. Haal een liedje uit elkaar: de zang, de drums, de bas en de rest. Zo maak je je eigen karaoke-versie, '
               'houd je alleen een schone stem over, schrijf je de songtekst uit of knip je samples. Alles gebeurt op je eigen pc, zonder internet.', b)]
def blok(kop, regels):
    L.append(Paragraph(kop, h))
    for x in regels: L.append(Paragraph('&bull; ' + x, b))
blok('1. Starten', ['Pak de zip uit naar een vaste map en dubbelklik op <b>DraveSplitser.exe</b>.',
     'Windows zegt misschien "Windows heeft uw pc beveiligd". Klik op <b>Meer informatie</b> en dan op <b>Toch uitvoeren</b>.'])
blok('2. Een liedje kiezen', ['<b>Sleep</b> je liedje in het grote vak, of klik op <b>Kies liedje</b>.',
     'Het werkt met <b>mp3, wav, flac en ogg</b>. Je ziet de naam en hoe lang het liedje duurt.'])
L.append(Image(os.path.join(G, 'scherm.png'), 8.3 * cm, 8.3 * cm))
L.append(Paragraph('DraveSplitser aan het werk: de balk laat zien hoe ver hij is, en hoe lang het nog duurt.', k))
blok('3. Kiezen wat je wilt', ['<b>Zonder zang</b>: het liedje zonder stem. Je eigen karaoke-versie.',
     '<b>Instrumenten los</b>: vier bestanden: zang, drums, bas en de rest (gitaar, piano en zo).',
     '<b>Schone stem</b>: alleen de stem, zonder muziek.',
     '<b>Songtekst met tijden</b>: de woorden van het liedje, met wanneer ze gezongen worden. Je krijgt een <b>.srt</b> (ondertitels voor een filmpje) en een <b>.lrc</b> (songtekst voor karaoke).',
     '<b>Samples voor DraveSound</b>: korte loops van 4 maten van elk instrument, in het <b>originele tempo</b> en allemaal even hard. Ze staan in het mapje <b>samples</b>. Het tempo staat in de naam, bijvoorbeeld <b>(89 BPM)</b>. DraveSound (vanaf 0.36) leest dat: zet je project op hetzelfde tempo, dan klinkt de loop precies zoals in het liedje.',
     'Je mag er meer tegelijk aanzetten. De eerste drie kosten samen niet meer tijd. De songtekst duurt wel wat langer.'])
blok('4. Start', ['Klik op <b>Start</b>. De balk loopt vol en je ziet hoe lang het nog duurt.',
     'Een liedje van 3,5 minuut duurt ongeveer <b>2 tot 3 minuten</b>. Op een snelle pc gaat het sneller.',
     'Wil je stoppen? Klik op <b>Stop</b>.',
     '<b>Sneltoetsen:</b> Enter = Start, Esc = Stop, Ctrl+O = liedje kiezen. Met <b>Tab</b> ga je langs de knoppen: een <b>gele rand</b> laat zien waar je bent.'])
blok('5. Klaar', ['Je hoort een piepje. Klik op <b>Open de map</b>.',
     'De nieuwe bestanden staan in de map <b>Gesplitst</b>, in de map van de app zelf. Elk liedje krijgt daar een eigen mapje.',
     'Het zijn gewone wav-bestanden. Ze werken in elke muziekspeler, en ook in DraveSound en DraveKaraoke.'])
blok('Goed om te weten', ['DraveSplitser werkt <b>helemaal offline</b>. Er gaat niets naar internet.',
     'Het werk doet <b>Demucs</b>, van Meta (gratis, MIT-licentie). Het model zit al in de map.',
     'Voor de <b>songtekst</b> is een spraakmodel nodig (Whisper, ongeveer 470 MB). Dat wordt <b>één keer</b> gedownload, de eerste keer dat je songtekst aanzet. Daarna werkt ook dat offline.',
     'De songtekst is niet altijd foutloos. Zang is moeilijker dan praten. Kijk hem even na.',
     'Gebruik het alleen met muziek die je <b>zelf mag gebruiken</b>.',
     'Het werkt het best met <b>moderne liedjes</b> met een duidelijke zanger. Bij oude of zwaar bewerkte opnames kan de stem vervormd of als een echo klinken.',
     'Niet elk liedje gaat perfect. Soms hoor je in "zonder zang" nog een klein beetje stem.',
     'Zit er (bijna) geen zang in je liedje, zoals bij een orkeststuk? Dan zegt DraveSplitser dat erbij. De schone stem is dan stil.'])
blok('Als iets niet werkt', ['<b>Mijn liedje is een m4a of een video.</b> Zet het eerst om naar mp3, bijvoorbeeld met DraveConvert.',
     '<b>Hij doet niets.</b> Kijk in de map <b>cache</b> naast de app: in error.log staat wat er mis ging.'])
L.append(Spacer(1, 10)); L.append(Paragraph('Dravenlock (Roger &amp; Claudio) - gratis, steun via paypal.me/roger076 - service@dravenlock.nl', b))
SimpleDocTemplate(os.path.join(HERE, 'DraveSplitser-Snelgids.pdf'), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                  topMargin=1.6 * cm, bottomMargin=1.6 * cm, title='DraveSplitser snelgids').build(L)
print('snelgids klaar')
