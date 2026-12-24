// Fließendes Wasser: Flachwassergleichungen auf der Grafikkarte (WebGL 2, three.js r188), dazu Schaum, Nässe und Gischt, die mit der gerechneten Strömung ziehen.
// Einheiten: Meter, Sekunden. x nach Osten, z nach Süden, y nach oben. s = Sekunden seit dem ersten Zeichen der Flut.
import * as THREE from 'three';
import { BODEN } from '../../shared/map.js';
import { BODEN as GELAENDE } from './boden.js';

export const FELD = { L: 220, N: 384, TAKT: 1 / 60, START: 54.6 };
// Sparstufen (fluss.sparen): 0 volle Rechnung; 1 halbes Netz, ein Rechenschritt je Takt, Schaum und Neigung einmal je Bild, zusammen etwa ein Sechstel der Arbeit;
// 2 keine Rechnung: Höhe und Strömung kommen aus der Formel der Welle (LAUF), immer genau zur Sekunde s
const V = 'precision highp float;out vec2 q;void main(){vec2 p=vec2(gl_VertexID&1,gl_VertexID>>1)*2.;q=p;gl_Position=vec4(p*2.-1.,0.,1.);}';

// Lauf der Welle und Zufluss am Nordrand. Dieselbe Funktion zeichnet auch das Meer nördlich der Karte.
export const LAUF = /* glsl */`
uniform float s;
float grund(float b){return b<-.15?mix(-.15,b,smoothstep(71.5,75.,s)):b;}   // solange das Wasser steht, ist die Schlucht für die Rechnung flach
float hash1(float n){return fract(sin(n)*43758.5453);}
float wn(float x){float i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(hash1(i),hash1(i+1.),f)*2.-1.;}
float mittel(){return -80.+(s-57.)*19.;}
float front(float x){float a=wn(x*.05+3.),b=wn(x*.12+s*.25);return mittel()-.8+6.8*a*abs(a)+3.8*b+1.5*wn(x*.31-s*.7)+.5*wn(x*.8+s*1.3);}
// h, Geschwindigkeit nach Süden
vec2 zufluss(vec2 p){
  float d=front(p.x)-p.y; if(d<0.)return vec2(0.);
  float voll=6.2*smoothstep(-.5,5.,d)+1.3*exp(-pow((d-8.)/6.,2.));                 // Kamm
  voll-=3.4*smoothstep(10.,38.,d);
  voll+=(.55*wn(d*.055+.7*wn(p.x*.021))+.35*wn(d*.13+p.x*.017+1.7*wn(p.x*.04)))*smoothstep(8.,25.,d);
  float ab=smoothstep(65.5,69.,s), leer=smoothstep(71.,75.,s);
  voll=mix(voll,2.6+.2*sin(d*.2),ab)*(1.-leer);
  float v=mix(19.,2.,ab); v=mix(v,-3.,leer);
  return vec2(max(voll,0.),v);
}`;

const G = /* glsl */`precision highp float;precision highp sampler2D;in vec2 q;
const float L=${FELD.L.toFixed(1)};uniform int N;uniform float DX;const float g=9.81;const float WAND=8.;`;

