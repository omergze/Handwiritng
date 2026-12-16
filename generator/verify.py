import sys, numpy as np, pypdfium2 as pdfium, pdfplumber
from pypdf import PdfReader
U="/root/.claude/uploads/be535223-a60a-5e69-b19f-5d29acf450b7/"
O="/tmp/claude-0/s/078251412305/scratchpad/out/"
pairs=[(U+"9d5cdf18-Arbeitsblatt_Adjektivdeklination.pdf",O+"Adjektivdeklination_Practice.pdf"),
       (U+"8dacf990-Arbeitsblatt_Indirekte_Fragen.pdf",O+"Indirekte_Fragen_Practice.pdf")]
S=2
for a,b in pairs:
    ra,rb=PdfReader(a),PdfReader(b)
    assert len(ra.pages)==len(rb.pages)
    da,db=pdfium.PdfDocument(a),pdfium.PdfDocument(b)
    pa,pb=pdfplumber.open(a),pdfplumber.open(b)
    for i in range(len(ra.pages)):
        assert ra.pages[i].mediabox==rb.pages[i].mediabox, "page size changed"
        A=np.array(da[i].render(scale=S).to_pil().convert('RGB')).astype(int)
        B=np.array(db[i].render(scale=S).to_pil().convert('RGB')).astype(int)
        diff=(np.abs(A-B).sum(axis=2)>30)
        ys,xs=np.where(diff)
        # every printed character of the original must still exist at same place
        ca=[(c['text'],round(c['x0'],1),round(c['top'],1)) for c in pa.pages[i].chars if c['text']!='_']
        cb=set((c['text'],round(c['x0'],1),round(c['top'],1)) for c in pb.pages[i].chars)
        missing=[c for c in ca if c not in cb]
        print(b.split('/')[-1],'page',i+1,'changed px:',diff.sum(),
              'bbox(pt): y %.0f-%.0f' % (ys.min()/S,ys.max()/S) if len(ys) else '', 'printed chars missing:',len(missing))
        if i==0 and 'Adjektiv' in a:
            # region of Aufgabe 1 Teil A (existing work): 325..475pt must be pixel-identical
            reg=diff[int(325*S):int(475*S),:]
            print('   Aufgabe 1 Teil A region changed px:',reg.sum())
            # also: every changed pixel is red-ish (new ink) rather than altering printed black
            cha=A[diff]; chb=B[diff]
            print('   changed px that were non-white in original:',int(((cha.sum(axis=1))<720).sum()),'(underline overlap expected)')
