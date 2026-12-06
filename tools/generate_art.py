"""Original deterministic pixel art for INKBREAK; Python + Pillow only for regenerating assets."""
from PIL import Image, ImageDraw
from pathlib import Path
import random, math
OUT=Path(__file__).resolve().parents[1]/'assets'; OUT.mkdir(exist_ok=True)
INK='#17182d'; PAPER='#f3e8d0'; RED='#c74742'; JADE='#78c6b1'; GOLD='#e8b85b'
def save(im,name): im.save(OUT/name,optimize=True)
def canvas(w,h): return Image.new('RGBA',(w,h),(0,0,0,0))
def rgb(s): return tuple(int(s[i:i+2],16) for i in (1,3,5))
def blend(a,b,t): return tuple(round(x+(y-x)*t) for x,y in zip(rgb(a),rgb(b)))
# Character cells: 56 x 44, fixed feet baseline 40, facing right. 16 frames.
# Idle 0-2, run 3-6, jump 7, fall 8, land 9, hit 10-11, death 12-13, victory 14-15.
def capy(frame):
 im=canvas(56,44); d=ImageDraw.Draw(im)
 run=3<=frame<=6; air=frame in (7,8); squat=frame==9; hit=frame in (10,11); dead=frame in (12,13); win=frame>=14
 off= -1 if frame in (1,4,6,14) else 0; off+=2 if squat else 0
 # draw scarf tail, back limbs, and silhouette with hand-edited pixel polygons
 def poly(p,c): d.polygon([(x,y+off) for x,y in p],fill=c)
 def rect(p,c): d.rectangle((p[0],p[1]+off,p[2],p[3]+off),fill=c)
 def ell(p,c): d.ellipse((p[0],p[1]+off,p[2],p[3]+off),fill=c)
 outline='#332339'; deep='#734735'; shade='#a26340'; fur='#c88a52'; light='#e1ab70'; cream='#edc38d'
 tail=[(27,18),(20,16),(15,17),(8,13 if run else 21),(3,14 if run else 24),(9,22 if run else 30),(17,25),(28,24)]
 poly(tail,outline);poly(tail[1:-1]+[(27,22)],RED);poly([(8,17 if run else 24),(15,21),(23,20),(19,23),(13,25)],'#e26b55')
 # legs and body
 stride=[0,3,0,-3][frame-3] if run else 0
 if air: stride=2 if frame==7 else -1
 for x,dx,y in [(17,-stride,31),(34,stride,31)]:
  poly([(x-4,y-2),(x+3,y-2),(x+dx+3,38-(2 if air else 0)),(x+dx-4,39-(2 if air else 0))],outline)
  poly([(x-3,y),(x+2,y),(x+dx+2,36-(2 if air else 0)),(x+dx-3,37-(2 if air else 0))],deep)
 ell((9,18,43,36),outline);ell((11,19,41,34),shade);ell((12,19,39,30),fur);poly([(13,23),(18,20),(30,20),(34,23),(25,25),(16,26)],light)
 # rectangular-ish capybara muzzle, upright head, blunt broad nose
 poly([(28,13),(33,9),(43,9),(47,12),(48,17),(52,19),(53,23),(52,28),(48,31),(37,31),(31,28),(28,23)],outline)
 poly([(30,14),(34,11),(42,11),(45,13),(46,18),(50,20),(51,23),(50,27),(47,29),(37,29),(32,26),(30,22)],fur)
 poly([(34,12),(42,12),(45,15),(45,19),(40,21),(33,20),(31,17)],light)
 poly([(43,20),(49,20),(51,23),(50,27),(46,29),(41,27),(40,24)],'#b8774e')
 rect((49,21,51,24),outline);rect((48,21,49,22),'#785047');rect((45,27,49,27),deep);rect((44,24,44,24),deep)
 # rounded ears
 ell((30,6,36,14),outline);ell((32,7,35,12),shade);rect((33,8,34,10),'#e7a16d')
 ell((41,7,46,13),outline);ell((42,8,45,11),shade)
 # eyes and expressive blinking / injury
 if frame in (2,11): rect((39,17,42,17),outline)
 elif hit: poly([(39,16),(42,18),(39,20),(40,18)],outline)
 else: rect((39,15,42,19),outline);rect((40,15,40,16),PAPER);rect((39,20,42,20),'#d8986c')
 if win: rect((42,25,46,25),outline);rect((43,26,45,26),outline)
 # scarf wrapping neck
 poly([(28,22),(32,23),(35,27),(41,29),(39,32),(32,31),(27,28)],outline)
 poly([(29,23),(32,24),(35,28),(39,29),(38,31),(32,30),(28,27)],RED)
 rect((30,25,32,26),'#f07861');rect((34,29,37,29),'#ed8065')
 poly([(35,31),(38,31),(39,34),(37,36),(35,34)],outline);rect((36,32,37,34),GOLD);rect((37,33,37,33),JADE)
 for x,dx in [(13,stride),(29,-stride)]:
  poly([(x-2,30),(x+5,31),(x+dx+5,38-(3 if air else 0)),(x+dx-3,40-(3 if air else 0))],outline)
  poly([(x,31),(x+4,32),(x+dx+4,36-(3 if air else 0)),(x+dx-2,38-(3 if air else 0))],fur);rect((x+dx-1,37-(3 if air else 0),x+dx+3,37-(3 if air else 0)),deep)
 if dead:
  im=im.rotate(-18 if frame==12 else -75,resample=Image.Resampling.NEAREST,center=(28,28));
 if hit: d=ImageDraw.Draw(im); d.line((8,5,13,10),fill=GOLD,width=2); d.line((13,3,15,8),fill=PAPER,width=2)
 return im
