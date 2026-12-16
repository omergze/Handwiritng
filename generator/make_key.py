# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, '/tmp/claude-0/s/078251412305/scratchpad/src')
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether, PageBreak, CondPageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from content import ADJ_A, ADJ_B, IND

D = '/usr/share/fonts/truetype/liberation/'
pdfmetrics.registerFont(TTFont('DV', D + 'LiberationSans-Regular.ttf'))
pdfmetrics.registerFont(TTFont('DVB', D + 'LiberationSans-Bold.ttf'))
pdfmetrics.registerFont(TTFont('DVI', D + 'LiberationSans-Italic.ttf'))
pdfmetrics.registerFont(TTFont('DVBI', D + 'LiberationSans-BoldItalic.ttf'))
pdfmetrics.registerFontFamily('DV', normal='DV', bold='DVB', italic='DVI', boldItalic='DVBI')

RED = colors.HexColor('#C0281B'); NAVY = colors.HexColor('#1F3A5F'); GREY = colors.HexColor('#555555')
H1 = ParagraphStyle('h1', fontName='DVB', fontSize=15, leading=19, textColor=NAVY, spaceAfter=3)
H2 = ParagraphStyle('h2', fontName='DVB', fontSize=11.2, leading=14, textColor=NAVY, spaceBefore=9, spaceAfter=3)
P = ParagraphStyle('p', fontName='DV', fontSize=9, leading=12.2)
PS = ParagraphStyle('ps', parent=P, fontSize=8.2, leading=10.8)
PB = ParagraphStyle('pb', parent=P, fontName='DVB')
SM = ParagraphStyle('sm', parent=P, fontSize=7.8, leading=10.2, textColor=GREY)


def p(t, st=P): return Paragraph(t, st)


def ends(lst, wrong=None):
    out = []
    for i, e in enumerate(lst):
        bad = wrong is not None and i < len(wrong) and wrong[i]
        out.append(f'<font color="#C0281B"><b>-{e}</b></font>' if bad else f'-{e}')
    return ', '.join(out)


def tbl(data, widths, bad_rows=(), head=True):
    t = Table(data, colWidths=widths, repeatRows=1 if head else 0)
    st = [('FONT', (0, 0), (-1, -1), 'DV', 8.2), ('VALIGN', (0, 0), (-1, -1), 'TOP'),
          ('GRID', (0, 0), (-1, -1), 0.3, colors.HexColor('#C9D1DC')),
          ('LEFTPADDING', (0, 0), (-1, -1), 3), ('RIGHTPADDING', (0, 0), (-1, -1), 3),
          ('TOPPADDING', (0, 0), (-1, -1), 2), ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]
    if head:
        st += [('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#DCE6F2')), ('FONT', (0, 0), (-1, 0), 'DVB', 8.2)]
    for r in bad_rows:
        st.append(('BACKGROUND', (0, r), (-1, r), colors.HexColor('#FDE9E6')))
    t.setStyle(TableStyle(st)); return t


story = []
story += [p('Correction Key – Adjektivdeklination &amp; Indirekte Fragen', H1),
          p('Level A2–B1 · personalised practice set. The red handwriting on the practice PDFs is a <b>model attempt</b>. '
            'Rows shaded <font color="#C0281B"><b>red</b></font> mark <b>deliberate study slips</b> that copy your typical mistakes '
            '(masculine Akkusativ, plural endings, mixed-up declension types, unequal endings on consecutive adjectives). '
            'Every other answer is correct. Your own Aufgabe 1 Teil A answers were not changed.', P)]

# ---------------------------------------------------------------- section 1
story.append(p('1 · Adjektivdeklination', H2))
story.append(p('<b>Five rules that decide almost every ending</b>', P))
rules = [
    '<b>1. Article shows case → adjective takes the “weak” ending:</b> after der/die/das (and dieser, jeder…): -e (Nom. sg., Akk. fem./neut.), otherwise <b>-en</b>; plural always -en.',
    '<b>2. Article without ending → adjective shows gender (mixed):</b> ein/kein/mein-/ihr- have no ending in masc. Nom. and neut. Nom./Akk. → <b>-er</b> (ein junger Mann), <b>-es</b> (ein neues Auto). Everywhere else -e / -en; plural after kein/mein = -en.',
    '<b>3. No article → adjective takes the article ending (strong):</b> Nom. -er/-e/-es/-e · Akk. -en/-e/-es/-e · Dat. <b>-em/-er/-em/-en</b> · Gen. -en/-er/-en/-er (masc./fem./neut./plural).',
    '<b>4. Consecutive adjectives always share the same ending:</b> der nette, sympathische Kollege · mit frischer, süßer Butter.',
    '<b>5. Masculine Akkusativ always ends in -en</b> (den / einen / keinen / deinen / no article … + -en). Adverbs like <i>schwer</i> in “schwer verletzt” take <b>no</b> ending.',
]
for r in rules: story.append(p(r, PS))
story.append(Spacer(1, 4))

