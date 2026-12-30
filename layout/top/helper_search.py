import klayout.db as db, sys, itertools
def load(p):
    l=db.Layout(); l.read(p); t=l.top_cell(); bb=t.bbox()
    R={n:db.Region(t.begin_shapes_rec(l.layer(*k))).merged() for n,k in (('met1',(68,20)),('met2',(69,20)),('met3',(70,20)),('via1',(68,44)),('li1',(67,20)))}
    return R,bb
def search(p, pin_rel, maxd=4000, pad=800, neck=290):
    R,bb=load(p); ox,oy=bb.left,bb.bottom
    pr=db.Region(db.Box(pin_rel[0]+ox,pin_rel[1]+oy,pin_rel[2]+ox,pin_rel[3]+oy))
    pin=R['met1'].interacting(pr)          # whole merged pin polygon
    others1=R['met1']-pin
    print(p,'pin polygon bbox rel',[(q.bbox().left-ox,q.bbox().bottom-oy,q.bbox().right-ox,q.bbox().top-oy) for q in pin.each()])
    best=[]
    pb=pin.bbox()
    for dx in range(-maxd,maxd+1,100):
        for dy in range(-maxd,maxd+1,100):
            cx=(pb.left+pb.right)//2+dx; cy=(pb.bottom+pb.top)//2+dy
            padr=db.Box(cx-pad//2,cy-pad//2,cx+pad//2,cy+pad//2)
            # neck: straight from pad to the pin polygon (shortest L): use box spanning pad to nearest pin point
            near=pb
            nx=min(max(cx,near.left),near.right); ny=min(max(cy,near.bottom),near.top)
            hx0,hx1=sorted((cx,nx)); hy0,hy1=sorted((cy,ny))
            neckr=[db.Box(hx0-neck//2 if hx1-hx0>0 else cx-neck//2, cy-neck//2, hx1+neck//2, cy+neck//2), db.Box(nx-neck//2,hy0,nx+neck//2,hy1)]
            h=db.Region(padr)+db.Region(neckr[0])+db.Region(neckr[1])
            if not (h&pin).is_empty() is False: pass
            new=(h-pin)
            if new.is_empty(): continue
            # connected to pin?
            if (h.sized(10)&pin).is_empty(): continue
            # clearance to foreign met1 (>=0.2) , also the neck must not touch foreign met1
            if not (new.sized(200)&others1).is_empty(): continue
            # met2 pad (0.5 square at pad centre) must be clear of block met2 by >=0.25 and met3 of block (0.5)
            m2=db.Region(db.Box(cx-250,cy-250,cx+250,cy+250))
            if not (m2.sized(250)&R['met2']).is_empty(): continue
            if not (m2.sized(300)&R['met3']).is_empty(): continue
            best.append((abs(dx)+abs(dy),cx-ox,cy-oy))
    best.sort(); print('  candidates',len(best),best[:6]); return best
if __name__=='__main__':
    search('blocks/cmfb_inv.gds',(8625,605,10205,835))
    search('blocks/cmfb_inv.gds',(6835,14755,11995,20535))
    search('blocks/ota_core.gds',(15575,6155,18735,6385))