sheet=canvas(56*16,44)
for i in range(16): sheet.alpha_composite(capy(i),(i*56,0))
save(sheet,'sumi.png')
# Separate expressive large pixel portrait. Deliberate bold silhouette, warm fur, scarf, charm.
im=canvas(252,244); d=ImageDraw.Draw(im)
def p(points,c): d.polygon(points,fill=c)
def e(box,c): d.ellipse(box,fill=c)
def r(box,c): d.rectangle(box,fill=c)
# windswept scarf behind body, ink edged
p([(101,133),(69,117),(41,119),(6,94),(16,124),(5,143),(46,146),(66,166),(111,167)],INK)
p([(98,137),(69,124),(40,127),(14,107),(26,128),(15,137),(48,138),(71,158),(102,158)],RED)
p([(24,128),(48,130),(74,143),(92,146),(82,151),(69,146),(42,135)],'#ed8269')
# body, hindquarters and feet
e((39,117,190,228),INK);e((45,122,184,220),'#965a40');e((48,123,179,210),'#bf7d4b');e((54,128,153,187),'#d89b61')
p([(47,172),(62,190),(78,201),(114,203),(128,212),(162,201),(179,188),(176,211),(155,225),(85,227),(58,217)],'#8b533b')
for x in (61,119,160):
 p([(x,193),(x+30,193),(x+30,227),(x+25,234),(x-3,234),(x-8,229)],INK);p([(x+2,197),(x+25,196),(x+25,226),(x+20,228),(x-2,228),(x-3,221)],'#c88a55');r((x+3,224,x+7,228),'#86523c');r((x+14,224,x+18,228),'#86523c')
# head and blunt snout
p([(93,67),(111,44),(143,35),(175,38),(197,53),(205,80),(224,94),(234,115),(234,139),(218,159),(180,170),(136,164),(108,150),(94,126),(88,97)],INK)
p([(99,69),(115,49),(143,41),(174,44),(191,58),(199,84),(219,99),(228,117),(228,136),(215,153),(179,164),(138,158),(112,145),(100,124),(94,97)],'#be8150')
p([(106,72),(119,54),(145,47),(170,48),(187,63),(191,83),(179,98),(155,107),(117,100),(101,90)],'#e0a66a')
p([(101,108),(112,126),(136,138),(151,152),(179,157),(179,164),(138,158),(112,145),(100,124)],'#9d603e')
p([(184,94),(215,99),(228,117),(228,135),(214,151),(184,156),(170,140),(170,117)],'#ae7048')
p([(189,101),(212,103),(220,112),(219,122),(202,126),(182,119)],'#ca8b58')
# ears with rim
for box in [(103,24,135,62),(164,27,192,58)]:
 e(box,INK);a,b,c,f=box;e((a+5,b+5,c-4,f-4),'#ba7a4e');e((a+9,b+9,c-9,f-9),'#805041');r((a+10,b+10,a+15,b+15),'#e6a36b')
