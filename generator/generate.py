# -*- coding: utf-8 -*-
import sys, io, zlib
sys.path.insert(0, '/tmp/claude-0/s/078251412305/scratchpad/src')
import numpy as np, pdfplumber, pypdfium2 as pdfium
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from handfont import Pen
from content import ADJ_A, ADJ_B, IND

U = "/root/.claude/uploads/be535223-a60a-5e69-b19f-5d29acf450b7/"
SRC_ADJ = U + "9d5cdf18-Arbeitsblatt_Adjektivdeklination.pdf"
SRC_IND = U + "8dacf990-Arbeitsblatt_Indirekte_Fragen.pdf"
OUT = "/tmp/claude-0/s/078251412305/scratchpad/out/"
RED = (0.929, 0.212, 0.141)      # exact fill colour of the user's existing red pen strokes
SC = 4                            # raster scale for underline detection


def seed_of(*parts):
    return zlib.crc32("|".join(map(str, parts)).encode()) & 0x7fffffff


def underscore_runs(plumb_page):
    """Group '_' characters into runs: dict(x0,x1,top,bottom,n)."""
    chars = [c for c in plumb_page.chars if c['text'] == '_']
    chars.sort(key=lambda c: (round(c['top'], 0), c['x0']))
    runs = []
    for c in chars:
        if runs and abs(runs[-1]['top'] - c['top']) < 1.0 and c['x0'] - runs[-1]['x1'] < 1.5:
            r = runs[-1]; r['x1'] = c['x1']; r['n'] += 1
        else:
            runs.append(dict(x0=c['x0'], x1=c['x1'], top=c['top'], bottom=c['bottom'], n=1))
    return runs


def underline_y(raster, run):
    """Detect the visible underline row (in pt from page top) for an underscore run."""
    x0 = int((run['x0'] + 1) * SC); x1 = int((run['x1'] - 1) * SC)
    y0 = int((run['bottom'] - 7) * SC); y1 = int((run['bottom'] + 2) * SC)
    sub = raster[y0:y1, x0:x1] < 140
    cov = sub.mean(axis=1)
    rows = np.where(cov > 0.8)[0]
    if len(rows) == 0:
        return run['bottom'] - 1.6
    return (y0 + rows.mean()) / SC


def raster_gray(pdf_path, i):
    pdf = pdfium.PdfDocument(pdf_path)
    img = pdf[i].render(scale=SC, grayscale=True).to_numpy()
    return img


def wrap(pen, text, X, widths):
    """Greedy word wrap into lines whose measured widths fit widths[i]."""
    words, lines, cur = text.split(' '), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        i = min(len(lines), len(widths) - 1)
        if pen.measure(t, X) <= widths[i] or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines


def merge(src, overlay_bytes_per_page, dst):
    r = PdfReader(src); w = PdfWriter()
    for i, p in enumerate(r.pages):
        ov = overlay_bytes_per_page.get(i)
        if ov is not None:
            p.merge_page(PdfReader(io.BytesIO(ov)).pages[0])
        wp = w.add_page(p)
        if ov is not None:
            wp.compress_content_streams()
    w.add_metadata({'/Title': dst.split('/')[-1].replace('.pdf', '').replace('_', ' ')})
    with open(dst, 'wb') as f:
        w.write(f)