const RECHNEN = G + LAUF + /* glsl */`
uniform sampler2D zu,boden,vor;uniform float dt,halb,offen;out vec4 aus;
vec4 T(ivec2 i){i=clamp(i,ivec2(0),ivec2(N-1));vec4 a=texelFetch(zu,i,0);float h=max(a.x,0.);float k=h>.004?1./h:0.;vec2 v=a.yz*k;return vec4(h,v,grund(texelFetch(boden,i,0).x));}
float mm(float a,float b){return a*b<=0.?0.:abs(a)<abs(b)?a:b;}
float gr(float a,float b){return mm(.5*(a+b),1.3*mm(a,b));}
// halbe Steigung von (Oberfläche, h, u, v)
vec4 St(vec4 a,vec4 b,vec4 c){if(b.x<.02)return vec4(0.);vec4 l=vec4(b.x+b.w-a.x-a.w,b.x-a.x,b.yz-a.yz),r=vec4(c.x+c.w-b.x-b.w,c.x-b.x,c.yz-b.yz);if(a.x<.02||c.x<.02)return vec4(0.);return .5*vec4(gr(l.x,r.x),gr(l.y,r.y),gr(l.z,r.z),gr(l.w,r.w));}
vec4 S(vec4 b,vec4 st,float z){float w=b.x+b.w+z*st.x,h=max(b.x+z*st.y,0.);return vec4(h,b.yz+z*st.zw,w-h);} // h,u,v,b an der Kante
// Fluss durch eine Kante, u = Geschwindigkeit durch die Kante
vec3 HLL(float hl,vec2 vl,float hr,vec2 vr){
  if(hl<.001&&hr<.001)return vec3(0.);float cl=sqrt(g*hl),cr=sqrt(g*hr);
  float us=.5*(vl.x+vr.x)+cl-cr,cs=max(0.,.5*(cl+cr)+.25*(vl.x-vr.x));
  float sl=hl<.001?vr.x-2.*cr:min(vl.x-cl,us-cs),sr=hr<.001?vl.x+2.*cl:max(vr.x+cr,us+cs);
  vec3 ul=vec3(hl,hl*vl),ur=vec3(hr,hr*vr),fl=vec3(hl*vl.x,hl*vl.x*vl.x+.5*g*hl*hl,hl*vl.x*vl.y),fr=vec3(hr*vr.x,hr*vr.x*vr.x+.5*g*hr*hr,hr*vr.x*vr.y);
  if(sl>=0.)return fl;if(sr<=0.)return fr;vec3 f=(sr*fl-sl*fr+sl*sr*(ur-ul))/(sr-sl);
  f.z=f.x*(f.x>0.?vl.y:vr.y);return f;}
// Beitrag einer Richtung: a b [c] d e
vec3 R(vec4 a,vec4 b,vec4 c,vec4 d,vec4 e){
  vec4 sb=St(a,b,c),sc=St(b,c,d),sd=St(c,d,e);vec4 bo=S(b,sb,1.),cw=S(c,sc,-1.),co=S(c,sc,1.),dw=S(d,sd,-1.);
  float z1=max(bo.w,cw.w),z2=max(co.w,dw.w);
  float h1=max(0.,bo.x+bo.w-z1),h2=max(0.,cw.x+cw.w-z1),h3=max(0.,co.x+co.w-z2),h4=max(0.,dw.x+dw.w-z2);
  vec3 F1=HLL(h1,bo.yz,h2,cw.yz),F2=HLL(h3,co.yz,h4,dw.yz);
  F1.y+=.5*g*(cw.x*cw.x-h2*h2);F2.y+=.5*g*(co.x*co.x-h3*h3);
  vec3 r=F1-F2;r.y-=.5*g*(co.x+cw.x)*(co.w-cw.w);return r;}
// Boden ohne Schlucht versickert fleckig: der letzte Rest zerfällt in Lachen statt in glatte Bögen
float sicker(vec2 p){p+=5.*vec2(wn(p.y*.06),wn(p.x*.07+3.));return .5+.28*wn(p.x*.075+1.8*wn(p.y*.05))+.22*wn(p.y*.09+1.6*wn(p.x*.06+5.))+.16*wn(p.x*.23+p.y*.17+1.5*wn(p.y*.2))+.12*wn(p.y*.33-p.x*.21);}
void main(){
  ivec2 i=ivec2(gl_FragCoord.xy);vec2 p=(gl_FragCoord.xy/float(N)-.5)*L;
  vec4 c=T(i);float B=c.w;
  if(p.y<-L*.5+2.){vec2 z=zufluss(p);if(s<76.){aus=vec4(max(z.x-B,0.),0.,max(z.x-B,0.)*z.y,0.);return;}}
  vec4 a=T(i+ivec2(-2,0)),b=T(i+ivec2(-1,0)),d=T(i+ivec2(1,0)),e=T(i+ivec2(2,0));
  vec3 dx=R(a,b,c,d,e);
  a=T(i+ivec2(0,-2)),b=T(i+ivec2(0,-1)),d=T(i+ivec2(0,1)),e=T(i+ivec2(0,2));
  vec3 dz=R(a.xzyw,b.xzyw,c.xzyw,d.xzyw,e.xzyw).xzy;
  vec3 U=vec3(c.x,c.x*c.yz)+dt/DX*(dx+dz);
  // Zähigkeit durch Wirbel: rundet Kämme und Stufen, wie es kleine Strudel im wirklichen Wasser tun
  if(c.x>.3){vec3 m=vec3(0.);float n=0.;for(int k=0;k<4;k++){vec4 o=T(i+ivec2(k==0?-1:k==1?1:0,k==2?-1:k==3?1:0));if(o.x>.3&&abs(o.w-B)<1.5){m+=vec3(o.x+o.w-c.x-B,o.yz-c.yz);n+=1.;}}if(n>0.){float z=.045*min(1.,c.x);U.x+=z*m.x;U.yz+=c.x*z*m.yz+z*m.x*c.yz;}}
  if(halb>.5)U=.5*(U+texelFetch(vor,i,0).xyz);
  float h=max(U.x,0.);vec2 v=h>.004?U.yz/h:vec2(0.);
  float r=length(v);v/=1.+dt*g*.0009*r/pow(max(h,.05),1.3333);r=length(v);if(r>26.)v*=26./r;
  v/=1.+dt*3.*offen*smoothstep(71.,74.,s);   // auf offenem Boden bleibt das Wasser beim Sinken stehen, statt von den Rändern her keilförmig abzulaufen
  // die Front hält die Linie, an der die Regeln die Einheiten sterben lassen
  float f=front(p.x);
  if(s<67.5){ h*=clamp((f-p.y)/DX+.5,0.,1.); if(p.y<f){ float n=f-p.y; if(n<14.&&h>.05) v.y+=max(0.,19.-v.y)*(1.-n/14.)*dt*3.;
      if(B<4.&&n<16.){ float z=(4.9+1.*wn(p.x*.07+s*.4))*smoothstep(-.3,2.5,n)*(1.-smoothstep(5.,16.,n)),m=max(0.,z-h)*min(1.,dt*7.); if(m>0.){v=mix(v,vec2(v.x,19.),m/max(h+m,.01));h+=m;} }  } }
  // im Windschatten der Bauten füllen Wirbel das Loch auf, das die reine Rechnung lange trocken ließe
  if(s<71.5&&f-p.y>14.)h+=max(0.,clamp(3.3-B,.3,1.5)-h)*dt*1.3;
  if(B>WAND)h=0.;   // Kasernen ragen heraus
  // Abfluss in der Schlucht und an den Rändern
  float ab=smoothstep(71.5,74.,s);
  if(ab>0.){ float loch=smoothstep(-1.5,-2.2,B),rand=smoothstep(L*.5-7.,L*.5-1.,max(abs(p.x),abs(p.y))); h=max(0.,h-dt*ab*(loch*9.*step(s<82.5?.7:0.,h)+rand*4.*(1.-.93*offen)+.10+offen*(.05+.20*sicker(p))+.35*smoothstep(80.,85.,s))); }
  aus=vec4(h,h*v,0.);
}`;

