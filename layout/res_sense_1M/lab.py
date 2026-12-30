import pya
l=pya.Layout(); l.read('res_crop.gds'); t=l.top_cell(); t.name='res_sense_1M'
d=l.dbu
# pin labels (label layer = drawing layer / 5) and pin purpose shapes (/16)
def lab(layer,x,y,txt):
    t.shapes(l.layer(layer,5)).insert(pya.Text(txt,pya.Trans(int(x/d),int(y/d))))
lab(69,20.7,31.89,'a'); lab(70,20.7,33.49,'b')
l.write('res_sense_1M.gds')