# expressive eyes, nose, muzzle
e((147,79,169,103),INK);r((151,81,157,88),PAPER);r((162,94,165,97),'#b98c71');r((150,105,168,108),'#d79368')
p([(209,109),(226,110),(231,117),(226,125),(211,124),(205,119)],INK);r((211,111,219,114),'#9a6c5b')
p([(198,137),(208,141),(222,137),(222,141),(207,145),(198,141)],'#583846')
for x,y in [(192,124),(198,127),(190,131),(219,131)]:r((x,y,x+2,y+2),'#87533d')
# scarf neck, fold shading and jade talisman
p([(95,126),(110,135),(134,143),(164,153),(187,158),(181,179),(145,181),(116,168),(91,148)],INK)
p([(100,133),(113,141),(136,149),(163,159),(181,163),(176,174),(146,175),(119,163),(97,146)],RED)
p([(104,138),(123,148),(145,159),(166,165),(173,165),(170,170),(143,166),(117,155)],'#ee7964')
p([(155,173),(171,173),(175,191),(165,204),(154,192)],INK);p([(159,177),(168,177),(171,190),(165,198),(158,190)],GOLD);r((161,182,167,190),JADE);r((162,183,164,185),PAPER)
# tiny pixel fur clusters
for x,y in [(73,156),(79,160),(93,179),(56,177),(116,115),(125,120),(130,75),(135,71),(177,129)]:r((x,y,x+4,y+1),'#b4774b')
save(im,'portrait.png')
# Enemy sprites, 4 frames each, each cell 32x32
for kind in range(4):
 atlas=canvas(128,32)
 for f in range(4):
  im=canvas(32,32);d=ImageDraw.Draw(im);b=f%2
  if kind==0:
   d.polygon([(2,27),(2,20),(5,16-b),(9,13-b),(18,12+b),(24,16),(28,23),(29,27),(25,29),(5,29)],fill=INK)
   d.polygon([(4,26),(5,20),(10,15-b),(18,14+b),(23,18),(26,24),(27,27),(6,27)],fill='#514678');d.polygon([(6,22),(9,17-b),(18,16+b),(20,19),(12,22)],fill='#897aa6');d.rectangle((10,21,12,24),fill=JADE);d.rectangle((20,21,22,24),fill=JADE);d.rectangle((15,25,18,25),fill='#b79db4')
  elif kind==1:
   d.polygon([(5,18),(4,10),(8,5),(15,2),(22,5),(27,11),(26,20),(22,25+b),(17,22),(12,29-b),(9,23),(4,26)],fill=INK)
   d.polygon([(7,17),(6,11),(10,7),(15,4),(22,7),(25,12),(24,19),(22,23+b),(17,20),(12,25-b),(10,21),(6,22)],fill='#76a9ae');d.polygon([(9,11),(14,6),(20,8),(22,13),(15,12),(10,17)],fill='#b9e2ce');d.rectangle((10,13,12,17),fill=INK);d.rectangle((19,13,21,17),fill=INK);d.rectangle((14,19,17,20),fill=INK)
  else:
   d.polygon([(4,10),(3,2),(9,5),(12,8),(20,8),(24,3),(29,2),(27,12),(30,20),(27,29),(5,29),(2,21)],fill=INK)
   d.polygon([(5,5),(10,9),(7,11)],fill=GOLD);d.polygon([(26,5),(25,11),(22,9)],fill=GOLD);d.polygon([(5,13),(11,10),(22,10),(27,16),(28,23),(24,27),(7,27),(4,22)],fill='#ad4d51');d.polygon([(7,15),(13,12),(22,12),(25,17),(16,16),(9,20)],fill='#e17a64');d.polygon([(7,17),(13,19),(13,22),(8,21)],fill=INK);d.polygon([(19,19),(25,17),(24,21),(19,22)],fill=INK);d.rectangle((11,19,12,20),fill=GOLD);d.rectangle((20,19,21,20),fill=GOLD);d.rectangle((12,24,20,25),fill=INK);d.rectangle((12,23,14,24),fill=PAPER);d.rectangle((18,23,20,24),fill=PAPER);d.rectangle((6+b,27,11+b,29),fill=INK);d.rectangle((21-b,27,26-b,29),fill=INK)
  if kind==3:
   # Armored Oni: three serrated crown spikes, lateral thorns, dark red shell.
   # All frames retain the same baseline and clear high-contrast danger silhouette.
   d.polygon([(3,16),(0,10),(7,12),(6,4),(12,9),(15,0),(19,8),(24,2),(25,11),(31,8),(29,17),(31,23),(25,29),(6,29),(1,23)],fill=INK)
   d.polygon([(2,12),(7,14),(8,17),(3,16)],fill=PAPER)
   d.polygon([(8,6),(13,10),(10,13)],fill='#e8b85b')
   d.polygon([(15,2),(18,10),(12,11)],fill=PAPER)
   d.polygon([(23,4),(24,12),(19,11)],fill='#e8b85b')
   d.polygon([(29,10),(27,16),(24,14)],fill=PAPER)
   d.polygon([(4,17),(8,12),(14,11),(21,11),(27,15),(29,23),(24,27),(7,27),(3,23)],fill='#873d52')
   d.polygon([(6,17),(12,13),(21,13),(25,16),(16,16),(9,20)],fill='#ce695d')
   d.rectangle((5,22,8,24),fill='#5e3454');d.rectangle((24,22,27,24),fill='#5e3454')
   d.polygon([(7,17),(13,19),(13,22),(8,21)],fill=INK);d.polygon([(19,19),(25,17),(24,21),(19,22)],fill=INK)
   d.rectangle((11,19,12,20),fill=GOLD);d.rectangle((20,19,21,20),fill=GOLD)
   d.rectangle((12,24,20,25),fill=INK);d.rectangle((12,23,14,24),fill=PAPER);d.rectangle((18,23,20,24),fill=PAPER)
   d.rectangle((6+b,27,11+b,29),fill=INK);d.rectangle((21-b,27,26-b,29),fill=INK)
  atlas.alpha_composite(im,(f*32,0))
 save(atlas,['slime.png','spirit.png','oni.png','thorn.png'][kind])