// Bild der Rechnung: Oberfläche, Tiefe, Geschwindigkeit; trockene Zellen bekommen eine Oberfläche unter dem Boden, damit die Uferlinie glatt ist
const ZEIGEN = G + LAUF + /* glsl */`
uniform sampler2D zu,boden,nahe;out vec4 aus;
// langsame Wirbel im Stillwasser hinter Bauten: feiner als das Rechennetz sie tragen kann; divergenzfrei, Drehsinn und Ort wandern
float psi(vec2 p){p.y-=s*1.1;return wn(p.x*.15+1.5*wn(p.y*.07+s*.11))*wn(p.y*.13+1.3*wn(p.x*.09-s*.13)+7.)+.35*wn(p.x*.33+s*.2+wn(p.y*.21))*wn(p.y*.31-s*.17+3.);}
vec2 wirbel(vec2 v,float h,float nb){float k=nb*smoothstep(8.,3.,length(v))*smoothstep(.15,.6,h)*(1.-smoothstep(72.,75.,s));if(k<.01)return v;vec2 p=(q-.5)*L;float a=psi(p),b=psi(p+vec2(.5,0.)),c=psi(p+vec2(0.,.5));return v+k*17.*vec2(c-a,a-b);}
void main(){ivec2 i=ivec2(gl_FragCoord.xy);vec4 a=texelFetch(zu,i,0);vec4 nb=texelFetch(nahe,i,0);float B=grund(texelFetch(boden,i,0).x);
  if(nb.r>.5){ // an der Wand läuft der Spiegel waagrecht in das Gebäude hinein; dünne Reste auf dem Mauerfuß zählen nicht
    float w=0.,n=0.,tf=0.;vec2 v=vec2(0.);for(int y=-3;y<=3;y++)for(int x=-3;x<=3;x++){ivec2 j=clamp(i+ivec2(x,y),ivec2(0),ivec2(N-1));vec4 c=texelFetch(zu,j,0);if(c.x>.03&&texelFetch(nahe,j,0).r<.5){float k=exp(-float(x*x+y*y)*.3);w+=k*(c.x+grund(texelFetch(boden,j,0).x));v+=k*c.yz/c.x;tf+=k*c.x;n+=k;}}
    if(n>0.){w/=n;tf/=n;v/=n;aus=vec4(w,tf,wirbel(v,tf,nb.b));return;}
    if(B>WAND){aus=vec4(1.,-.6,0.,0.);return;}}
  if(a.x>.03){vec2 v=a.yz/a.x;float w=0.,n=0.,o=a.x+B;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){ivec2 j=clamp(i+ivec2(x,y),ivec2(0),ivec2(N-1));vec4 c=texelFetch(zu,j,0);if(c.x>.03){float k=float((2-abs(x))*(2-abs(y)));w+=k*(c.x+grund(texelFetch(boden,j,0).x));n+=k;}}
    w/=n;o=min(mix(o,w,.75),w+.5);o=o>9.?9.+3.*(1.-exp(-(o-9.)/3.)):o;o=max(o,B+.02);aus=vec4(o,o-B,wirbel(v,o-B,nb.b));return;}
  float w=0.,n=0.;vec2 v=vec2(0.);for(int y=-2;y<=2;y++)for(int x=-2;x<=2;x++){ivec2 j=clamp(i+ivec2(x,y),ivec2(0),ivec2(N-1));vec4 c=texelFetch(zu,j,0);if(c.x>.03){float k=1./float(x*x+y*y);w+=k*(c.x+grund(texelFetch(boden,j,0).x));v+=k*c.yz/c.x;n+=k;}}
  if(n==0.){aus=vec4(B-.3,-.3,0.,0.);return;}
  w=clamp((w/n-B)*.7,.04,1.6);aus=vec4(B-w,-w,v/n);}`;

// r Schaum, g Nässe, b Luft im Wasser, a Brechen (Quelle für Gischt)
// Neigung der Oberfläche (x, z), Wölbung (Kamm > 0), Höhe der Stufe vor der Front; weich gerechnet, damit Licht nicht über die Zellen springt
// breites Mittel der Wasserhöhe (9 m je Zelle); FLACH mildert daran das Relief: das Bild zeigt niedrige, runde Dünung statt steiler Grate
const BREIT = G + /* glsl */`
uniform sampler2D zu;out vec4 aus;
void main(){float w=0.,n=1e-4;for(int y=0;y<8;y++)for(int x=0;x<8;x++){vec4 a=texelFetch(zu,ivec2(gl_FragCoord.xy)*(N/24)+ivec2(x,y)*(N/192)+N/384,0);if(a.y>.05){w+=a.x;n+=1.;}}aus=vec4(w/n,min(n/20.,1.),0.,1.);}`;
export const FLACH = /* glsl */`
uniform sampler2D breit;
float flach(float w,float h,vec2 q){vec2 a=texture(breit,q).xy;vec2 e=vec2(.75/24.,0.);a=.4*a+.15*(texture(breit,q+e.xy).xy+texture(breit,q-e.xy).xy+texture(breit,q+e.yx).xy+texture(breit,q-e.yx).xy);
  float d=w-a.x;float n=front((q.x-.5)*L)-(q.y-.5)*L,ruhe=smoothstep(8.,45.,n)*(1.-.6*smoothstep(72.,78.,s));
  a.x=mix(a.x,3.1,.75*smoothstep(12.,50.,n)*smoothstep(75.,72.,s));   // hinter der Welle liegt das Wasser flach wie ein See
d*=mix(.8,d>0.?.16:.3,ruhe);if(d>0.){float o=mix(3.2,.7,ruhe);d=o*(1.-exp(-d/o));}
  vec2 p=(q-.5)*L;d+=ruhe*(.38*wn((p.y-s*8.)*.075+1.6*wn(p.x*.018+s*.05))+.22*wn((p.y-s*6.5+p.x*.35)*.15+wn(p.x*.05)));return mix(w,max(a.x+d,w-h+min(h,.45)),a.y*smoothstep(.4,2.,h));}`;

