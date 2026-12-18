from setup_p2 import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
import math
import os
for face,name,key in [('A','arial','PAPER2_FONT'),('B','arialbd','PAPER2_FONT_BOLD')]:
    path = os.environ.get(key,'C:/Windows/Fonts/'+name+'.ttf')
    if not Path(path).is_file():
        raise SystemExit('Specify a readable TTF file in '+key+' (see README).')
    fm.registerFont(TTFont(face,path))
ink='#132e44';teal='#00695f';grid='#d3dee5';orange='#92410a'
W=520
def start(n,h):
 global H,c,num
 H=h;num=n
 c=Canvas(str(fid/f'Figure_{n}.pdf'),pagesize=(W,H),invariant=1,initialFontName='A',initialFontSize=10,initialLeading=12)
 c.setTitle(['','Sizing and evaluation protocol','Search progression and paired effects','Final cost and autonomy trade-offs'][n])
def done():
 c.save()
 with pm.open(fid/f'Figure_{num}.pdf')as f:
  q=f[0];assert not q.get_image_info()
  im=q.get_pixmap(matrix=pm.Matrix(10,10),alpha=False)
  im.set_dpi(720,720);im.save(str(fid/f'Figure_{num}.png'))
  q.get_pixmap(matrix=pm.Matrix(1.67,1.67)).save(str(work/f'preview{num}.png'))
  print(num,im.width,im.height,flush=True)
def label(x,y,txt,size=9,face='A',col=ink,al='c',rot=0):
 txt=str(txt);assert all(ord(ch)in fm.getFont(face).face.charWidths for ch in txt)
 c.saveState();c.translate(x,H-y);c.rotate(rot);c.setFont(face,size);c.setFillColor(HexColor(col))
 [c.drawCentredString,c.drawString,c.drawRightString][['c','l','r'].index(al)](0,-.32*size,txt);c.restoreState()
def box(x,y,w,h,fill,edge=None,rd=0):
 c.setFillColor(HexColor(fill));c.setLineWidth(.65)
 if edge:c.setStrokeColor(HexColor(edge))
 c.roundRect(x,H-y-h,w,h,rd,fill=1,stroke=bool(edge))
def path(pts,col=ink,wt=.65,dash=()):
 c.setLineWidth(wt);c.setStrokeColor(HexColor(col));c.setLineJoin(1);c.setDash(list(dash))
 p=c.beginPath();p.moveTo(pts[0][0],H-pts[0][1])
 for x,y in pts[1:]:p.lineTo(x,H-y)
 c.drawPath(p,stroke=1,fill=0);c.setDash([])
def arrow(pts,col=ink):
 path(pts,col,1)
 x,y=pts[-1];dx=x-pts[-2][0];dy=y-pts[-2][1];norm=math.hypot(dx,dy);dx/=norm;dy/=norm
 a=c.beginPath();a.moveTo(x,H-y)
 for q in [1,-1]:a.lineTo(x-dx*5+dy*q*2.5,H-y+dy*5+dx*q*2.5)
 a.close();c.setFillColor(HexColor(col));c.drawPath(a,fill=1,stroke=0)
def mark(x,y,i,r=2,solid=False):
 col=shades[i];c.setLineWidth(.92);c.setFillColor(HexColor(col if solid else '#ffffff'));c.setStrokeColor(HexColor('#ffffff' if solid and r>3 else col));y=H-y
 if i==0:c.circle(x,y,r,stroke=1,fill=1)
 elif i==1:c.rect(x-r,y-r,2*r,2*r,stroke=1,fill=1)
 else:
  N=[0,0,3,3,4,10][i];poly=c.beginPath()
  for j in range(N):
   a=j*2*math.pi/N+math.pi/2+math.pi*(i==3);R=r*(.53 if i==5 and j%2 else 1.23)
   (poly.moveTo if j==0 else poly.lineTo)(x+R*math.cos(a),y+R*math.sin(a))
  poly.close();c.drawPath(poly,fill=1,stroke=1)
start(1,282)
def node(x,y,w,h,head,lines,emph=False):
 box(x,y,w,h,'#e7f4f1'if emph else '#f2f6f9','#68949b' if emph else '#93a9bb',4)
 label(x+w/2,y+12,head,10.2,'B',teal if emph else ink)
 for j,t in enumerate(lines):
  assert fm.stringWidth(t,'A',9.2)<w-5,t
  label(x+w/2,y+26+11*j,t,9.2)
node(5,3,510,36,'Common planning inputs',['One annual load and PV profile   /   One settlement regime per run   /   Ten operating years'])
node(5,55,150,73,'MiSPEA2 initialisation',['12 source-based designs','12 uniform draws','24 evaluations'],True)
node(185,55,149,73,'Repair and evaluate',['PV, inverter and battery','energy and power limits','One evaluation per proposal'])
node(364,55,151,73,'Hourly operation',['PV serves demand first','Storage before export','Shared AC output limit'])
node(364,148,151,73,'Annual accounting',['Ageing and replacement','Monthly bill settlement','Discounted cash flows'])
node(185,148,149,73,'Two objectives',['Minimise adjusted NPC','Maximise ten-year SSR','Check feasibility'])
node(5,148,150,73,'SPEA2 selection',['Keep 24 designs','After each update, select','from parents and offspring'],True)
for pts in [[(80,39),(80,55)],[(155,91),(185,91)],[(334,91),(364,91)],[(439,128),(439,148)],[(364,184),(334,184)],[(185,184),(155,184)],[(80,221),(80,240)]]:arrow(pts)
arrow([(155,158),(170,158),(170,118),(185,118)],teal)
label(293,138,'Seven updates with genetic, DE and local proposals',9.1,'B',teal)
node(5,240,510,37,'Compare the retained fronts at 192 evaluations',['Five principal methods and one seeded control   /   Three regimes   /   30 paired seeds   /   540 runs'])
done()
start(2,299)
dash=[(),(4,2),(2,1.6),(1.6,2.4),(5,1.65,1.2,1.65),()]
for i,x in enumerate([8,88,164,241,321,435]):
 path([(x,11),(x+17,11)],shades[i],1.3,dash[i]);mark(x+8,11,i,2.35,i==5);label(x+21,11,names[i],9,'B'if i==5 else 'A',al='l')
