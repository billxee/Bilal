"""Original procedural backgrounds for EP001 (no photos, no people, no depiction
of Allah or any prophet). Drawn on an HTML canvas and rendered at 4224x2376
(10% larger than 4K, so the video can pan slowly across them).

Usage: python3 backgrounds.py OUT_DIR  -> OUT_DIR/<key>.html (render with render_html.js 2112 1188 2)
"""
import os, sys

KEYS = ["title", "dawn_desert", "root_tree", "dawn_desert2", "path_light", "sky_stars",
        "courtyard_light", "hands_city", "summary", "end"]

JS = r"""
const W=2112,H=1188,cv=document.getElementById('c');cv.width=W*2;cv.height=H*2;
const g=cv.getContext('2d');g.scale(2,2);
let seed=%(SEED)d;const R=()=>{seed=(seed*16807)%%2147483647;return (seed-1)/2147483646};
const lin=(y0,y1,stops)=>{const l=g.createLinearGradient(0,y0,0,y1);stops.forEach(([o,c])=>l.addColorStop(o,c));return l};
const rad=(x,y,r,stops)=>{const l=g.createRadialGradient(x,y,0,x,y,r);stops.forEach(([o,c])=>l.addColorStop(o,c));return l};
function sky(stops){g.fillStyle=lin(0,H,stops);g.fillRect(0,0,W,H)}
function glow(x,y,r,c,a){g.fillStyle=rad(x,y,r,[[0,c.replace('A',a)],[1,c.replace('A',0)]]);g.fillRect(0,0,W,H)}
function stars(n,ymax,amax){for(let i=0;i<n;i++){const x=R()*W,y=Math.pow(R(),1.6)*ymax,s=R()*1.3+.3;
  g.globalAlpha=R()*amax;g.fillStyle='#FFF7E6';g.beginPath();g.arc(x,y,s,0,7);g.fill()}g.globalAlpha=1}
function dune(base,amp,col,ph,freq){g.fillStyle=col;g.beginPath();g.moveTo(0,H);
  for(let x=0;x<=W;x+=8){const y=base+Math.sin(x*freq+ph)*amp+Math.sin(x*freq*2.3+ph*1.7)*amp*.35;g.lineTo(x,y)}
  g.lineTo(W,H);g.closePath();g.fill()}
function haze(y,h,c){g.fillStyle=lin(y-h,y+h,[[0,c.replace('A',0)],[.5,c.replace('A',.35)],[1,c.replace('A',0)]]);g.fillRect(0,y-h,W,2*h)}
function vignette(a){g.fillStyle=rad(W/2,H/2,W*.62,[[0,'rgba(0,0,0,0)'],[.65,'rgba(0,0,0,0)'],[1,'rgba(0,0,0,'+a+')']]);g.fillRect(0,0,W,H)}
function grainy(){const im=g.getImageData(0,0,cv.width,cv.height),d=im.data;for(let i=0;i<d.length;i+=4){const n=(R()-.5)*6;d[i]+=n;d[i+1]+=n;d[i+2]+=n}g.putImageData(im,0,0)}
function star8(x,y,r,stroke,lw){g.save();g.translate(x,y);g.strokeStyle=stroke;g.lineWidth=lw;
  for(const rot of [0,Math.PI/4]){g.save();g.rotate(rot);g.strokeRect(-r*.7071,-r*.7071,r*1.4142,r*1.4142);g.restore()}g.restore()}
function lattice(step,stroke,lw,cx,cy,fade){for(let y=-step;y<H+step;y+=step)for(let x=-step;x<W+step;x+=step){
  const d=Math.hypot(x-cx,y-cy)/fade;g.globalAlpha=Math.max(0,1-d);star8(x,y,step*.42,stroke,lw);
  g.beginPath();g.moveTo(x+step*.42,y);g.lineTo(x+step*.58,y);g.moveTo(x,y+step*.42);g.lineTo(x,y+step*.58);g.stroke()}g.globalAlpha=1}
function arch(cx,base,w,h,col){g.fillStyle=col;g.beginPath();const r=w/2;g.moveTo(cx-r,base);g.lineTo(cx-r,base-h+r*1.2);
  g.quadraticCurveTo(cx-r,base-h+r*.15,cx,base-h);g.quadraticCurveTo(cx+r,base-h+r*.15,cx+r,base-h+r*1.2);g.lineTo(cx+r,base);g.closePath();g.fill()}
const K='%(KEY)s';
if(K==='title'||K==='end'){sky([[0,'#06150F'],[.55,'#0E2A22'],[1,'#071812']]);glow(W/2,H*.42,H*.9,'rgba(201,162,74,A)',.16);
  lattice(132,'rgba(201,162,74,.20)',1.1,W/2,H*.42,W*.55);stars(160,H,.25);vignette(.75)}
if(K==='root_tree'||K==='summary'){sky([[0,'#0B231C'],[1,'#0E2A22']]);glow(W*.5,H*.35,H*1.1,'rgba(201,162,74,A)',K==='summary'?.10:.14);
  lattice(110,'rgba(201,162,74,.16)',1,W*.5,H*.35,W*.75);vignette(.7)}
if(K==='dawn_desert'||K==='dawn_desert2'){const late=K==='dawn_desert2';
  sky(late?[[0,'#1E3B4E'],[.45,'#6E7F86'],[.66,'#E2B677'],[.74,'#F2D29A'],[1,'#F2D29A']]:[[0,'#0C1B2E'],[.4,'#2C3B55'],[.62,'#B0705A'],[.72,'#E9A35E'],[1,'#E9A35E']]);
  if(!late)stars(220,H*.4,.7);
  const sx=W*(late?.68:.62),sy=H*(late?.52:.66);glow(sx,sy,H*.5,'rgba(255,200,130,A)',late?.38:.45);
  g.fillStyle='rgba(255,236,200,.95)';g.beginPath();g.arc(sx,sy,late?26:30,0,7);g.fill();
  haze(H*.64,26,'rgba(255,220,170,A)');
  const cols=late?['#8A5A3A','#6A4230','#4A2E22','#2E1C16']:['#5E3A33','#3F2728','#291A1E','#160F13'];
  dune(H*.70,18,cols[0],1.2,.0021);dune(H*.76,26,cols[1],2.4,.0017);dune(H*.85,30,cols[2],.3,.0013);dune(H*.95,34,cols[3],4.1,.0011);
  vignette(.55)}
if(K==='path_light'){sky([[0,'#0D1E2C'],[.5,'#3B4C5E'],[.62,'#D7A86A'],[1,'#2A1E18']]);glow(W/2,H*.62,H*.5,'rgba(255,200,130,A)',.4);
  dune(H*.64,10,'#3B2A22',0,.0018);g.fillStyle=lin(H*.64,H,[[0,'#2A1D17'],[1,'#120C0A']]);g.fillRect(0,H*.66,W,H);
  g.fillStyle=lin(H*.62,H,[[0,'rgba(255,226,170,.85)'],[1,'rgba(201,162,74,.25)']]);g.beginPath();
  g.moveTo(W/2-6,H*.63);g.lineTo(W/2+6,H*.63);g.bezierCurveTo(W*.54,H*.75,W*.70,H*.88,W*.76,H);g.lineTo(W*.30,H);g.bezierCurveTo(W*.40,H*.88,W*.47,H*.75,W/2-6,H*.63);g.fill();
  stars(140,H*.35,.6);vignette(.6)}
if(K==='sky_stars'){sky([[0,'#040A14'],[.6,'#0C1A2C'],[.86,'#1B2E3A'],[1,'#0A1410']]);
  g.save();g.translate(W*.5,H*.4);g.rotate(-.35);g.fillStyle=rad(0,0,W*.5,[[0,'rgba(200,210,255,.10)'],[1,'rgba(200,210,255,0)']]);g.scale(1,.18);g.beginPath();g.arc(0,0,W*.55,0,7);g.fill();g.restore();
  stars(1400,H*.95,.9);glow(W*.5,H*.95,H*.5,'rgba(201,162,74,A)',.18);dune(H*.9,14,'#07100D',1,.0016);dune(H*.95,18,'#040A08',3,.0012);vignette(.6)}
if(K==='courtyard_light'){sky([[0,'#1A120C'],[.5,'#3A2716'],[1,'#120C08']]);glow(W/2,H*.45,H*.95,'rgba(255,210,140,A)',.55);
  for(let i=0;i<7;i++){g.save();g.globalAlpha=.07;g.fillStyle='#FFE2B0';g.beginPath();const x=W*(.2+i*.1);g.moveTo(x,0);g.lineTo(x+60,0);g.lineTo(x+260,H);g.lineTo(x+120,H);g.fill();g.restore()}
  const col='#0F0A07';g.fillStyle=col;g.fillRect(0,0,W,H*.08);g.fillRect(0,H*.86,W,H);
  const n=5,aw=W/n;for(let i=0;i<n;i++){g.save();g.globalCompositeOperation='source-over';}
  g.fillStyle=col;g.beginPath();g.rect(0,H*.08,W,H*.78);
  for(let i=0;i<n;i++){const cx=aw*(i+.5),r=aw*.36,base=H*.86,top=H*.2;g.moveTo(cx-r,base);g.lineTo(cx+r,base);g.lineTo(cx+r,top+r*1.2);
    g.bezierCurveTo(cx+r,top+r*.55,cx+r*.3,top+r*.12,cx,top);g.bezierCurveTo(cx-r*.3,top+r*.12,cx-r,top+r*.55,cx-r,top+r*1.2);g.closePath()}
  g.fill('evenodd');g.fillStyle=lin(H*.86,H,[[0,'rgba(255,214,150,.18)'],[1,'rgba(0,0,0,0)']]);g.fillRect(0,H*.86,W,H);vignette(.6)}
if(K==='hands_city'){sky([[0,'#060B14'],[.55,'#14213A'],[.8,'#3A3248'],[1,'#0A0A10']]);stars(200,H*.45,.5);glow(W*.5,H*.85,H*.7,'rgba(230,170,110,A)',.35);
  for(let layer=0;layer<3;layer++){let x=-20;const base=H*(.76+layer*.07),c=['#1A1A28','#121220','#0A0A12'][layer];
    while(x<W){const bw=40+R()*110,bh=(80+R()*260)*(1-layer*.2);g.fillStyle=c;g.fillRect(x,base-bh,bw,H);
      if(layer<2)for(let wy=base-bh+14;wy<base-10;wy+=18)for(let wx=x+8;wx<x+bw-8;wx+=16){if(R()<.32){g.globalAlpha=.25+R()*.5;g.fillStyle=R()<.8?'#F2C98A':'#CFE0FF';g.fillRect(wx,wy,5,7);g.globalAlpha=1}}
      x+=bw+R()*10}}
  for(let i=0;i<60;i++){const x=R()*W,y=H*(.55+R()*.45),r=8+R()*34;g.fillStyle=rad(x,y,r,[[0,'rgba(242,201,138,'+(.10+R()*.15)+')'],[1,'rgba(242,201,138,0)']]);g.beginPath();g.arc(x,y,r,0,7);g.fill()}
  vignette(.6)}
grainy();document.body.dataset.ready=1;
"""


def page(key, seed):
    return ('<!DOCTYPE html><html><head><meta charset="utf-8"><style>*{margin:0}html,body{width:2112px;height:1188px;'
            'overflow:hidden;background:#000}canvas{width:2112px;height:1188px;display:block}</style></head>'
            f'<body><canvas id="c"></canvas><script>{JS % {"KEY": key, "SEED": seed}}</script></body></html>')


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for i, k in enumerate(KEYS):
        open(f"{out}/{k}.html", "w").write(page(k, 1000 + i * 77))
    print(len(KEYS), "backgrounds ->", out)