# Items and terrain decorations
for name in ['seal','drop','heart','lantern','checkpoint','torii','bamboo','tree','fern','shrine','spike','sign']:
 sizes={'seal':(20,24),'drop':(12,16),'heart':(16,16),'lantern':(16,24),'checkpoint':(26,48),'torii':(110,96),'bamboo':(44,100),'tree':(96,112),'fern':(32,22),'shrine':(136,110),'spike':(16,16),'sign':(24,32)}
 w,h=sizes[name]; im=canvas(w,h);d=ImageDraw.Draw(im)
 if name=='seal':
  d.polygon([(10,0),(19,5),(19,18),(10,23),(0,18),(0,5)],fill=INK);d.polygon([(10,2),(17,6),(17,17),(10,21),(2,17),(2,6)],fill=GOLD);d.polygon([(10,4),(15,7),(15,16),(10,19),(4,16),(4,7)],fill='#a86c4c');d.polygon([(10,5),(14,10),(10,17),(6,10)],fill=PAPER);d.rectangle((9,8,10,14),fill='#514678');d.rectangle((7,10,12,11),fill='#514678')
 elif name=='drop':
  d.polygon([(6,0),(11,9),(10,13),(6,15),(1,13),(0,9)],fill=INK);d.polygon([(6,3),(9,9),(8,12),(6,13),(2,11),(2,9)],fill=JADE);d.rectangle((4,6,5,9),fill=PAPER);d.rectangle((7,10,8,11),fill='#478e9a')
 elif name=='heart':
  d.polygon([(0,4),(3,1),(6,1),(8,3),(10,1),(13,1),(15,4),(15,8),(8,15),(0,8)],fill=INK);d.polygon([(2,5),(4,3),(6,3),(8,5),(10,3),(12,3),(14,5),(13,8),(8,13),(2,8)],fill=RED);d.rectangle((4,4,5,6),fill='#ffd7b9')
 elif name in ('lantern','checkpoint'):
  cx=w//2; y=2 if name=='lantern' else 8
  if name=='checkpoint':d.rectangle((cx-2,25,cx+2,h-3),fill='#6e514d');d.rectangle((cx-6,h-5,cx+6,h-1),fill=INK);d.rectangle((cx-5,h-4,cx+5,h-3),fill='#b29883')
  d.polygon([(cx-7,y+5),(cx,y),(cx+7,y+5),(cx+8,y+7),(cx-8,y+7)],fill=INK);d.rectangle((cx-6,y+7,cx+6,y+20),fill=INK);d.rectangle((cx-4,y+8,cx+4,y+18),fill=GOLD if name=='lantern' else JADE);d.rectangle((cx-2,y+9,cx+2,y+17),fill=PAPER);d.line((cx,y+7,cx,y+19),fill='#87634c');d.rectangle((cx-7,y+20,cx+7,y+22),fill=INK)
 elif name=='torii':
  for x in (15,86):
   d.polygon([(x,21),(x+10,21),(x+8,93),(x-2,93)],fill=INK);d.polygon([(x+2,23),(x+8,23),(x+6,89),(x,89)],fill=RED);d.rectangle((x,85,x+9,94),fill='#34304c')
  d.rectangle((6,29,103,36),fill=INK);d.rectangle((8,30,101,33),fill='#bb544c');d.polygon([(0,4),(18,8),(91,8),(109,4),(105,17),(5,17)],fill=INK);d.polygon([(3,5),(19,10),(91,10),(106,5),(104,12),(5,13)],fill='#e1795e');d.rectangle((12,18,98,25),fill=RED);d.rectangle((50,18,59,35),fill=INK);d.rectangle((52,20,57,31),fill=GOLD)
 elif name=='bamboo':
  rng=random.Random(87)
  for x,hh in [(8,86),(18,99),(31,75),(39,93)]:
   d.rectangle((x,100-hh,x+3,99),fill='#2e554e');d.rectangle((x+1,100-hh,x+1,99),fill='#72967b');
   for y in range(104-hh,100,15):
    d.rectangle((x-1,y,x+4,y+1),fill='#1c3b3a'); side=rng.choice([-1,1]);d.polygon([(x+2,y+2),(x+side*10,y-4),(x+side*6,y+5)],fill='#477361');d.polygon([(x+2,y+3),(x+side*13,y+9),(x+side*4,y+8)],fill='#659579')
 elif name=='tree':
  rng=random.Random(45);d.polygon([(40,112),(42,51),(24,30),(29,27),(46,42),(54,18),(61,18),(55,56),(63,69),(59,112)],fill='#29293b');d.polygon([(45,112),(46,55),(51,44),(51,79),(56,112)],fill='#71514e')
  for x,y,rr in [(17,28,18),(38,18,22),(63,19,21),(81,38,16),(53,40,24),(24,48,20)]:
   d.ellipse((x-rr,y-rr,x+rr,y+rr),fill='#283b49');d.ellipse((x-rr+3,y-rr+3,x+rr-3,y+rr-6),fill='#3d615c');d.ellipse((x-rr+5,y-rr+4,x+rr-4,y+rr-12),fill='#507a68')
   for _ in range(12):
    xx=x+rng.randint(-rr//2,rr//2);yy=y+rng.randint(-rr//2,rr//2);d.rectangle((xx,yy,xx+3,yy+1),fill='#72977a')
 elif name=='fern':
  for x,y in [(1,4),(5,0),(11,3),(18,0),(24,5),(31,9)]:d.polygon([(16,21),(x,y),(x+5,y+2),(18,20)],fill='#4d8069');d.line((16,21,x+2,y+2),fill='#8cb28a')
 elif name=='shrine':
  d.rectangle((25,37,111,105),fill=INK);d.rectangle((30,41,106,99),fill='#8b5151');d.rectangle((36,48,99,99),fill='#d3ae87');d.rectangle((50,54,85,99),fill=INK);d.rectangle((55,60,80,99),fill='#34305c');d.rectangle((61,65,75,96),fill='#78c6b1');d.rectangle((65,72,71,90),fill=PAPER)
  for x in (30,100):d.rectangle((x,42,x+5,100),fill=RED)
  d.polygon([(0,35),(23,28),(45,15),(67,4),(90,15),(113,28),(135,35),(130,44),(5,44)],fill=INK);d.polygon([(5,34),(25,29),(46,17),(67,8),(90,17),(111,29),(130,34),(126,38),(9,38)],fill='#55547a');d.line((14,35,67,13,121,35),fill='#9b8aa0',width=2);d.rectangle((18,100,117,104),fill='#937d76');d.rectangle((9,105,126,109),fill='#585366')
 elif name=='spike':d.polygon([(0,15),(8,0),(15,15)],fill=INK);d.polygon([(3,13),(8,3),(12,13)],fill='#b69da8');d.line((7,5,6,12),fill=PAPER)
 elif name=='sign':d.rectangle((10,10,13,31),fill='#704a48');d.rectangle((1,3,22,16),fill=INK);d.rectangle((3,5,20,14),fill='#bb956f');d.line((7,9,16,9),fill=INK,width=2);d.polygon([(15,6),(19,9),(15,12)],fill=INK)
 save(im,name+'.png')
# 4 seamless sky and parallax layers. Native resolution 384x216.
areas=[('#353052','#b9a3a0','#eacb98','#77718a','#485c68','#283f4d','#1d3441'),('#292b4c','#8f9da7','#efdcbb','#6b718c','#405c71','#2d425a','#253647'),('#211d3f','#8f637c','#ec9a82','#65506c','#4a375b','#332b48','#251e3a'),('#191f42','#797ca4','#f3dfb7','#595e8a','#414b75','#2d385d','#232b50')]
for a,(top,bottom,moon,mtn,far,mid,near) in enumerate(areas):
 rng=random.Random(801+a);im=canvas(384,216);d=ImageDraw.Draw(im)
 for y in range(216):
  t=min(1,y/190);d.line((0,y,383,y),fill=blend(top,bottom,math.floor(t*24)/24))
 mx=[284,281,290,271][a];my=[49,48,55,65][a];rad=[24,27,29,44][a]
 for rr,cc in [(rad+9,blend(top,moon,.17)),(rad+5,blend(top,moon,.25)),(rad,moon)]:d.ellipse((mx-rr,my-rr,mx+rr,my+rr),fill=cc)
 for _ in range(50):
  x=rng.randrange(384);y=rng.randrange(114)
  if (x-mx)**2+(y-my)**2> (rad+8)**2:d.point((x,y),fill=blend(top,moon,rng.uniform(.45,.85)))
 for _ in range(9):
  x=rng.randrange(384);y=rng.randrange(40,142);ll=rng.randrange(14,70);col=blend(top,bottom,.42)
  d.line((x,y,min(383,x+ll),y),fill=col,width=2);d.line((x+4,y-2,min(383,x+ll-5),y-2),fill=col)
 save(im,f'sky{a}.png')
 im=canvas(384,216);d=ImageDraw.Draw(im)
 # mountain ridge periodic at edges, layered snowy/misty facets
 for layer,col,base,amp in [(0,mtn,133,48),(1,far,155,37)]:
  pts=[]
  for x in range(0,385,4):
   y=base+int(amp*(.48*math.sin(x/384*math.tau*2+layer)+.25*math.sin(x/384*math.tau*5+1)+.13*math.cos(x/384*math.tau*9)))
   pts.append((x,y))
  d.polygon(pts+[(384,216),(0,216)],fill=col)
  for i in range(0,len(pts)-8,9):
   x,y=pts[i];xx,yy=pts[i+7];d.polygon([(x,y+2),(xx,yy+2),(xx+8,min(216,yy+38)),(x+15,y+25)],fill=blend(col,top,.13))
 save(im,f'far{a}.png')
 im=canvas(384,216);d=ImageDraw.Draw(im)
 # distant forest silhouette; hand-built branch/leaf shapes
 for x in range(-12,396,12):
  h=rng.randrange(28,75);y=216-h
  if a==3 and x%48==0:
   d.rectangle((x,y+10,x+10,216),fill=mid);d.polygon([(x-13,y+14),(x+5,y),(x+23,y+14)],fill=mid);d.polygon([(x-18,y+27),(x+5,y+12),(x+28,y+27)],fill=mid)
  else:
   d.rectangle((x+3,y+10,x+6,216),fill=mid);d.polygon([(x+4,y),(x-9,y+24),(x-3,y+23),(x-12,y+36),(x+20,y+36),(x+11,y+23),(x+16,y+24)],fill=mid)
 d.rectangle((0,194,383,215),fill=mid)
 for y in (191,199,207):
  for x in range(0,384,19):d.rectangle((x+rng.randrange(6),y,x+rng.randrange(6)+5,y),fill=blend(mid,far,.33))
 save(im,f'mid{a}.png')
 im=canvas(384,216);d=ImageDraw.Draw(im)
 for x in range(7,384,26):
  h=rng.randrange(40,104);y=216-h
  if a in (0,1,2):
   d.rectangle((x,y,x+2,216),fill=near);d.rectangle((x+1,y,x+1,216),fill=blend(near,mid,.4))
   for yy in range(y+6,216,13):
    s=rng.choice([-1,1]);d.polygon([(x,yy),(x+s*12,yy-5),(x+s*6,yy+3)],fill=near);d.polygon([(x,yy+3),(x-s*10,yy+9),(x-s*5,yy+3)],fill=near)
  else:
   d.rectangle((x, y+20,x+3,216),fill=near);d.polygon([(x+1,y),(x-11,y+21),(x+13,y+21)],fill=near);d.polygon([(x+1,y+13),(x-16,y+32),(x+18,y+32)],fill=near)
 d.rectangle((0,208,383,215),fill=near);save(im,f'near{a}.png')
# Terrain tiles: topsoil/stone and repeatable fill, each area one 32x32 tile pair.
for a in range(4):
 rng=random.Random(900+a);im=canvas(64,32);d=ImageDraw.Draw(im)
 base=['#694f50','#67545d','#50405c','#5d546b'][a];dark=['#493c4b','#403849','#332d4b','#393447'][a];surface=['#76a17b','#8eb7a5','#a77c9a','#c2ae99'][a];shade=['#3d6d5c','#4a7977','#704e78','#8a7886'][a]
 for off in (0,32):
  d.rectangle((off,0,off+31,31),fill=base)
  for _ in range(38):
   x=off+rng.randrange(30);y=rng.randrange(32);d.rectangle((x,y,min(off+31,x+rng.randrange(1,4)),min(31,y+1)),fill=rng.choice([dark,blend(base,surface,.16)]))
 if a==3:
  for y in (12,24):d.line((0,y,31,y),fill=dark,width=2);d.line((32,y,63,y),fill=dark,width=2)
  for x,y in [(9,12),(22,24),(43,12),(52,24)]:d.line((x,y-10,x,y),fill=dark)
 d.rectangle((0,0,31,3),fill=surface);d.rectangle((0,4,31,8),fill=shade)
 for x in range(0,32,3):d.rectangle((x,6,x+1,rng.randrange(8,13)),fill=shade);d.point((x,1),fill=blend(surface,PAPER,.4))
 save(im,f'tile{a}.png')
print('Generated',len(list(OUT.glob('*.png'))),'PNG assets')
# Offline fallback for browsers that forbid Canvas pixel reads from file:// images.
# The game still computes alpha bounds with getImageData on normal HTTP origins.
import json
all_bounds={}
for n,num,w,h in [('sumi',16,56,44),('slime',4,32,32),('spirit',4,32,32),('oni',4,32,32),('thorn',4,32,32)]:
 im=Image.open(OUT/(n+'.png')).convert('RGBA');frames=[]
 for i in range(num):
  alpha=im.crop((i*w,0,(i+1)*w,h)).getchannel('A').point(lambda v:255 if v>24 else 0)
  l,t,r,b=alpha.getbbox() or (0,0,w,h)
  frames.append(dict(sx=i*w+l,sy=t,w=r-l,h=b-t,ox=l,oy=t))
 all_bounds[n]=frames
(OUT.parent/'js'/'sprite-bounds.js').write_text('/* Generated alpha bounds for restricted local-file origins. */\nwindow.InkSpriteBounds = '+json.dumps(all_bounds,separators=(',',':'))+';\n')

# Spirit Awakening: original hand-drawn pixel icons, interactive tiles and foes.
def icon(name,draw,w=32,h=32):
 im=canvas(w,h);draw(ImageDraw.Draw(im));save(im,name+'.png')
def block(d,kind):
 edge='#302b49'; d.polygon([(3,0),(28,0),(31,3),(31,28),(28,31),(3,31),(0,28),(0,3)],fill=INK)
 fill={'mystery':'#b88344','spent':'#554d69','breakable':'#665076','switch':'#385e67'}[kind]
 d.rectangle((3,3,28,28),fill=fill);d.line((3,3,28,3,28,28),fill=GOLD if kind=='mystery' else '#ada0c2',width=2);d.line((3,4,3,28,27,28),fill='#302b49',width=2)
 for x,y in [(5,5),(25,5),(5,25),(25,25)]:d.rectangle((x,y,x+1,y+1),fill=PAPER if kind=='mystery' else '#9184a7')
 if kind=='mystery':
  d.polygon([(16,6),(24,15),(16,24),(8,15)],fill='#73513c',outline=GOLD);d.rectangle((14,10,17,17),fill=PAPER);d.rectangle((14,20,17,22),fill=PAPER)
 elif kind=='spent':d.polygon([(16,10),(21,15),(16,20),(11,15)],fill='#34305c',outline='#9184a7')
 elif kind=='breakable':d.line((17,3,11,12,19,16,13,21,16,29),fill=INK,width=3);d.line((11,12,3,14),fill=INK,width=2);d.line((19,16,28,10),fill=INK,width=2);d.line((19,16,28,23),fill='#b18bad',width=1)
for n in ['mystery','spent','breakable']:icon(n,lambda d,n=n:block(d,n))
def mushroom(d):
 d.ellipse((5,23,34,29),fill='#22283f');d.polygon([(14,15),(26,15),(28,25),(25,28),(13,28),(10,25)],fill=INK);d.rectangle((15,14,24,24),fill='#e2cbb1');d.rectangle((18,14,21,25),fill=PAPER)
 d.polygon([(0,15),(3,7),(10,2),(29,2),(36,7),(39,15),(34,19),(5,19)],fill=INK);d.polygon([(3,14),(6,8),(13,4),(26,4),(33,8),(36,14),(32,17),(7,17)],fill='#50968c');d.polygon([(6,11),(13,5),(25,5),(31,10),(22,10),(16,13)],fill=JADE)
 for x,y in [(10,9),(21,6),(29,12)]:d.rectangle((x,y,x+3,y+2),fill=PAPER)
 d.rectangle((8,16,30,17),fill='#d1e7b4')
icon('mushroom',mushroom,40,30)
def plate(d,on):
 d.polygon([(2,10),(6,4),(33,4),(38,10),(38,14),(2,14)],fill=INK);d.rectangle((6,8,33,11),fill='#625877');d.polygon([(9,5),(13,1),(26,1),(31,5),(29,8),(11,8)],fill=JADE if on else '#937baf');d.line((13,3,26,3),fill=PAPER if on else '#c3afd5',width=2)
for n,on in [('switch_off',False),('switch_on',True)]:icon(n,lambda d,on=on:plate(d,on),40,16)
def charm(d):
 d.ellipse((5,2,26,25),fill=INK);d.polygon([(16,2),(28,7),(27,20),(16,30),(5,20),(4,7)],fill=GOLD,outline=INK);d.polygon([(16,6),(23,10),(22,19),(16,24),(10,19),(9,10)],fill='#4b8b89');d.polygon([(16,9),(20,14),(16,19),(12,14)],fill=PAPER)
def wind(d):
 d.polygon([(5,26),(9,8),(17,3),(28,2),(25,12),(16,22),(8,25),(4,29)],fill=INK);d.polygon([(8,24),(11,9),(18,5),(25,4),(23,11),(15,20)],fill=JADE);d.line((7,26,22,7),fill=PAPER,width=2);d.line((14,15,11,11),fill='#d3f4df',width=2);d.line((17,13,22,12),fill='#d3f4df',width=2)
def golden(d):
 d.polygon([(16,1),(20,8),(26,15),(29,21),(24,28),(16,31),(7,28),(3,21),(7,14),(12,7)],fill=INK);d.polygon([(16,4),(19,11),(26,20),(24,25),(16,28),(9,25),(6,20),(10,12)],fill=GOLD);d.polygon([(14,9),(10,17),(11,22),(14,23),(16,18)],fill=PAPER);d.rectangle((18,24,22,25),fill='#ba794b')
icon('guardian',charm);icon('wind',wind);icon('golden',golden)
def portal(d):
 d.polygon([(1,19),(5,7),(12,3),(19,7),(23,19),(21,35),(3,35)],fill=INK);d.polygon([(5,19),(8,10),(12,7),(16,10),(19,19),(17,31),(7,31)],fill='#4b586f');d.polygon([(12,10),(16,18),(12,26),(8,18)],fill=JADE);d.rectangle((11,16,13,20),fill=PAPER)
icon('secret_gate',portal,24,36)
def bolt(d):
 d.polygon([(0,7),(5,1),(12,1),(17,7),(12,13),(5,13)],fill=INK);d.polygon([(3,7),(7,3),(12,3),(15,7),(12,11),(7,11)],fill='#b97caf');d.rectangle((7,5,11,8),fill='#f2b8d6')
icon('bolt',bolt,18,14)
# Four-frame atlases, fixed feet baseline matching the legacy enemies.
for n in ['hopper','cursed']:
 atlas=canvas(128,32)
 for f in range(4):
  im=canvas(32,32);d=ImageDraw.Draw(im)
  if n=='hopper':
   off=[0,2,-1,1][f];d.ellipse((1,11+off,30,29),fill=INK);d.ellipse((4,12+off,27,26),fill='#647c91');d.ellipse((6,12+off,24,21+off),fill='#9bc7c0');d.polygon([(5,14+off),(4,4+off),(10,2+off),(13,14+off)],fill=INK);d.polygon([(7,12+off),(6,5+off),(9,4+off),(11,12+off)],fill='#78c6b1');d.polygon([(19,13+off),(21,2+off),(26,4+off),(27,15+off)],fill=INK);d.polygon([(21,12+off),(23,5+off),(25,6+off),(25,13+off)],fill=JADE);d.rectangle((8,17+off,11,20+off),fill=INK);d.rectangle((20,17+off,23,20+off),fill=INK);d.rectangle((13,23,18,24),fill='#e8b85b');d.rectangle((3,26,12,29),fill='#34305c');d.rectangle((20,26,29,29),fill='#34305c')
  else:
   d.polygon([(7,7),(13,1),(19,1),(25,7),(29,11),(25,14),(23,24),(27,28),(19,30),(13,29),(5,28),(9,24),(7,14),(3,11)],fill=INK);d.polygon([(6,10),(12,5),(20,5),(26,10)],fill='#be8d66');d.rectangle((10,11,22,24),fill=['#ca6a87','#d87c91','#e0929d','#d87c91'][f]);d.rectangle((12,12,20,23),fill='#e8b85b');d.rectangle((15,11,17,24),fill='#a35a69');d.rectangle((10,15,13,17),fill=INK);d.rectangle((19,15,22,17),fill=INK);d.polygon([(8,26),(24,26),(22,28),(17,28),(16,31),(14,28),(10,28)],fill='#8b668d');d.rectangle((15,1,17,4),fill=GOLD)
  atlas.alpha_composite(im,(f*32,0))
 save(atlas,n+'.png')
 for i in range(4):
  alpha=atlas.crop((i*32,0,(i+1)*32,32)).getchannel('A');l,t,r,b=alpha.getbbox();all_bounds.setdefault(n,[]).append(dict(sx=i*32+l,sy=t,w=r-l,h=b-t,ox=l,oy=t))
(OUT.parent/'js'/'sprite-bounds.js').write_text('/* Generated alpha bounds for restricted local-file origins. */\nwindow.InkSpriteBounds = '+json.dumps(all_bounds,separators=(',',':'))+';\n')
print('Spirit Awakening assets:',len(list(OUT.glob('*.png'))))
# Jade inlaid masonry for exploration routes. Tile pair mirrors the terrain format.
im=canvas(64,32);d=ImageDraw.Draw(im)
for off in (0,32):
 d.rectangle((off,0,off+31,31),fill='#404956')
 for y in (10,21):d.line((off,y,off+31,y),fill='#292e49',width=2)
 for x,y in [(8,10),(23,21),(14,31)]:d.line((off+x,y-10,off+x,y),fill='#292e49',width=2)
 d.line((off,2,off+31,2),fill='#9dd8b9',width=2);d.rectangle((off,4,off+31,6),fill='#4d9587')
 for x in (6,22):
  d.polygon([(off+x,11),(off+x+4,15),(off+x,19),(off+x-4,15)],fill='#405f65',outline='#6da99c');d.point((off+x,15),fill=GOLD)
 d.line((off,29,off+31,29),fill='#647183')
save(im,'bonus_tile.png')
print('Final asset count:',len(list(OUT.glob('*.png'))))