const NEIGE = G + LAUF + FLACH + /* glsl */`
uniform sampler2D zeig;out vec4 aus;
vec4 Z(int x,int y){return texelFetch(zeig,clamp(ivec2(gl_FragCoord.xy)+ivec2(x,y),ivec2(0),ivec2(N-1)),0);}
void main(){vec4 c=Z(0,0);float w[9];int k=0;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec4 a=Z(x,y);float o=flach(a.x,a.y,q+vec2(x,y)/float(N));w[k++]=a.y<0.&&c.y>.3?mix(flach(c.x,c.y,q),o,.5):o;}
  vec2 n=vec2(w[2]+2.*w[5]+w[8]-w[0]-2.*w[3]-w[6],w[6]+2.*w[7]+w[8]-w[0]-2.*w[1]-w[2])/(8.*DX);
  float m=(w[0]+w[1]+w[2]+w[3]+w[5]+w[6]+w[7]+w[8])/8.;
  vec2 r=length(c.zw)>.5?normalize(c.zw):vec2(0.,1.);float vor=texture(zeig,q+r*3.2/L).x,zur=texture(zeig,q-r*3.2/L).x;
  zur=.5*zur+.25*(texture(zeig,q+(vec2(r.y,-r.x)*1.2-r*3.2)/L).x+texture(zeig,q-(vec2(r.y,-r.x)*1.2+r*3.2)/L).x);vor=.5*vor+.25*(texture(zeig,q+(vec2(r.y,-r.x)*1.2+r*3.2)/L).x+texture(zeig,q+(r*3.2-vec2(r.y,-r.x)*1.2)/L).x);
  aus=vec4(n,(w[4]-m)/DX,zur-vor);}`;

const SCHAUM = G + LAUF + /* glsl */`
uniform sampler2D zeig,zu,boden,nahe;uniform float dt;out vec4 aus;
void main(){vec4 c=texture(zeig,q);vec2 v=c.zw;vec2 e=vec2(1./float(N),0.);
  vec2 r=q-v*dt/L;vec4 a=texture(zu,r);float nass=texture(zu,q).g;
  vec4 o=texture(zeig,q+e.xy),w=texture(zeig,q-e.xy),u=texture(zeig,q+e.yx),n=texture(zeig,q-e.yx);
  float da=step(.05,c.y);
  vec2 gw=vec2(o.x*step(0.,o.y)-w.x*step(0.,w.y)+(o.y<0.?c.x:0.)-(w.y<0.?c.x:0.),u.x-n.x)/(2.*DX);
  if(min(u.y,n.y)<0.)gw.y=(u.y<0.?c.x-n.x:u.x-c.x)/DX*.5;
  float st=length(gw),div=(o.z-w.z+u.w-n.w)/(2.*DX),rot=(o.w-w.w-u.z+n.z)/(2.*DX);
  vec2 o2=(q-.5)*L;float fleck=smoothstep(-.35,.95,wn(o2.x*.12+1.7*wn(o2.y*.05+s*.12))+.8*wn(o2.y*.065-s*.16+1.5*wn(o2.x*.17+4.))+.35*wn(o2.x*.31+o2.y*.09));   // längliche Flecken von 6 bis 15 m, die langsam wandern: Schaum entsteht und vergeht ungleichmäßig
  float br=.6*smoothstep(.8,1.8,st)*smoothstep(3.,9.,length(v))+smoothstep(3.5,11.,-div)*mix(1.,.25,smoothstep(20.,50.,front((q.x-.5)*L)-(q.y-.5)*L)*step(s,73.))+.12*smoothstep(5.,11.,abs(rot))+.20*fleck*smoothstep(-1.,-1.6,texture(boden,q).x)*smoothstep(30.,3.,front((q.x-.5)*L)-(q.y-.5)*L);
  vec2 p=(q-.5)*L;float d=front(p.x)-p.y;float vorn=smoothstep(6.,.5,d)*(.55+.45*wn(p.x*.6+s*2.)*wn(p.x*.21-s))*step(-1.,d)*step(s,67.5);br=max(br,vorn);
  vec3 nb=texture(nahe,q).rgb;br+=(.13*nb.g*nb.g+.07*nb.b)*fleck*fleck*(1.-smoothstep(72.,75.,s))*smoothstep(.2,.8,c.y);   // an Mauern schäumt es stoßweise, im Stillwasser treibt der Schaum in Inseln
  // Kanten unter Wasser (Schluchtrand, Brückenseiten): die Strömung reißt dort stoßweise auf, der Schaum treibt als Fahne davon
  vec2 kb=vec2(texture(boden,q+e.xy).x-texture(boden,q-e.xy).x,texture(boden,q+e.yx).x-texture(boden,q-e.yx).x);
  float riss=smoothstep(.8,3.,length(kb))*smoothstep(3.,11.,length(v))*(1.-smoothstep(70.,71.5,s))*smoothstep(-.15,.95,wn(o2.x*.24+o2.y*.13+s*.8)+.7*wn(o2.y*.31-o2.x*.10-s*1.1));
  br*=da*mix(1.,.30+.85*fleck,smoothstep(70.5,72.,s));   // beim Ablaufen brechen die Kanten stückweise, nicht als durchgehende Linie
  float duenn=smoothstep(.0,.35,c.y);
  float zaeh=mix(mix(.5,2.6,fleck*fleck),1.,smoothstep(70.,72.,s));   // die Welle lässt Schaumfahnen zurück, die je nach Fleck rasch oder langsam zerfallen
  float f=a.r*exp(-dt/(zaeh*mix(mix(3.2,6.,nb.b),.7+.7*a.b,smoothstep(.15,.6,a.r))))-dt*(.015+.15*(1.-fleck)*(1.-fleck))+(br*2.4+riss*5.)*dt*duenn;f*=da;
  float l=a.b*exp(-dt/1.6)+(br*3.+riss*2.)*dt;l*=da;
  nass=max(nass*exp(-dt/14.),smoothstep(-.02,.05,c.y));
  aus=vec4(clamp(f,0.,1.25),nass,min(l,1.),mix(a.a,min(br,1.5),.35));}`;