story.append(p('<b>Your original Aufgabe 1 Teil A</b> (left untouched on the practice sheet; read from your handwriting)', P))
orig = [
    ['#', 'You wrote', 'Correct', 'Why'],
    ['1', '-e, -es', '-e, -e', 'Nom. masc. after der. Both adjectives must match: der neue, sympathische Kollege.'],
    ['2', '-e, -es', '-e, -e', 'Neut. Akk. after das → -e; second adjective must match: das lange, blaue Kleid.'],
    ['3', '-en, -en', '-en, -en', 'Dat. fem. after der (correct)'],
    ['4', '-e, -e', '-en, -en', 'Masculine Akkusativ (den berühmten, österreichischen Schauspieler).'],
    ['5', '-en, -en', '-en, -en', 'Genitiv after des (correct)'],
    ['6', '-es(?), -en', '<i>no ending</i>, -en', '“schwer” is an adverb (= sehr), so <b>dem schwer verletzten Mann</b>. The blank after “schwer” on the worksheet is misleading and should stay empty; only “verletzt<b>en</b>” (Dat. masc. after dem) needs -en, which you wrote correctly.'],
    ['7', '-e, -en', '-en, -en', 'Plural after die (Akk. Pl.): die frischen, warmen Brötchen.'],
    ['8', '-en, -es', '-en, -en', 'Genitiv Pl. after der: der hohen, unerwarteten Kosten. Not -es (that is neuter singular).'],
]
orig = [[p(c, PS) for c in r] for r in orig]
story.append(tbl(orig, [8*mm, 22*mm, 24*mm, 124*mm], bad_rows=(1, 2, 4, 6, 7, 8)))
story.append(p('Pattern: Dativ/Genitiv and plain Nominativ are your strengths; the slips are in <b>equal endings for two adjectives</b>, <b>masculine Akkusativ</b> and <b>plural</b>.', SM))

# practice tables per Aufgabe
titles = {'A2': 'Aufgabe 2 · nach dem unbestimmten Artikel', 'A3': 'Aufgabe 3 · ohne Artikel',
          'A4': 'Aufgabe 4 · gemischte Übung'}
nslip = 0
for sec in ('A2', 'A3', 'A4'):
    rows = [['#', 'Written on sheet', 'Correct', 'Case / rule']]
    bad = []
    for n in range(1, 9):
        d = ADJ_A[(sec, n)]
        wrong = [w != c for w, c in zip(d['written'], d['correct'])]
        is_bad = any(wrong)
        nslip += sum(wrong)
        txt = d['case'] if not is_bad else f"<b>{d['case'].rstrip('.')}.</b> {d['note']}"
        rows.append([p(str(n), PS), p(ends(d['written'], wrong), PS), p(ends(d['correct']), PS), p(txt, PS)])
        if is_bad: bad.append(n)
    story.append(KeepTogether([p(f'<b>{titles[sec]}</b>', P), Spacer(1, 2), tbl(rows, [8*mm, 28*mm, 22*mm, 120*mm], bad_rows=bad), Spacer(1, 4)]))

# Teil B
rows = [['Teil B', 'Sentence on the sheet', 'Check']]
bad = []
for i, k in enumerate(('A1B', 'A2B', 'A3B', 'A4B'), 1):
    d = ADJ_B[k]
    if d['slip']:
        nslip += 1; bad.append(i)
        s = d['written'].replace(d['slip'].split(' → ')[0], f"<font color='#C0281B'><b>{d['slip'].split(' → ')[0]}</b></font>", 1)
        chk = f"<b>{d['slip']}.</b> {d['note']}"
    else:
        s = d['written']; chk = d['note']
    rows.append([p(f'Aufg. {k[1]}', PS), p(s, PS), p(chk, PS)])
story.append(KeepTogether([p('<b>Eigene Sätze (Teil B)</b>', P), Spacer(1, 2), tbl(rows, [14*mm, 66*mm, 98*mm], bad_rows=bad)]))
story.append(p(f'Total deliberate slips on the Adjektiv sheet: <b>{nslip}</b> (13 single endings + 3 in Teil B).', SM))

