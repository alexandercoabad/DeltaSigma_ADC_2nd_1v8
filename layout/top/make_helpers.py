import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import klayout.db as db
import helper_search as hs
def helper(p, pin_rel, pick=0, **kw):
    R,bb=hs.load(p); ox,oy=bb.left,bb.bottom
    best=hs.search(p,pin_rel,**kw)
    d,cx,cy=best[pick]
    pad=800; neck=290
    pr=db.Region(db.Box(pin_rel[0]+ox,pin_rel[1]+oy,pin_rel[2]+ox,pin_rel[3]+oy)); pin=R['met1'].interacting(pr); b=pin.bbox()
    CX,CY=cx+ox,cy+oy
    nx=min(max(CX,b.left),b.right); ny=min(max(CY,b.bottom),b.top)
    hx0,hx1=sorted((CX,nx)); hy0,hy1=sorted((CY,ny))
    boxes=[(CX-pad//2,CY-pad//2,CX+pad//2,CY+pad//2),
           ((hx0-neck//2) if hx1-hx0>0 else CX-neck//2, CY-neck//2, hx1+neck//2, CY+neck//2),
           (nx-neck//2,hy0,nx+neck//2,hy1)]
    return [(a-ox,b_-oy,c-ox,d_-oy) for a,b_,c,d_ in boxes]
H={'cmfb':{'en':helper('blocks/cmfb_inv.gds',(8625,3655,10205,3885)),'g':helper('blocks/cmfb_inv.gds',(6835,14755,11995,20535),pick=0)},
   'ota':{'en':helper('blocks/ota_core.gds',(15575,6155,18735,6385))}}
json.dump(H,open('helpers.json','w'),indent=1); print(json.dumps(H))