// zwei wandernde Koordinaten-Versätze (Meter), abwechselnd auf null gesetzt: so zieht das feine Bild mit der Strömung, ohne sich aufzulösen
const ZUG = G + /* glsl */`
uniform sampler2D zeig,zu;uniform float dt,na,nb;out vec4 aus;
void main(){vec2 v=texture(zeig,q).zw;vec2 r=q-v*dt/L;vec3 e=vec3(1.5/float(N),-1.5/float(N),0.);vec4 a=mix(texture(zu,r),.25*(texture(zu,r+e.xz)+texture(zu,r+e.yz)+texture(zu,r+e.zx)+texture(zu,r+e.zy)),.22);a+=vec4(v,v)*dt;if(na>.5)a.xy=vec2(0.);if(nb>.5)a.zw=vec2(0.);aus=a;}`;

// Gischt: Ort+Leben, Geschwindigkeit+Größe
const TROPFEN = G + /* glsl */`
uniform sampler2D zeig,schaum,ort,tempo;uniform float dt,zeit;uniform vec4 blick;uniform float s;layout(location=0) out vec4 o0;layout(location=1) out vec4 o1;
vec4 h4(vec2 p){vec4 k=fract(p.xyxy*vec4(.1031,.1030,.0973,.1099));k+=dot(k,k.wzxy+33.33);return fract((k.xxyz+k.yzzw)*k.zywx);}
void main(){ivec2 i=ivec2(gl_FragCoord.xy);vec4 P=texelFetch(ort,i,0),W=texelFetch(tempo,i,0);
  if(P.w>0.){W.y-=9.81*dt;W.xyz*=1.-dt*(.35+.5/(.3+W.w));P.xyz+=W.xyz*dt;P.w-=dt;vec2 c=P.xz/L+.5;if(P.y<texture(zeig,c).x-.35&&W.y<0.)P.w=min(P.w,.06);o0=P;o1=W;return;}
  vec4 r=h4(gl_FragCoord.xy+fract(zeit)*vec2(619.,397.)),r2=h4(gl_FragCoord.yx*1.7+fract(zeit*1.37)*vec2(283.,911.));
  vec2 c=(blick.xy+(r.xy*2.-1.)*blick.zw)/L+.5;if(any(lessThan(c,vec2(0.)))||any(greaterThan(c,vec2(1.)))){o0=vec4(0.);o1=vec4(0.);return;}
  vec4 F=texture(schaum,c),Z=texture(zeig,c);
  float z0=mix(.3,.7,smoothstep(67.,71.,s));if(F.a>z0&&length(Z.zw)>5.&&F.a*F.a*.55>r.z&&Z.y>.05){float k=F.a;o0=vec4((c.x-.5)*L,Z.x+.1,(c.y-.5)*L,.5+1.1*r.w);
    o1=vec4(Z.z*(.75+.5*r2.x)+(r2.y-.5)*4.,1.5+6.5*r2.z*r2.z*k,Z.w*(.8+.45*r2.x)+(r2.w-.5)*4.,.16+.4*r.w*r.w);}
  else{o0=vec4(0.);o1=vec4(0.);}}`;

// Höhenbild der Arena wird Wassergrund: Schlucht nicht tiefer als 7 m, Land außerhalb = flacher Meeresgrund, Randfelsen halb so hoch (das Wasser geht zwischen und über ihnen durch)
const GRUND = G + GELAENDE + /* glsl */`
uniform sampler2D roh;out vec4 aus;
void main(){float b=0.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++)b+=max(texture(roh,q+vec2(x,y)*.8/float(N)).x,-9.)*float((2-abs(x))*(2-abs(y)))/16.;vec2 p=(q-.5)*L;float r=max(abs(p.x),abs(p.y));
  if(r>80.){b=b<-4.?-1.5:min(b*.3,p.y<-76.?.35:2.2);b=mix(b,-1.5,smoothstep(94.,100.,r));}
  float hg=hoehe(p),auf=b-hg;if(r<=80.&&auf>.05&&auf<1.6)b=hg+.3*auf;   // niedrige Mauern und Steine flach drücken, die Rampen der Sockel aber nicht: sonst läge das Wasser dort unter dem Boden
  aus=vec4(clamp(b,-7.,14.),0.,0.,1.);}`;

