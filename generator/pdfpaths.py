"""Extract filled vector paths (with Bezier segments) from a PDF page content stream."""
import pypdf, re
from pypdf.generic import ContentStream

def mat_mul(a,b):  # a then b  (row-vector convention [a b c d e f])
    return (a[0]*b[0]+a[1]*b[2], a[0]*b[1]+a[1]*b[3],
            a[2]*b[0]+a[3]*b[2], a[2]*b[1]+a[3]*b[3],
            a[4]*b[0]+a[5]*b[2]+b[4], a[4]*b[1]+a[5]*b[3]+b[5])
def apply(m,x,y): return (m[0]*x+m[2]*y+m[4], m[1]*x+m[3]*y+m[5])

def fill_paths(pdf_path, page_no):
    r = pypdf.PdfReader(pdf_path)
    page = r.pages[page_no]
    H = float(page.mediabox.height)
    cs = ContentStream(page.get_contents(), r)
    ctm=(1,0,0,1,0,0); stack=[]; color=(0,0,0)
    cur=[]; subs=[]; out=[]
    pt=None
    for operands, op in cs.operations:
        op=op.decode() if isinstance(op,bytes) else op
        if op=='q': stack.append((ctm,color))
        elif op=='Q': ctm,color = stack.pop()
        elif op=='cm': ctm = mat_mul(tuple(float(x) for x in operands), ctm)
        elif op=='rg': color=tuple(float(x) for x in operands)
        elif op=='m':
            if cur: subs.append(cur)
            x,y=apply(ctm,*map(float,operands)); cur=[('m',(x,H-y))]
        elif op=='l':
            x,y=apply(ctm,*map(float,operands)); cur.append(('l',(x,H-y)))
        elif op=='c':
            v=list(map(float,operands)); pts=[]
            for i in range(0,6,2):
                x,y=apply(ctm,v[i],v[i+1]); pts.append((x,H-y))
            cur.append(('c',pts))
        elif op=='h': cur.append(('h',None))
        elif op=='re':
            x,y,w,h=map(float,operands)
            p=[apply(ctm,x,y),apply(ctm,x+w,y),apply(ctm,x+w,y+h),apply(ctm,x,y+h)]
            p=[(a,H-b) for a,b in p]
            subs.append(cur) if cur else None
            cur=[('m',p[0]),('l',p[1]),('l',p[2]),('l',p[3]),('h',None)]
        elif op in ('f','F','f*','B','b','B*','b*'):
            if cur: subs.append(cur)
            out.append({'color':color,'subs':subs}); cur=[]; subs=[]
        elif op in ('S','s','n'):
            cur=[]; subs=[]
    return out, H