# =============================================================== ADJEKTIVDEKLINATION
def build_adj():
    plumb = pdfplumber.open(SRC_ADJ)
    reader = PdfReader(SRC_ADJ)
    overlays, report = {}, []
    # collect lines with underscore runs
    pages = []
    for i, pg in enumerate(plumb.pages):
        runs = underscore_runs(pg)
        ras = raster_gray(SRC_ADJ, i)
        for r in runs:
            r['uy'] = underline_y(ras, r)
        pages.append(runs)

    def lines_of(runs, min_top=0, max_top=1e9):
        d = {}
        for r in runs:
            if min_top <= r['top'] <= max_top:
                d.setdefault(round(r['top'], 0), []).append(r)
        return [sorted(v, key=lambda r: r['x0']) for _, v in sorted(d.items())]

    # page 0: Aufgabe-1 (Teil A: existing work, untouched) | Teil B lines | Aufgabe 2 A items
    p0 = lines_of(pages[0], min_top=500)
    p0_B1 = [l[0] for l in p0 if l[0]['n'] > 40 and l[0]['top'] < 560]
    p0_A2 = [l for l in p0 if all(r['n'] <= 8 for r in l) and l[0]['top'] > 640]
    p1 = lines_of(pages[1])
    p1_long = [l[0] for l in p1 if l[0]['n'] > 40]
    p1_items = [l for l in p1 if all(r['n'] <= 8 for r in l)]
    assert len(p0_B1) == 2 and len(p0_A2) == 8, (len(p0_B1), len(p0_A2))
    assert len(p1_long) == 6 and len(p1_items) == 16, (len(p1_long), len(p1_items))

    items = {0: [], 1: []}
    for k, l in enumerate(p0_A2): items[0].append((("A2", k + 1), l))
    for k, l in enumerate(p1_items[:8]): items[1].append((("A3", k + 1), l))
    for k, l in enumerate(p1_items[8:]): items[1].append((("A4", k + 1), l))
    teilB = {0: [("A1B", p0_B1)], 1: [("A2B", p1_long[0:2]), ("A3B", p1_long[2:4]), ("A4B", p1_long[4:6])]}

    for pi, pg in enumerate(plumb.pages):
        H = float(reader.pages[pi].mediabox.height); W = float(reader.pages[pi].mediabox.width)
        buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(W, H), pageCompression=1)
        for key, line in items[pi]:
            d = ADJ_A[key]
            assert len(line) == len(d['written']), (key, len(line), d['written'])
            for bi, (run, end) in enumerate(zip(line, d['written'])):
                X = 7.2
                pen = Pen(color=RED, width=0.78, seed=seed_of(key, bi))
                x = run['x0'] + 1.2 + pen.rng.uniform(-.3, 1.2)
                base = H - run['uy'] + 0.9 + pen.rng.uniform(-.2, .5)
                xe = pen.write(c, end, x, base, X)
                assert xe < run['x1'] + 3, (key, bi, xe, run['x1'])
                report.append((key, bi, round(x, 1), round(base, 1), round(xe, 1), round(run['x1'], 1)))
        for key, lines in teilB[pi]:
            text = ADJ_B[key]['written']
            X = 6.2
            pen = Pen(color=RED, width=0.72, seed=seed_of(key))
            x0 = lines[0]['x0'] + 5.0
            avail = [lines[0]['x1'] - x0 - 8, lines[1]['x1'] - x0 - 8]
            while True:
                ls = wrap(pen, text, X, avail)
                if len(ls) <= 2: break
                X -= 0.2
            assert X >= 5.4, (key, X)
            for ln, run in zip(ls, lines):
                xs = x0 + pen.rng.uniform(-.5, 1.5)
                base = H - run['uy'] + 1.4 + pen.rng.uniform(-.2, .4)
                xe = pen.write(c, ln, xs, base, X)
                report.append((key, ln, round(xe, 1), round(X, 2)))
        c.save(); overlays[pi] = buf.getvalue()
    merge(SRC_ADJ, overlays, OUT + "Adjektivdeklination_Practice.pdf")
    return report


# =============================================================== INDIREKTE FRAGEN
def build_ind():
    plumb = pdfplumber.open(SRC_IND)
    reader = PdfReader(SRC_IND)
    overlays, report = {}, []
    # task layout: page0 -> A1 (10), page1 -> A2 (10) + A3 #1, page2 -> A3 #2..10
    for pi, pg in enumerate(plumb.pages):
        runs = underscore_runs(pg)
        ras = raster_gray(SRC_IND, pi)
        for r in runs:
            r['uy'] = underline_y(ras, r)
        runs = [r for r in runs if r['n'] >= 8 and r['x0'] > 60]
        runs.sort(key=lambda r: r['top'])
        # ignore the horizontal separator drawn as a graphic line (not underscores)
        if pi == 0: plan = [(1, k) for k in range(10)]
        elif pi == 1: plan = [(2, k) for k in range(10)] + [(3, 0)]
        else: plan = [(3, k) for k in range(1, 10)]
        assert len(runs) == len(plan), (pi, len(runs), len(plan))
        H = float(reader.pages[pi].mediabox.height); W = float(reader.pages[pi].mediabox.width)
        buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(W, H), pageCompression=1)
        for run, (aufg, k) in zip(runs, plan):
            text = IND[aufg][k]
            xmax = 534.0
            fit = None
            for wg, sp in ((0.95, 0.20), (0.80, 0.18), (0.66, 0.16)):      # squeeze spacing before shrinking letters
                pen = Pen(color=RED, width=0.70, seed=seed_of('ind', aufg, k), word_gap=wg, spacing=sp)
                x = run['x0'] + 2.0 + pen.rng.uniform(0, 1.0)
                X = 6.0
                while pen.measure(text, X) > xmax - x and X > 5.5: X -= 0.1
                if pen.measure(text, X) <= xmax - x:
                    fit = (pen, x, X); break
            if fit is None:
                while pen.measure(text, X) > xmax - x and X > 4.9: X -= 0.1
                fit = (pen, x, X)
            pen, x, X = fit
            assert pen.measure(text, X) <= xmax - x + 2, (aufg, k, pen.measure(text, X), xmax - x)
            base = H - run['uy'] + 1.3 + pen.rng.uniform(-.2, .5)
            xe = pen.write(c, text, x, base, X)
            report.append((aufg, k + 1, round(x, 1), round(xe, 1), round(X, 2), round(run['x1'], 1)))
        c.save(); overlays[pi] = buf.getvalue()
    merge(SRC_IND, overlays, OUT + "Indirekte_Fragen_Practice.pdf")
    return report


if __name__ == '__main__':
    for r in build_adj(): print(r)
    print('----')
    for r in build_ind(): print(r)
