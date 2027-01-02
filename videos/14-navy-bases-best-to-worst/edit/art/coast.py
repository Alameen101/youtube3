# land outlines of the North Pacific from Natural Earth (public domain), as lists of lon/lat points
import json, sys
t=json.load(open(sys.argv[1])); sc,tr=t['transform']['scale'],t['transform']['translate']; arcs=[]
for a in t['arcs']:
    x=y=0; o=[]
    for dx,dy in a: x+=dx; y+=dy; o.append((x*sc[0]+tr[0],y*sc[1]+tr[1]))
    arcs.append(o)
def ring(r):
    o=[]
    for i in r: a=arcs[i] if i>=0 else arcs[~i][::-1]; o+=a if not o else a[1:]
    return o
P=[]
for g in t['objects']['land']['geometries']:
    for p in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]): P.append(ring(p[0]))
out=[]
for p in P:
    q=[p[0]]                                              # no jump where the numbers go from 180 to -180
    for x,y in p[1:]: d=(x-q[-1][0]+180)%360-180; q.append((q[-1][0]+d,y))
    m=sum(x for x,_ in q)/len(q); k=-360*(m//360); q=[(x+k,y) for x,y in q]
    if any(100<x<260 and -8<y<72 for x,y in q): out.append([(round(x,2),round(y,2)) for x,y in q])
json.dump(out,open(sys.argv[2],'w')); print(len(out),'pieces',sum(map(len,out)),'points')