// r = Wand oder Zelle direkt daran, g = Nähe zur Wand (1 an der Mauer, 0 ab etwa 4 m), b = Umgebung der Bauten (bis etwa 12 m: hier drehen sich langsame Wirbel)
const NAHE = G + /* glsl */`
uniform sampler2D boden;out vec4 aus;
float w(ivec2 i){return step(WAND,texelFetch(boden,clamp(i,ivec2(0),ivec2(N-1)),0).x);}
void main(){ivec2 i=ivec2(gl_FragCoord.xy);float r=0.,d=99.,e=99.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++)r=max(r,w(i+ivec2(x,y)));
  for(int y=-8;y<=8;y++)for(int x=-8;x<=8;x++)if(w(i+ivec2(x,y))>.5)d=min(d,length(vec2(x,y)));
  for(int y=-7;y<=7;y++)for(int x=-7;x<=7;x++)if(w(i+ivec2(x,y)*3)>.5)e=min(e,length(vec2(x,y))*3.);
  aus=vec4(r,1.-smoothstep(1.,7.,d),1.-smoothstep(8.,21.,e),1.);}`;

// Stufe wechseln: vier Zellen werden eine
const KLEIN = G + /* glsl */`
uniform sampler2D zu;out vec4 aus;
void main(){ivec2 i=ivec2(gl_FragCoord.xy)*2;aus=.25*(texelFetch(zu,i,0)+texelFetch(zu,i+ivec2(1,0),0)+texelFetch(zu,i+ivec2(0,1),0)+texelFetch(zu,i+ivec2(1,1),0));}`;
// Sparstufe 2: die Welle aus der Formel, danach sinkt der Spiegel ungleichmäßig unter den Boden
const FORMEL = G + LAUF + /* glsl */`
uniform sampler2D boden;out vec4 aus;
void main(){vec2 p=(q-.5)*L;float B=grund(texelFetch(boden,ivec2(gl_FragCoord.xy),0).x);vec2 z=zufluss(p);float ab=smoothstep(71.,72.5,s);
  float w=2.7-3.4*smoothstep(71.5,84.,s)+.5*smoothstep(72.,78.,s)*(wn(p.x*.075+1.8*wn(p.y*.05))+.6*wn(p.y*.09+1.6*wn(p.x*.06+5.)));
  float h=B>WAND?0.:max(mix(z.x,w,ab)-B,0.),v=mix(z.y,-1.2,ab);
  if(B<WAND)h=max(h,clamp(3.3-B,.3,1.5)*smoothstep(3.,16.,front(p.x)-p.y)*(1.-smoothstep(70.5,74.,s)));   // auch die Sockel der Kasernen stehen unter Wasser
  h*=1.-smoothstep(72.,74.5,s)*smoothstep(-1.,-2.,texelFetch(boden,ivec2(gl_FragCoord.xy),0).x);              // die Schlucht läuft zuerst leer
  if(p.y>front(p.x)&&s<71.)h=0.;   // vor der Welle ist auch die Schlucht trocken
  aus=vec4(h,0.,h*v,0.);}`;

function pass(fs, uni) { return new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: V, fragmentShader: fs, uniforms: uni, depthTest: false, depthWrite: false }); }