# ---------------------------------------------------------------- section 2
story.append(CondPageBreak(60*mm))
story.append(p('2 · Indirekte Fragen', H2))
story.append(p('<b>All 30 practice answers are correct.</b> Your adjective work says nothing about how you handle subordinate clauses, so no mistakes were invented here. Use the notes below as a self-check list.', P))
for r in [
    '<b>Verb position:</b> the conjugated verb is last. With Perfekt/Passive/modals the auxiliary is last: <i>… gesehen <b>hat</b></i>, <i>… eröffnet <b>wird</b></i>, <i>… anmelden <b>muss</b></i>.',
    '<b>ob</b> for yes/no questions (Hat sie…? → ob sie … hat), <b>W-word</b> for open questions (Warum/Wann/Wer/Wem/Wofür/Mit welchem Zug …). The word order of the question word group stays together (mit welchem Zug, ab welchem Alter, wie viele Teilnehmer).',
    '<b>Separable verbs</b> are joined again in the subordinate clause: Fängt … an? → <i>ob … anfängt</i>; kommt … an → <i>wann … ankommst</i>.',
    '<b>Reflexive pronouns</b> come right after the conjunction/subject pronoun, and before a noun subject: <i>warum <b>sich</b> Lukas … verhalten hat</i>; <i>ob du <b>dich</b> … beworben hast</i>.',
    '<b>Punctuation follows the main clause:</b> main clause = statement/imperative → full stop; main clause = question (Kannst du…? Könnten Sie…? Weißt du…?) → question mark. A comma always precedes ob / the W-word.',
]: story.append(p('• ' + r, PS))
story.append(Spacer(1, 3))

focus = {
 1: ['Perfekt: <i>hat</i> last · statement → .', 'modal: <i>muss</i> last; reflexive + separable (sich anmelden) · main clause is a question → ?',
     'modal <i>dürfen</i> last · .', 'separable: <i>anfängt</i> (one word) · question → ?', 'Perfekt: <i>gesehen hat</i> · .',
     'ob … oder: two clauses, each verb last (kommst … fährst) · .', 'Perfekt: <i>abgeschlossen haben</i> (Haben wir…) · question → ?',
     'Passive: <i>eröffnet wird</i> · .', 'modal + separable: <i>umtauschen kann</i> · .', 'separable: <i>stattfindet</i> · .'],
 2: ['Perfekt + reflexive: <i>sich</i> before the noun Lukas · .', 'preposition phrase “mit welchem Zug”; separable <i>ankommst</i> · ?',
     '<i>wer</i> + reflexive: sich … um die Pflanzen kümmert · .', 'wie lange + modal <i>musst</i> last · ?', 'woher; “fragen … nach” is a separable verb in the main clause · .',
     'wofür + Perfekt: <i>ausgegeben hast</i> · .', 'Dativ question word <i>wem</i> (gehören + Dat.) · ?', 'welche Maßnahmen (Akk. Pl.) + <i>plant</i> last · .',
     'Passive + modal: <i>abgegeben werden muss</i> · .', 'in welcher Abteilung + modal <i>möchtest</i> last · imperative → .'],
 3: ['ob; separable <i>ausreicht</i> · .', 'warum; Passive past: <i>gestrichen wurde</i> · ?', '“lässt sich … beheben” → <i>ob sich der Fehler … beheben lässt</i> · .',
     'ab welchem Alter + modal <i>dürfen</i> · ?', 'wann; Passive: <i>fertiggestellt wird</i> · .', 'wie; separable <i>ausfüllt</i> · ?',
     'ob + reflexive Perfekt: <i>dich … beworben hast</i> · .', 'wie viele Teilnehmer; Perfekt reflexive <i>sich … angemeldet haben</i> · .',
     'ob + Konjunktiv II with modal: <i>hätte treffen sollen</i> (hätte stays in front of the two infinitives) · .',
     'ob … oder ob: repeat “ob” for the second clause · .'],
}
for a, name, lead in ((1, 'Aufgabe 1 · ob', True), (2, 'Aufgabe 2 · W-Fragewörter', True), (3, 'Aufgabe 3 · ob oder W-Fragewort (full sentences)', False)):
    rows = [['#', 'Written continuation' if lead else 'Written sentence', 'Focus · punctuation']]
    for i, t in enumerate(IND[a]):
        f = re.sub(r'([·→]) \.$', r'\1 full stop', focus[a][i])
        f = re.sub(r'([·→]) \?$', r'\1 question mark', f)
        rows.append([p(str(i + 1), PS), p(t, PS), p(f, PS)])
    story.append(KeepTogether([p(f'<b>{name}</b>', P), Spacer(1, 2), tbl(rows, [8*mm, 94*mm, 76*mm]), Spacer(1, 5)]))

doc = SimpleDocTemplate('/tmp/claude-0/s/078251412305/scratchpad/out/Correction_Key.pdf', pagesize=A4,
                        leftMargin=15*mm, rightMargin=15*mm, topMargin=13*mm, bottomMargin=13*mm,
                        title='Correction Key – Adjektivdeklination & Indirekte Fragen')
doc.build(story)
print('slips', nslip)