label(8,98,'Median HV',9.6,'B',rot=90)
for j,sc in enumerate(scens):
 x=44+168*j;w=134;top=43;ht=103
 label(x+w/2,30,'('+chr(97+j)+')  '+full[j],10.2,'B')
 lo,hi=[(.47,.53),(.57,.62),(.49,.55)][j]
 def X(v):return x+w*(v-24)/168
 def Y(v):return top+ht*(hi-v)/(hi-lo)
 for v in range(round(100*lo),round(100*hi)+1):
  y=Y(v/100);path([(x,y),(x+w,y)],grid,.44);label(x-4,y,'%0.2f'%(v/100),8,'A',al='r')
 path([(x,top),(x,top+ht),(x+w,top+ht)])
 for k in range(24,193,24):
  path([(X(k),top+ht),(X(k),top+ht+2)]);label(X(k),top+ht+9,k,8)
 for i,name in enumerate(alg):
  pp=sorted((X(int(q['FunctionEvaluations'])),Y(float(q['MedianNormalizedHV'])))for q in curves if q['AlgorithmID']==name and q['ScenarioID'].startswith(sc))
  assert len(pp)==8
  path(pp,shades[i],1.45 if i==5 else .92,dash[i])
  for xx,yy in pp:mark(xx,yy,i,2.45 if i==5 else 1.85,i==5)
label(270,170,'Function evaluations',9.5,'B')
path([(4,181),(516,181)],'#87a6b4')
label(6,193,'(d)  Paired rank-biserial effects at 192 evaluations',10,'B',al='l')
label(515,193,'Positive values favour MiSPEA2',9,'A',teal,'r')
hits=0
for j,sc in enumerate(scens):
 x0=105+j*137
 label(x0+67,209,full[j],9.4,'B')
 for k,metric in enumerate(['NormalizedHV','LOO_IGDPlus']):
  label(x0+k*67+33,222,['HV','IGD+'][k],8.6)
  for i,name in enumerate(alg[:4]):
   q,=[z for z in direct if z['ScenarioID'].startswith(sc)and z['Metric']==metric and z['ComparatorID']==name]
   e=float(q['MiSPEA2DirectionalRankBiserial']);sig=int(q['HolmSignificant']);hits+=sig
   old=x0+k*67;yt=229+16.7*i
   if k==j==0:label(7,yt+7.8,names[i],9.0,'B',al='l')
   box(old,yt,66,15.6,'#cfe9e3'if sig else '#f0f3f6')
   label(old+33,yt+7.8,f'{e:+.3f}'+('*'if sig else ''),9.2,'B'if sig else'A',teal if sig else ink)
assert hits==19
done()
start(3,187)
label(8,81,'Ten-year SSR (%)',9.4,'B',rot=90)
for j,sc in enumerate(scens):
 x=35+166*j;y=21;w=141;ht=104
 label(x+w/2,9,'('+chr(97+j)+')  '+full[j],10.15,'B')
 X=lambda val:x+w*val/80000
 Y=lambda v:y+ht*(1-v/.9)
 for v in range(0,81,20):
  path([(X(v*1000),y),(X(v*1000),y+ht)],grid,.47);label(X(v*1000),y+ht+9,v,8.2)
  path([(x,Y(v/100)),(x+w,Y(v/100))],grid,.47);label(x-4,Y(v/100),v,8.2,al='r')
 path([(x,y),(x,y+ht),(x+w,y+ht)])
 c.setLineCap(1);c.setLineWidth(1.06);c.setStrokeColor(HexColor('#758898'))
 for q in final:
  if q['ScenarioID'].startswith(sc):
   xx=X(float(q['NPC_adjusted_RM'])); yy=Y(float(q['SSR']))
   assert x<=xx<=x+w and y<=yy<=y+ht
   c.line(xx,H-yy,xx+.0001,H-yy)
 c.setLineCap(0)
 for q in selections:
  if q['Tariff'].startswith(sc):
   mark(X(float(q['Adjusted_NPC_RM'])),Y(float(q['SSR_fraction'])),{'MinimumNPC':0,'MaximumSSR':5,'NormalisedCompromise':4}[q['Preference']],4.3,True)
label(268,150,'Adjusted ten-year NPC (RM thousand)',9.7,'B')
for x,n,i in [(27,'Retained observations',-1),(163,'Minimum NPC',0),(268,'Ideal-distance choice',4),(406,'Maximum SSR',5)]:
 if i<0:
  c.setFillColor(HexColor('#758898'));c.circle(x,H-172,2.25,fill=1,stroke=0)
 else:mark(x,172,i,4,True)
 label(x+9,172,n,9.3,al='l')
done()