/** roh: Höhenbild als Textur (R = Meter, u mit x, v mit z), -110..110 m; neuerGrund(textur) nach jeder Änderung */
export function createFluss(renderer, roh, { teilchen = 160 } = {}) {
  const { N, L, TAKT } = FELD, F = THREE.FloatType, H = THREE.HalfFloatType, nah = THREE.NearestFilter, lin = THREE.LinearFilter;
  const ziel = (n, type, filter, count = 1) => new THREE.WebGLRenderTarget(n, n, { type, format: THREE.RGBAFormat, minFilter: filter, magFilter: filter, depthBuffer: false, count, generateMipmaps: false });
  const zB = ziel(N, F, nah), tB = zB.texture, zN = ziel(N, H, lin), tN = zN.texture;
  let A = ziel(N, F, nah), B = ziel(N, F, nah), C = ziel(N, F, nah), S0 = ziel(N * 2, H, lin), S1 = ziel(N * 2, H, lin), D0 = ziel(N, H, lin), D1 = ziel(N, H, lin), P0 = ziel(teilchen, F, nah, 2), P1 = ziel(teilchen, F, nah, 2);
  const zeig = ziel(N, H, lin), breit = ziel(24, H, lin), neige = ziel(N, H, lin), u = v => ({ value: v }), us = u(FELD.START), offen = u(0);
  const masse = { N: u(N), DX: u(+(L / N).toFixed(6)) }, m1 = pass(RECHNEN, { ...masse, zu: u(), vor: u(), halb: u(0), offen, boden: u(tB), dt: u(TAKT / 2), s: us }), m2 = pass(ZEIGEN, { ...masse, s: us, zu: u(), boden: u(tB), nahe: u(tN) }),
    mW = pass(BREIT, { ...masse, zu: u(zeig.texture) }), mN = pass(NEIGE, { ...masse, s: us, breit: u(breit.texture), zeig: u(zeig.texture) }), m3 = pass(SCHAUM, { ...masse, nahe: u(tN), boden: u(tB), zu: u(), zeig: u(zeig.texture), dt: u(TAKT), s: us }), m4 = pass(ZUG, { ...masse, zu: u(), zeig: u(zeig.texture), dt: u(TAKT), na: u(0), nb: u(0) }),
    m5 = pass(TROPFEN, { ...masse, s: us, zeig: u(zeig.texture), schaum: u(), ort: u(), tempo: u(), dt: u(TAKT), zeit: u(0), blick: u(new THREE.Vector4(0, 0, 60, 60)) });
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(9), 3)); geo.setDrawRange(0, 3);
  const dreieck = new THREE.Mesh(geo, m1), sz = new THREE.Scene(), ka = new THREE.Camera(); dreieck.frustumCulled = false; sz.add(dreieck); sz.matrixWorldAutoUpdate = false;
  const mal = (m, t) => { dreieck.material = m; renderer.setRenderTarget(t); renderer.render(sz, ka); };
  const T = 1.2; let takt = -1;
  const uni = { zeig: u(zeig.texture), neige: u(neige.texture), breit: u(breit.texture), schaum: u(), zug: u(), ort: u(), tempo: u(), gewicht: u(0), offen, s: us, boden: u(tB), nahe: u(tN) };
  // kleine Felder für die Sparstufen, erst angelegt, wenn sie gebraucht werden
  let stufe = 0, K = null; const gross = { A, B, C, S0, S1, D0, D1, zeig, neige, zB, zN };
  const satz = k => { ({ A, B, C, S0, S1, D0, D1 } = k); const n = k.A.width; masse.N.value = n; masse.DX.value = +(L / n).toFixed(6); m1.uniforms.dt.value = k === gross ? TAKT / 2 : TAKT;
    for (const m of [m1, m2, m3]) m.uniforms.boden.value = k.zB.texture; for (const m of [m2, m3]) m.uniforms.nahe.value = k.zN.texture; for (const m of [mN, m3, m4, m5]) m.uniforms.zeig.value = k.zeig.texture; uni.zeig.value = k.zeig.texture; uni.neige.value = k.neige.texture; };
  const voll = () => { if (stufe) { stufe = 0; satz(gross); } };
  const mG = pass(GRUND, { ...masse, roh: u() }), mH = pass(NAHE, { ...masse, boden: u(tB) }), mK = pass(KLEIN, { ...masse, zu: u() }), mF = pass(FORMEL, { ...masse, s: us, boden: u() });   // bleibt am Leben, sonst wird der Shader mitten im Spiel neu gebaut
  const neuerGrund = r => { voll(); offen.value = BODEN.offen ? 1 : 0;   // Karten ohne Schlucht: das Wasser versickert überall
    const rt = renderer.getRenderTarget(), ac = renderer.autoClear; renderer.autoClear = false; mG.uniforms.roh.value = r; mal(mG, zB); mal(mH, zN); renderer.autoClear = ac; renderer.setRenderTarget(rt); };
  const zuruecksetzen = () => { const c = new THREE.Color(), a = renderer.getClearAlpha(); renderer.getClearColor(c); renderer.setClearColor(0, 0); for (const t of [A, B, C, S0, S1, D0, D1, P0, P1, zeig, neige, breit]) { renderer.setRenderTarget(t); renderer.clear(true, false, false); } renderer.setClearColor(c, a); takt = 0; };
  /** Sparstufe 1 oder 2 ab jetzt bis zur nächsten Flut; der Stand des Wassers bleibt */
  function sparen(n) {
    if (n <= stufe) return; const rt = renderer.getRenderTarget(), ac = renderer.autoClear; renderer.autoClear = false;
    if (!stufe) {
      const h = N / 2; K ||= { A: ziel(h, F, nah), B: ziel(h, F, nah), C: ziel(h, F, nah), S0: ziel(N, H, lin), S1: ziel(N, H, lin), D0: ziel(h, H, lin), D1: ziel(h, H, lin), zeig: ziel(h, H, lin), neige: ziel(h, H, lin), zB: ziel(h, F, nah), zN: ziel(h, H, lin) };
      const v = { A, S0, D0, zB }; satz(K); for (const k in v) { mK.uniforms.zu.value = v[k].texture; mal(mK, K[k]); } mH.uniforms.boden.value = K.zB.texture; mal(mH, K.zN); mH.uniforms.boden.value = tB; mF.uniforms.boden.value = K.zB.texture;
      m2.uniforms.zu.value = A.texture; mal(m2, zeigt()); mal(mW, breit); mal(mN, neigt());
    }
    stufe = n; renderer.autoClear = ac; renderer.setRenderTarget(rt);
  }
  const zeigt = () => (masse.N.value < N ? K : gross).zeig, neigt = () => (masse.N.value < N ? K : gross).neige;
  /** ein Bild in Sparstufe: n Takte auf einmal */
  function sparschritt(n) {
    const w = Math.round(T / TAKT), von = takt, v = m1.uniforms;
    if (stufe === 1) for (let i = 0; i < n; i++) { us.value = FELD.START + (von + i) * TAKT; v.zu.value = A.texture; v.halb.value = 0; mal(m1, B); us.value += TAKT; v.zu.value = B.texture; v.vor.value = A.texture; v.halb.value = 1; mal(m1, C);[A, C] = [C, A]; }
    takt = von + n; us.value = FELD.START + takt * TAKT; if (stufe === 2) mal(mF, A); const dt = Math.min(n, 15) * TAKT, neu = b => Math.floor((takt - b) / w) !== Math.floor((von - b) / w) ? 1 : 0;
    m2.uniforms.zu.value = A.texture; mal(m2, zeigt()); mal(mW, breit); mal(mN, neigt()); m3.uniforms.dt.value = m4.uniforms.dt.value = m5.uniforms.dt.value = dt;
    m3.uniforms.zu.value = S0.texture; mal(m3, S1);[S0, S1] = [S1, S0]; m4.uniforms.na.value = neu(0); m4.uniforms.nb.value = neu(w / 2); m4.uniforms.zu.value = D0.texture; mal(m4, D1);[D0, D1] = [D1, D0];
    m5.uniforms.schaum.value = S0.texture; m5.uniforms.ort.value = P0.textures[0]; m5.uniforms.tempo.value = P0.textures[1]; m5.uniforms.zeit.value = takt * .618; mal(m5, P1);[P0, P1] = [P1, P0];
    uni.gewicht.value = Math.abs(((takt % w) / w) * 2 - 1); m3.uniforms.dt.value = m4.uniforms.dt.value = m5.uniforms.dt.value = TAKT;
  }
  function schritt() {
    const alt = us.value; us.value = FELD.START + takt * TAKT;
    for (let k = 0; k < 2; k++) { const v = m1.uniforms; v.zu.value = A.texture; v.halb.value = 0; mal(m1, B); us.value += TAKT / 2; v.zu.value = B.texture; v.vor.value = A.texture; v.halb.value = 1; mal(m1, C);[A, C] = [C, A]; }
    takt++; us.value = FELD.START + takt * TAKT;
    m2.uniforms.zu.value = A.texture; mal(m2, zeig); mal(mW, breit); mal(mN, neige);
    m3.uniforms.zu.value = S0.texture; mal(m3, S1);[S0, S1] = [S1, S0];
    const n = Math.round(T / TAKT); m4.uniforms.na.value = takt % n === 0 ? 1 : 0; m4.uniforms.nb.value = takt % n === n / 2 ? 1 : 0;
    m4.uniforms.zu.value = D0.texture; mal(m4, D1);[D0, D1] = [D1, D0];
    m5.uniforms.schaum.value = S0.texture; m5.uniforms.ort.value = P0.textures[0]; m5.uniforms.tempo.value = P0.textures[1]; m5.uniforms.zeit.value = takt * .618; mal(m5, P1);[P0, P1] = [P1, P0];
    uni.gewicht.value = Math.abs(((takt % n) / n) * 2 - 1);                // Gewicht von Satz B: 1 wenn A gerade neu ist
  }
  return {
    uni, neuerGrund, stoffe: [m1, m2, mW, mN, m3, m4, m5, mG, mH, mK, mF], blick: m5.uniforms.blick.value, get takt() { return takt; }, get stufe() { return stufe; }, sparen,
    /** bringt die Rechnung auf Sekunde s; höchstens max Takte je Aufruf. Gibt true, wenn sie dort ist. */
    bis(s, max = 1e9) {
      const soll = Math.floor((s - FELD.START) / TAKT); if (takt < 0 || soll < takt - 6) { voll(); zuruecksetzen(); }
      const rt = renderer.getRenderTarget(), ac = renderer.autoClear; renderer.autoClear = false; let n = 0; if (stufe) { if (takt < soll) sparschritt(stufe === 2 ? soll - takt : Math.min(max, soll - takt)); } else while (takt < soll && n++ < max) schritt(); renderer.autoClear = ac; renderer.setRenderTarget(rt);
      uni.schaum.value = S0.texture; uni.zug.value = D0.texture; uni.ort.value = P0.textures[0]; uni.tempo.value = P0.textures[1]; return takt >= soll;
    },
    stand() { return [A, S0, D0, P0].flatMap(t => t.textures.map((x, i) => { const w = t.width, a = x.type === H ? new Uint16Array(w * w * 4) : new Float32Array(w * w * 4); renderer.readRenderTargetPixels(t, 0, 0, w, w, a, undefined, i); return a; })).concat(takt); },
    laden(a) { const k = [A, S0, D0, P0].flatMap(t => t.textures.map((x, i) => [t, x, i])), m = pass('precision highp float;uniform sampler2D t;layout(location=0) out vec4 o;layout(location=1) out vec4 o2;uniform sampler2D t2;void main(){ivec2 i=ivec2(gl_FragCoord.xy);o=texelFetch(t,i,0);o2=texelFetch(t2,i,0);}', { t: u(), t2: u() }), m0 = pass('precision highp float;uniform sampler2D t;out vec4 o;void main(){o=texelFetch(t,ivec2(gl_FragCoord.xy),0);}', { t: m.uniforms.t });
      const tx = k.map(([t, x], i) => { const d = new THREE.DataTexture(a[i], t.width, t.width, THREE.RGBAFormat, x.type); d.minFilter = d.magFilter = nah; d.needsUpdate = true; return d; });
      k.forEach(([t, x, i], j) => { if (i) return; m.uniforms.t.value = tx[j]; m.uniforms.t2.value = tx[j + 1]; mal(t.textures.length > 1 ? m : m0, t); }); takt = a.at(-1); us.value = FELD.START + takt * TAKT; m2.uniforms.zu.value = A.texture; mal(m2, zeig); mal(mW, breit); mal(mN, neige); for (const d of tx) d.dispose(); m.dispose(); m0.dispose(); const n = Math.round(T / TAKT); uni.gewicht.value = Math.abs(((takt % n) / n) * 2 - 1); },
    lesen() { const a = new Float32Array(N * N * 4); renderer.readRenderTargetPixels(A, 0, 0, N, N, a); return a; },
    /** alle Felder dieser Rechnung, solange keine Flut läuft, aus dem Grafikspeicher nehmen (etwa 28 MB). three legt sie beim nächsten Zeichnen neu an */
    get felder() { return [...new Set([...Object.values(gross), A, B, C, S0, S1, D0, D1, P0, P1, breit])]; },
    ruhen() { voll(); for (const t of [...this.felder, ...Object.values(K || {})]) t.dispose(); takt = -1; },
    dispose() { voll(); if (K) for (const t of Object.values(K)) t.dispose(); for (const t of [A, B, C, S0, S1, D0, D1, P0, P1, zeig, neige, breit]) t.dispose(); zB.dispose(); zN.dispose(); geo.dispose(); for (const m of [mG, mH, mK, mF, m1, m2, mW, mN, m3, m4, m5]) m.dispose(); },
  };
}
