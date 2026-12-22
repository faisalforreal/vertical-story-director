// Staring Contest. Right-handed stage, +Y up, +Z toward the house.
#include <cmath>
#include <algorithm>
#include <cstdio>
#include <vector>
#include <array>
#include <cstdlib>
#include <fcntl.h>
#include <io.h>
using namespace std;
const double pi=3.14159265;
double sat(double x){return clamp(x,0.,1.);}
double ease(double x){x=sat(x);return x*x*(3-2*x);}
double rnd(int i){unsigned n=i*2654435761u;n=(n^(n>>16))*2246822519u;return ((n^(n>>13))%65536)/65536.;}
struct V{
 double x=0,y=0,z=0;
 V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}
 V operator*(double k)const{return{x*k,y*k,z*k};}
 V operator*(V b)const{return{x*b.x,y*b.y,z*b.z};}
 double dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V cross(V b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 double sq()const{return dot(*this);}
 double len()const{return sqrt(sq());}
 V unit()const{return *this*(1/max(1e-8,len()));}
};
V mix(V a,V b,double u){return a+(b-a)*u;}
V color(int hex){return {hex>>16,(hex>>8)&255,hex&255};}
const V X{1},Y{0,1},Z{0,0,1},one{1,1,1};
struct M{
 V p={},x=X,y=Y,z=Z;
 V vec(V a)const{return x*a.x+y*a.y+z*a.z;}
 V operator()(V a)const{return p+vec(a);}
 M at(V a)const{return{(*this)(a),x,y,z};}
 M yaw(double a)const{return{p,x*cos(a)-z*sin(a),y,z*cos(a)+x*sin(a)};}
 M tilt(double a)const{return{p,x,y*cos(a)+z*sin(a),z*cos(a)-y*sin(a)};}
 M roll(double a)const{return{p,x*cos(a)+y*sin(a),y*cos(a)-x*sin(a),z};}
 M scale(double a)const{return{p,x*a,y*a,z*a};}
};
struct P{V q,c;};
struct Pixel{float r,g,b,d;};
const int ink=0x210f24,blue=0x273259,gold=0xffb749,amber=0xff8c22,cream=0xffebbb,ice=0x42faff,red=0xc11843,steel=0x576991;
double lip[900][3];
struct Scene{
 int f,W,H;double t,L,focus,flare,power,kneel,skid;
 V eye,right,up,fw,orb,hit,source;
 vector<Pixel> buf;
 vector<unsigned char> out;
 vector<pair<V,double>> contacts;
 double E(double a,double b){return ease((f-a)/(b-a));}
 double pulse(double a,double b,double c){return E(a,b)*(1-E(b,c));}
 void camera(V p,double yaw,double pitch,double d,double lens,double bank=0){
  V r{cos(yaw),0,-sin(yaw)},m{sin(yaw)*cos(pitch),sin(pitch),cos(yaw)*cos(pitch)};
  eye=p+m*d;fw=m*(-1);V v=m.cross(r);right=r*cos(bank)+v*sin(bank);up=v*cos(bank)-r*sin(bank);focus=d;L=W*lens;
 }
 V proj(V p){
  V d=p-eye;double z=d.dot(fw),s=L/max(.01,z);return{W*.5+s*d.dot(right),H*.5-s*d.dot(up),z};
 }
 V shade(V p,V n,V c,double metal){
  if(metal<0)return c*(-metal);
  V view=(eye-p).unit();
  double a=sat(.48+n.dot({-.42,.64,.56})*.57),b=sat(n.dot({.69,.46,-.63})),r=sat(1-abs(n.dot(view)));r*=r;
  V val=c*(V{.46,.44,.66}+V{.63,.47,.31}*a)+V{8,5,12};
  double spec=sat(n.dot((view+V{-.56,.64,.48}).unit()));spec*=spec;spec*=spec;spec*=spec;
  val=val+V{255,120,36}*(b*b*(.28+.55*r+metal*.56))+V{57,111,167}*(r*.57)+V{255,230,184}*(spec*spec*(metal+.057));
  if(metal>.1)val=val+V{62,112,142}*(metal*sat(n.y*4+.3)*(.35+r));
  if(flare>0){V v=orb-p;val=val+V{255,114,17}*(flare*( .075+.536*sat(n.dot(v.unit())))/(.38+v.sq()));}
  if(power>0){V v=source-p;val=val+V{26,201,255}*(power*(.073+.37*r+.41*sat(n.dot(v.unit())))/(.58+.45*v.sq()));}
  double fog=sat(((p-eye).dot(fw)-focus-.75)*.067);
  return mix(val,{77,69,126},fog*.84);
 }
 void tri(P a,P b,P c){
  auto [x,y,z]=a.q;auto [i,j,k]=b.q;auto [u,v,w]=c.q;
  if(min({z,k,w})<.035)return;
  int l=max(0,int(ceil(min({x,i,u})))),r=min(W-1,int(max({x,i,u}))),h=max(0,int(ceil(min({y,j,v})))),m=min(H-1,int(max({y,j,v})));
  if(l>r||h>m)return;
  double den=(j-v)*(x-u)+(u-i)*(y-v);if(abs(den)<.0001)return;
  double A=(j-v)/den,B=(v-y)/den,C=(u-i)/den,D=(x-u)/den;
  for(int yy=h;yy<=m;yy++){
   double s=A*(l-u)+C*(yy-v),q=B*(l-u)+D*(yy-v);Pixel *px=&buf[yy*W+l];
   for(int xx=l;xx<=r;xx++,s+=A,q+=B,px++){
    double g=1-s-q;if(min({s,q,g})<-.000001)continue;
    float depth=1/(s/z+q/k+g/w);if(depth>=px->d)continue;
    V col=a.c*s+b.c*q+c.c*g;*px={col.x,col.y,col.z,depth};
   }
  }
 }
 void quad(P a,P b,P c,P d){tri(a,b,c);tri(a,c,d);}
 void flat(V a,V b,V c,V d,int col,double lum=1){V q=color(col)*lum;quad({proj(a),q},{proj(b),q},{proj(c),q},{proj(d),q});}
 // A bevelled cuboid is swept around a rounded rectangle. Radius is a fraction of the half extents.
 void box(M m,V p,V size,int col,double rad=.22,double metal=0,int N=0){
  if(!W)return;m=m.at(p);V q=proj(m.p);double bound=size.len()*m.x.len()*.5;
  if(q.z+bound<.04)return;
  if(q.z>bound&&(abs(q.x-W*.5)>(W*.5+bound*(L+W*.5)/q.z)||abs(q.y-H*.5)>(H*.5+bound*(L+H*.5)/q.z)))return;
  double scr=L*bound/max(.1,q.z);
  int n=N?N:(rad<.05?1:scr<25?1:scr<75?2:scr<155?3:5);
  if(rad>.95&&N==0)n=max(n,3);int ny=rad<.05?1:n;
  V half=size*.5,c=color(col),e=half*rad;
  if(rad<.70){double mn=min({half.x,half.y,half.z});e={min(e.x,mn*.96),min(e.y,mn*.96),min(e.z,mn*.96)};}
  V core=half-e;
  P a[100],b[100];
  for(int j=0;j<=2*ny+1;j++){
   int side=j<=ny?-1:1;double lat=(j<=ny?j-ny:j-ny-1)*pi/(2*ny);
   double sl=sin(lat),cl=cos(lat);int h=0;
   for(int k=0;k<4;k++)for(int l=0;l<=n;l++){
    double angle=(k+l/double(n))*pi*.5;
    V normal{cl*cos(angle),sl,cl*sin(angle)};
    V pt=m(core*V{k==0||k==3?1.:-1.,double(side),k<2?1.:-1.}+e*normal);
    V nm=m.vec({normal.x/e.x,normal.y/e.y,normal.z/e.z}).unit();
    b[h++]={proj(pt),shade(pt,nm,c,metal)};
   }
   for(int l=0;l<h;l++){
    int next=(l+1)%h;
    if(j)quad(a[l],b[l],b[next],a[next]);
    if((j==0||j==2*ny+1)&&l>0)tri(b[0],b[l],b[next]);
   }
   copy(b,b+h,a);
  }
 }
 void ball(M m,V p,V size,int c,double met=0,int n=0){box(m,p,size,c,1,met,n);}
 void link(M m,V a,V b,double w,int c,double met=0,double depth=0,double rad=.52){
  V y=(b-a).unit(),x=y.cross(abs(y.z)<.96?Z:X).unit(),z=x.cross(y);
  M u{m((a+b)*.5),m.vec(x),m.vec(y),m.vec(z)};
  if((a-b).len()>.0001)box(u,{}, {w,(a-b).len()+w*.35,depth?depth:w},c,rad,met);
 }
 void line(M m,V a,V b,double w,int c,double lum=1){
  V d=(b-a).unit(),x={-d.y,d.x,0};x=x.unit()*w*.5;
  flat(m(a-x),m(a+x),m(b+x),m(b-x),c,lum);
 }
 void arc(M m,V a,V b,V c,double w,int col,double lum=1){
  V prev=a;
  for(int j=1;j<=16;j++){double h=j/16.;V u=mix(mix(a,b,h),mix(b,c,h),h);V delta=(u-prev)*.081;line(m,prev-delta,u+delta,w*(.35+.72*sin(h*pi)),col,lum);prev=u;}
 }
 void star(M m,V p,double r,int c,double lum=1.6,int n=4){
  for(int j=0;j<2*n;j++){
   auto vertex=[&](int i){double u=i*pi/n;return proj(m(p+V{cos(u),sin(u),0}*(r*(i%2?.23:1))));};
   V q=color(c)*lum;tri({proj(m(p)),q},{vertex(j),q},{vertex(j+1),q});
  }
 }

 void face(M m,bool toby,bool vill=false){
  int skin=toby?0xc3744d:0xffb475,hair=toby?0x532339:0x211932;
  double talk=vill?0:lip[f][toby?0:1],worry=toby?.011*sin(2.65*f):0;
  box(m,{},{.86,.755,.69},skin,.37,0,7);
  for(int i:{-1,1}){
   ball(m,{i*.425,-.054,.006},{.135,.19,.12},skin);
   ball(m,{i*.438,-.056,.057},{.066,.096,.026},0xc46245);
   ball(m,{i*.238,-.111,.339},{.123,.047,.017},toby?0xae493f:0xf28a61);
   for(int j=-1;j<=1;j++)ball(m,{i*(.223+j*.028),-.098+(j==0?.014:0),.352},{.014,.013,.004},0x823b31,-.94);
   M e=m.at({i*.163,.01,.352});
   double blink=1-E(747,753)+E(761,768);
   double fire=(f>=522)*(1-E(735,747));
   double open=toby?1:(f<522?0:(.38+.62*fire)*blink);
   double br=toby?.148+worry+i*.018:.081+.014*i+.042*pulse(358,369,390)+.065*fire;
   arc(e,{-.105,br+(toby?i*.047:-i*.024),.008},{.01,br+.036,.008},{.104,br+(toby?-i*.047:i*.017),.008},.041,hair);
   if(open<.08){
    arc(e,{-.101,.002,.003},{0,-.057,.004},{.108,.009,.003},.029,ink);
    line(e,{i*.075,-.006,.005},{i*.118,.022,.005},.011,ink);
   }else if(toby){
    double h=.245+worry;
    ball(e,{0,0,.002},{.273,h+.021,.029},ink,-1,7);
    ball(e,{0,0,.01},{.255,h,.027},0xfff9e8,-1,7);
    V p{.025+.008*sin(2.2*f)+.03*E(117,132)-.052*E(796,807)+.039*E(814,826),.022+worry-.078*E(800,814)+.063*E(837,856),.031};
    ball(e,p,{.063,.079,.014},ink,-1);
    ball(e,p+V{-.01,.016,.009},{.021,.022,.008},cream,-1.3);
    arc(e,{-.109,-.088+worry,.036},{0,-.18+worry,.036},{.108,-.088+worry,.036},.012,0x6c2b38);
    if(f>735||f>120&&f<225){
     arc(e,{-.092,-.078,.037},{0,-.142,.037},{.092,-.078,.037},.023,0x78e8ff);
     ball(e,{i*.081,-.112-.04*E(802,832),.041},{.041,.06,.02},0x9ffaff,-1.12);
    }
   }else{
    double h=.223*open;
    box(e,{}, {.25,h+.028,.022},ink,.79,-1,7);
    box(e,{0,0,.013},{.237,h,.018},fire>.5?0x073760:0xfff3db,.79,-1,7);
    M iris=e.at({.021,0,.027});
    ball(iris,{},{.132,h,.016},0x224153,-1);
    ball(iris,{.005,0,.008},{.082,h,.016},ink,-1);
    ball(iris,{-.019,h*.21,.016},{.022,.023,.005},cream,-1.25);
    if(fire>0){
     ball(iris,{0,0,.02},{.198*fire,.198*fire,.012},ice,-1.56,8);
     ball(iris,{0,0,.027},{.151*fire,.151*fire,.012},0x024e71,-1,8);
     star(iris.roll(i*f*.047),{0,0,.037},.147*fire,gold,1.61,8);
     star(iris.roll(pi*.25),{0,0,.039},.096*fire,cream,2.35);
    }
   }
  }
  if(toby){
   double u=.107-.29*E(92,145)+.19*E(780,805)-.173*E(805,878);
   ball(m,{-.298,u,.349},{.046,.08,.023},0x81dcff,-1);
   ball(m,{-.301,u+.011,.362},{.014,.024,.006},cream,-1.4);
  }
  M lips=m.at({0,-.174,.35}).roll(toby?-.065:.07);
  if(talk>.09||(toby&&!(f>=88&&f<193||f>=840))){
   double h=.02+.116*talk+(toby?.024:0),w=.215-.07*talk;
   box(lips,{}, {w,h,.018},ink,.97,-1,6);
   if(talk>.38||toby)box(lips,{0,h*.26,.013},{w*.76,h*.24,.008},cream,.65,-1);
   if(talk>.57)ball(lips,{0,-h*.26,.014},{w*.59,h*.31,.007},0xf76969,-1);
  }else if(toby)arc(lips,{-.103,-.025,0},{0,.049,.004},{.103,-.025,.003},.024,ink); else arc(lips,{-.101,.009,0},{-.012,f<493?-.063:-.008,.004},{.113,f<493?.033:.004,.003},.023,ink);
  // Locks under the baker's toque, or a swept indigo fringe with a copper clasp
  box(m,{0,.265,-.039},{.923,.372,.796},hair,.46);
  for(int i:{-1,1}){
   box(m.roll(-i*.12),{i*.399,.161,.14},{.107,.35,.362},hair,.69);
   if(!toby)ball(m,{i*.432,-.147,.071},{.051,.077,.04},gold,.62);
  }
  if(vill){
   box(m,{0,.317,-.012},{.971,.313,.88},0x734596,.69);box(m,{0,.237,0},{.989,.114,.878},gold,.51);
   for(int j=-2;j<=2;j++)ball(m,{.119*j,-.297+.024*abs(j),.29},{.178,.32,.18},0xffecd6);
  }else if(toby){
   for(int j=0;j<6;j++)ball(m,{-.342+.139*j,.275+.022*cos(j*2),.316},{.183,.139,.128},hair);
   M hat=m.at({0,.37,0}).roll(-.084);
   box(hat,{}, {.93,.198,.823},0xfff6df,.37);
   box(hat,{0,-.062,0},{.934,.029,.831},0xf7af41);
   for(int j=-1;j<=1;j++)ball(hat,{j*.305,.179-.04*abs(j),0},{.555,.405,.83},0xfff9e6);
   box(hat.roll(.785),{0,0,.423},{.106,.106,.027},red);
   star(hat,{0,0,.44},.056,cream);
  }else{
   for(int j=0;j<6;j++){
    M lock=m.at({-.37+.138*j,.329+.033*cos(j*.91),.331}).roll(-.38+j*.16);
    ball(lock,{}, {.233,.321+.068*sin(j*4),.168},j%2?0x302345:hair);
    arc(lock,{-.072,-.066,.078},{-.093,.026,.085},{-.014,.13,.057},.012,0x5b4066);
   }
   box(m.at({-.299,.246,.432}).roll(-.57),{}, {.036,.18,.034},gold,.45,.46);
   ball(m.at({.105,.434,.02}).roll(-.94),{}, {.12,.318,.11},hair);
  }
 }
 void hand(M m,int skin,bool point=false,bool armor=false){
  box(m,{}, {.189,.198,.158},skin,.6,armor?.51:0);
  for(int j=-1;j<=1;j++){
   double h=point&&j==1?.124:0;
   box(m,{j*.056,-.066-h*.5,.059},{.056,.113+h,.087},skin,.72,armor?.42:0);
  }
  ball(m,{-.078,.008,.063},{.093,.129,.084},skin);
  if(armor)box(m,{0,.048,.089},{.196,.039,.023},gold,.35,.48);
 }
 void hero(M root,bool T,bool vill=false){
  int cloth=vill?0x6c499a:T?0xc05429:0x107171,skin=T?0xc3744d:0xffb475;
  double alarm=T?E(436,450)*(1-E(626,688)):0,point=T?E(795,805):0;
  double shrug=T?0:pulse(356,369,388), wind=E(538,572)*(1-E(605,661));
  double breathe=.013*sin(t*4+(T?1:0)),jerk=T?.009*sin(f*1.8):0;
  double plea=pulse(95,128,193),flinch=pulse(243,248,281),brace=pulse(455,491,552),nod=pulse(492,504,521);
  double lean=(T?.125*plea-.13*flinch:-.075*brace+.052*nod)+(T?.063+.14*alarm-.18*point:-.095+.095*E(409,446));
  M body=root.at({T?0:-.024,.603+breathe+jerk-.065*flinch-.038*brace,0}).roll(lean).tilt(T?.12-.2*alarm:-.038);
  for(int i:{-1,1}){
   V ankle{i*.167,.127,.041*i};
   if(vill)ankle=ankle+V{0,.14*max(0.,i*sin(9*t)),.21*i*cos(9*t)};
   link(root,{i*.145,.65,0},ankle,.256,blue);
   M shoe=root.at(ankle).yaw(i*.154);
   if(!W&&!vill)record(T?1:2,i,shoe({0,-.1265,.04}));
   box(shoe,{0,0,.039},{.295,.218,.398},0x482334,.42);
   box(shoe,{0,-.095,.04},{.302,.063,.409},ink);
   box(shoe,{0,.091,.003},{.277,.08,.316},0x9f5137);
  }
  box(body,{0,.302,0},{.676,.729,.471},cloth,.31);
  box(body,{0,.07,0},{.69,.12,.485},0x4b2030);
  box(body,{0,.065,.25},{.163,.113,.039},gold,.21,.5);
  if(vill){box(body,{0,.521,.246},{.641,.193,.123},0xd19051);}
  else if(T){
   box(body,{0,.265,.244},{.524,.66,.048},cream);
   for(int i:{-1,1})box(body.roll(-i*.084),{i*.169,.527,.228},{.066,.266,.102},cream);
   for(int j=-1;j<=1;j++)ball(body.at({j*.061,.335+.029*(j==0),.276}).roll(-j*.55),{}, {.058,.15,.025},0xe48423);
  }else{
   for(int i:{-1,1})box(body.at({i*.144,.39,.24}).roll(i*.41),{}, {.043,.514,.022},0xe59b31);
   for(int j=0;j<3;j++)ball(body,{0,.23+j*.092,.254},{.052,.052,.021},gold,.42);
   V prev={-.29,.612,-.174};
   for(int j=1;j<=10;j++){
    double u=j*.1;V p={-.29-u*(.49+.72*wind),.612+u*(.142*sin(t*4-u*5)-.36+.72*wind),-.082-u*.11};
    link(body,prev,p,.153,j==9?gold:0xf03639,0,.053,.22);prev=p;
   }
   box(body,{0,.636,0},{.819,.256,.67},red,.61);
   box(body.roll(-.098),{0,.656,.047},{.823,.153,.673},0xf53b33,.63);
   box(body.at({.218,.627,.381}).roll(.785),{}, {.124,.124,.043},gold,.29,.52);
   star(body,{.218,.627,.411},.069,cream);
  }
  double turn=T?.24*E(112,140)-.27*point:.132*E(155,188)-.19*E(776,801);
  M head=body.at({0,1.004+.02*shrug,0}).yaw(turn).roll((T?-.06+.09*point:.09*shrug-.08*E(753,777))+jerk).tilt((T?-.13-.24*alarm+.26*point-.193*E(832,856):-.052-.174*E(444,492)+.175*nod+.138*flinch+.245*E(659,749))+.033*sin(t*5)+.045*lip[f][T?0:1]);
  face(head,T,vill);
  if(!T)source=head({0,0,.43});
  for(int i:{-1,1}){
   V sh={i*.339,.51+(T?.077:.122*shrug*(i==1)),0};
   V el={i*(T?.464:.435),.235+.19*shrug,T?.181:-.153};
   V palm={i*.189,.087,-.313};
   if(T){
    palm={i*.259,.436+.038*sin(t*15+i)+jerk,.396};
    if(i==1){
     el=mix(el,{.611,.835,.31},alarm);
     palm=mix(palm,{.116,1.157,.558},alarm);
     el=mix(el,{.52,.321,.162},point);
     palm=mix(palm,{.714,.068,.407},point);
    }
    if(!vill){
     double reach=i==1?plea:pulse(89,117,150);
     el=mix(el,{i*.49,.574,.23},reach);
     palm=mix(palm,{i*.36,.875,.482},reach);
     el=mix(el,{i*.48,.531,.22},flinch);
     palm=mix(palm,{i*.43,.956,.345},flinch);
    }
    if(vill){el.y=.56;palm={i*.71,.704,.12};}
   }else if(i==1){
    el={.507,.258+shrug*.17,.089};palm={.442,.435+.108*shrug+.027*cos(5*t),.37};
    palm=mix(palm,{.482,.077,.218},.86*brace+.71*E(757,794));
    M bun=body.at(palm+Y*.117).roll(.365);
    ball(bun,{}, {.341,.195,.238},0xe77425);
    for(int j=-1;j<=1;j++)ball(bun.at({j*.076,.043,.087}).roll(-.324),{}, {.04,.114,.045},cream);
   }
   link(body,sh,el,.235,cloth);
   ball(body,sh,{.245,.253,.26},cloth);
   link(body,el,palm,.184,T?cream:cloth);
   link(body,mix(el,palm,.58),mix(el,palm,.78),.209,T?0xe88528:gold);
   hand(body.at(palm).roll(T?(i==1?.75*alarm+.46*point:-.32):.12),skin,point>.3&&i==1);
  }
 }

 void knight(M root,bool boss,int id=0){
  double h=boss?kneel:0,flinch=E(565+id,575+id)*(1-E(620+id,680+id));
  double defend=boss?E(562,574)*(1-E(661,690)):flinch;
  double command=boss?E(282,303)*(1-E(420,443)):0;
  double cast=boss?E(421,462)*(1-E(555,572)):0,slam=boss?pulse(421,432,437):0;
  double step=boss?pulse(225,239,246):0,bounce=boss?pulse(244,248,265):0;
  int armor=boss?0x222140:0x274063,trim=boss?gold:0xa1bada;
  double recoil=pulse(563,577,594)+.62*pulse(591,601,615);
  M body=root.at({.082*step,.612-.353*h-.077*bounce+.013*sin(t*4+id)-.067*flinch,0}).tilt(.11+.23*cast+.21*h-.38*recoil-.31*flinch).roll(-.078*command+.124*defend+.034*sin(t*3+id));
  for(int i:{-1,1}){
   V a={i*.193,.133,i*.103};
   if(boss){
    if(i==1)a=a+V{0,.378*step,.09*step};
    if(i<0)a=a+V{0,.136*pulse(568,580,592),-.23*h};
    else a.y+=.142*pulse(593,604,616);
    // Two staggered steps on the backward skid
    a.z+=i*.12*(pulse(567,588,607)-pulse(594,610,628));
   }else {a.y+=i==1?.132*flinch:0;if(id==7)a=a+V{0,.152*max(0.,i*sin(9*t)),.214*i*cos(9*t)};}
   V k=mix({i*.18,.599-.32*h,0},a,.5)+Z*.05;
   if(boss)k=mix(k,i==1?V{.192,.405,.258}:V{-.193,.123,.074},h);
   link(root,{i*.176,.645-.35*h,0},k,.258,armor);
   link(root,k,a,.23,steel,.44);
   box(root,k,{.279,.236,.296},armor,.42,.49);
   box(root,k+Z*.142,{.236,.047,.032},trim,.25,.5);
   M boot=root.at(a).yaw(i*.145).tilt(-.18*step);
   if(!W&&id!=7)record(boss?3:id+4,i,boot({0,-.133,.07}));
   box(boot,{0,0,.068},{.316,.206,.485},armor,.43,.68);
   box(boot,{0,-.099,.07},{.332,.068,.498},0x130f28);
   box(boot,{0,-.051,.07},{.333,.031,.497},trim,.25,.61);
   box(boot,{0,.021,.199},{.325,.141,.253},steel,.36,.75);
   for(int j=0;j<3;j++)box(boot,{0,.116+j*.065,.029-j*.021},{.294,.076,.335},j==2?trim:armor,.29,.56);
  }
  if(boss){
   for(int j=-4;j<=4;j++){
    V prev{.095*j,.652,-.203};
    for(int k=1;k<=7;k++){
     double u=k/7.,w=defend*(1-.49*h);
     V p={j*(.095+.027*u)+.033*sin(t*6+j+k),.652-u*(1.11-.49*h)+u*w*(1.18+.23*sin(t*14-u*6+j*.49)), -.231-u*(.47+.079*cos(j*3+t*4)+w*.86)};
     p.y=max(p.y,-.47+.335*h);
     link(body,prev,p,.19,k==7?gold:(j%2?0xac113e:red),0,.074,.28);prev=p;
    }
   }
  }
  box(body,{0,.348,0},{.803,.689,.518},armor,.32,.56);
  box(body,{0,.149,0},{.777,.13,.545},0x441a30);
  box(body,{0,.146,.288},{.204,.123,.045},trim,.24,.6);
  for(int i:{-1,1}){
   box(body.at({i*.193,.469,.269}).roll(i*.48),{},{.429,.22,.096},steel,.28,.61);
   box(body.at({i*.198,.398,.323}).roll(i*.48),{},{.45,.039,.029},trim,.25,.52);
  }
  box(body.at({0,.456,.35}).roll(.785),{}, {.162,.162,.063},trim,.22,.53);
  box(body.at({0,.456,.395}).roll(.785),{}, {.107,.107,.036},boss?red:ice,.2,-1.35);
  box(body,{0,.684,0},{.729,.183,.602},boss?red:blue,.42);
  M helm=body.at({0,.984,.05}).roll(.257*h+.048*sin(t*5)-.129*cast).tilt(.09+.044*sin(6*t)+.09*lip[f][2]-.26*h).yaw(-.159*command+.216*h);
  if(boss)hit=helm({0,0,.363});
  box(helm,{},{.743,.681,.642},armor,.41,.57);
  box(helm,{0,.081,0},{.789,.358,.657},steel,.47,.61);
  box(helm,{0,.017,.27},{.717,.245,.184},0x110b22,.57,-1);
  double flick=(1-.97*(pulse(668,671,674)+pulse(679,681,684)+pulse(689,691,694)+pulse(710,713,717)));
  for(int i:{-1,1}){
   M lid=helm.at({i*.153,.022,.366}).roll(i*(.241-.372*h));
   double size=(boss?flick:1)*(.052+.054*h+.023*lip[f][2]);
   box(lid,{}, {.241,size,.019},boss?amber:ice,.62,-1.67);
   box(lid,{0,0,.013},{.184,size*.49,.011},cream,.71,-1.9);
   box(lid,{0,.09,-.008},{.348,.072,.076},trim,.2,.66);
   box(helm.at({i*.161,-.188,.316}).roll(i*.186),{}, {.333,.244,.097},steel,.32,.5);
   for(int j=0;j<3;j++)box(helm.at({i*(.077+j*.068),-.186+j*.009,.371}).roll(-i*.053),{},{.026,.159-j*.022,.017},ink,.48,-1);
   box(helm,{i*.37,-.01,.014},{.102,.34,.294},trim,.36,.53);
   if(boss){
    V prev={i*.308,.134,.016};
    for(int j=1;j<=8;j++){
     double u=j/8.;V p={i*(.308+.276*sin(u*1.87)),.134+.435*u*u,.016+.11*u};
     link(helm,prev,p,.197*(1-u)+.031,j<3||j>6?gold:0xfbdd99,.33);prev=p;
    }
   }
  }
  box(helm,{0,.005,.389},{.065,.487,.054},trim,.23,.65);
  box(helm.at({0,.218,.347}).roll(.785),{},{.158,.158,.054},trim,.25,.57);
  box(helm.at({0,.218,.389}).roll(.785),{},{.092,.092,.032},boss?0xf32332:ice,.33,-1.35);
  if(!boss)ball(helm,{0,.369,-.069},{.139,.251,.36},red);
  for(int i:{-1,1}){
   V sh={i*.425,.542,0},el={i*.538,.234,.14},p={i*.54,.039,.273};
   if(i==1){
    el=mix(el,{.41,.471,.419},command);p=mix(p,{.102,.383,.649},command);
    el=mix(el,{.57,.231,.477},cast);p=mix(p,{.302,.121,.732},cast);
   }else{
    el={-.593,.267,.074};p={-.591,.39+slam*.344,.382};
   }
   p=mix(p,{i*.243,.981+i*.062,.522},defend);
   el=mix(el,{i*.622,.659,.421},defend);
   if(i==1)p=mix(p,{.48,-.129,.431},h*(1-defend));
   link(body,sh,el,.286,armor,.46);
   link(body,el,p,.266,steel,.61);
   link(body,mix(el,p,.31),mix(el,p,.47),.303,trim,.71);
   M plate=body.at(sh).roll(-i*(.189-.44*defend));
   box(plate,{}, {.403,.398,.545},armor,.42,.65);
   box(plate,{0,-.107,0},{.42,.065,.561},trim,.35,.58);
   for(int j=-1;j<=1;j++)ball(plate,{j*.12,.031,.266},{.043,.043,.036},trim,.56);
   M glove=body.at(p).roll(i*.32*defend).roll(-.413*command).tilt(-command*.69);
   hand(glove.scale(1.49),steel,i==1&&command>.55,true);
   if(i<0&&(boss?f<565:true)){
    M pole=body.at(p).roll(boss?0:.69*defend);double top=1.14;
    link(pole,{0,-.91,0},{0,top,0},.058,0x462339);
    for(double y:{-.86,.24,.841,1.04})box(pole,{0,y,0},{.083,.096,.083},trim,.32,.54);
    box(pole.at({0,top,0}).roll(.785),{},{.253,.253,.059},trim,.13,.53);
    box(pole.at({0,top,.039}).roll(.785),{},{.141,.141,.035},boss?amber:ice,.12,-1.51);
    link(pole,{0,top+.1,0},{0,top+.389,0},.047,trim,.52);
   }
  }
 }

 V B={-.55,0,.35},T={-1.68,0,1.04},A={1.53,0,-.43};
 void lamp(V base,double scale){
  M m=M{base}.scale(scale);
  box(m,{0,1.12,0},{.107,2.24,.107},ink);
  for(int j=0;j<3;j++)box(m,{0,.063+j*.117,0},{.368-.076*j,.13,.368-.076*j},j==1?gold:blue,.34,.45);
  for(double y:{.454,1.78,2.11,2.64})box(m,{0,y,0},{.171,.093,.171},gold,.26,.55);
  box(m,{0,2.397,0},{.293,.494,.293},0xffa43a,.37,-1.74);
  for(double x:{-.144,.144})for(double z:{-.144,.144})box(m,{x,2.41,z},{.031,.51,.031},ink);
  for(double y:{2.144,2.668})box(m,{0,y,0},{.429,.083,.429},0x593246,.32,.34);
  box(m,{0,2.776,0},{.31,.151,.31},blue,.63);
  ball(m,{0,2.904,0},{.1,.132,.1},gold);
 }
 void town(){
  for(int j=0;j<12;j++){
   M m=M{}.yaw(j*pi/6).at({0,0,-9.35});
   double h=4.3+2.4*rnd(j+1);
   box(m,{0,h*.5,0},{4.98,h,2.13},j%2?0x44365d:0x483757,.018);
   for(int k=-2;k<=2;k++){
    box(m,{k*1.07,h*.5,1.086},{.115,h,.16},0x291e39,.03);
    for(int l=0;l<3;l++){
     double y=l*1.68+1.25;
     if(y>h-.35)continue;
     box(m,{k*1.07+.5,y,1.081},{.65,1.095,.14},ink,.12);
     for(int s:{-1,1})box(m,{k*1.07+.5+s*.129,y,1.162},{.205,.904,.025},rnd(5*j+7*k+l)>.38?0xff9942:0x444774,.13,-1.12);
     box(m,{k*1.07+.5,y-.074,1.203},{.63,.06,.038},ink,.04);
    }
   }
   for(int l=0;l<=3;l++)box(m,{0,.383+l*1.695,1.181},{5,.157,.24},ink,.074);
   for(int l=0;l<6;l++)box(m,{0,h+.29*l,0},{5.34-l*.72,.389,2.845-l*.362},0x1e1d43,.16);
   box(m,{0,h+1.97,0},{.117,1.224,.117},gold);
   box(m,{.328,h+2.216,0},{.666,.364,.067},red);
   if(j%2==0){
    box(m,{0,3.67,1.42},{1.23,2.08,.1},red);
    star(m,{0,3.684,1.49},.484,gold,1);
   }
   lamp(m({0,0,2.834}),1.16);
  }
  if(f<52||f>=86)lamp({-1.082,0,.097},1);
  for(int j=0;j<235;j++){
   V a={(rnd(4*j)-.5)*15,fmod(rnd(9*j)*7+t*.156,7.),rnd(12*j)*6-6};
   a.x+=.11*sin(t*2+j);double r=.009+.013*rnd(j);
   ball(M{a},{},{r,r*1.6,r},j%4?gold:ice,-1.32,1);
  }
 }
 void floorSky(){
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){
   V ray=fw+right*((x-W*.5)/L)+up*((H*.5-y)/L);
   double d=100;V c=mix({255,119,83},{33,24,83},sat(ray.y*1.23+.035));
   if(ray.y<-.0001&&eye.y>0){
    d=-eye.y/ray.y;V p=eye+ray*d;
    double row=floor(p.z*2.63),u=p.x*1.491+.5*(int(row)&1),v=p.z*2.63-row;
    double b=floor(u);u-=b;
    double sx=min(u,1-u),sy=min(v,1-v),edge=min(sx,sy*.62);
    double tile=.796+.247*rnd(int(row*213+b));
    if(edge<.016||sx+sy*.62<.058)tile*=.48;
    else if(v<.063||u<.03)tile+=.148;
    double r=sqrt(p.x*p.x+p.z*p.z),pool=1/(1+.54*((p.x+1.08)*(p.x+1.08)+p.z*p.z));
    c=V{73,66,101}+V{117,61,14}*pool+V{53,29,11}*sat((r-3)*.58);
    if(f>=795)c=c+V{83,67,49}*sat((p.z+.5)*.53);
    if(abs(r-4.79)<.04||abs(r-4.59)<.024)c={205,148,89};
    if(flare>0)c=c+V{246,117,20}*(flare/(1+(p-orb).sq()));
    if(power>0)c=c+V{0,119,173}*(power*2/(1+r*r*.21));
    for(auto &s:contacts){
     V dif=p-s.first;double q=(dif.x*dif.x+dif.z*dif.z*1.77)/s.second;
     if(q<1)c=c*(1-.79*(1-q)*(1-q));
    }
    c=mix(c*tile,{79,71,119},sat((d-focus-1)*.07));
   }
   buf[y*W+x]={c.x,c.y,c.z,d};
  }
 }
 void shadow(bool big){
  double walk=E(839,879),rise=E(823,841),phase=(f-832)*pi/8,run=sin(phase)*pulse(831,840,882);
  V foot=big?mix(A+V{-.511*rise,0,.51+2.35*rise},B+V{1.192,0,-.288},walk):B;
  double s=big?.955:.79;
  M m{foot+Y*.025,X*s,V{big?.0:-.29,big?1.26*sin(1.81*rise):0,big?1.26*cos(1.81*rise):1.37}*s,V{0,1-.79*rise,.76*rise}*s};
  // A planar travelling umbra. Draw the luminous outer edge behind its ink core.
  for(int pass=0;pass<2;pass++){
   double e=pass?0:.037;
   M a=m.at({0,0,pass*.015});if(big)a=a.roll(.062*run+.078*E(878,891));
   int col=pass?0x130e29:(big?ice:0x312146);
   double lum=pass?1:(big?1.26:1);
   auto bone=[&](V p,V q,double w){
    V d=(q-p).unit(),x=V{-d.y,d.x,0}*(w*.5+e);p=p-d*e;q=q+d*e;
    flat(a(p-x),a(p+x),a(q+x),a(q-x),col,lum);
   };
   double y=big?.123*abs(run):0;
   bone({0,.467+y},{0,1.423+y},big?1.03:.574);
   if(!big){
    bone({-.18,1.37},{-.861,1.185},.157);
    bone({-.851,1.185},{-1.14,1.309},.154);
    for(int j=-1;j<=1;j++)bone({j*.23,1.957},{.119+j*.23,2.206},.133);
   }
   bone({0,1.358+y},{0,2.102+y},big?.85:.897);
   for(int i:{-1,1}){
    double w=big?run*i:0;
    bone({i*.216,.64+y},{i*.262+.208*w,.03+.23*max(0.,w)},.283);
    bone({i*.211+.208*w,.064+.23*max(0.,w)},{i*.34+.208*w,.064+.23*max(0.,w)},.168);
    if(big){
     bone({i*.399,1.096+y},{i*.638,.349+y+.115*w},.222);
     bone({i*.376,1.256+y},{i*.793,1.256+y},.459);
     bone({i*.632,1.217+y},{i*.907,.662+y-.25*w},.263);
     bone({i*.331,1.847+y},{i*.721,2.016+y},.23);
     bone({i*.68,1.963+y},{i*.803,2.354+y},.174);
     bone({i*.801,2.273+y},{i*.775,2.516+y},.095);
    }else bone({i*.292,1.283},{i*.602,.67},.176);
   }
   if(big&&pass)for(int i:{-1,1})line(a,{i*.041,1.72+y,.016},{i*.327,1.79+y-.081*E(880,893),.016},.064,gold,1.8);
  }
 }

 void cracks(V p,double R,double fraction){
  for(int i=0;i<13;i++){
   double theta=i*2.41;
   V a=p;
   for(int j=1;j<=9;j++){
    double u=min(fraction,j/9.);double ang=theta+.178*rnd(i*47+j);
    V b=p+V{sin(ang),0,cos(ang)}*(u*R*(.59+.44*rnd(i+5)));
    V side={.017*cos(ang),0,-.017*sin(ang)};
    flat(a-side,a+side,b+side,b-side,ink);
    if(f>562&&f<622)flat(a+Y*.009,a+Y*.009+side,b+Y*.009+side,b+Y*.009,ice,1.6);
    a=b;if(j/9.>=fraction)break;
   }
  }
 }
 void fx(){
  if(f<86){
   double x=.08-.018*f;
   V p{x,0,-1.97};
   star(M{p},{.72,1.648+.165*sin(t*4),.28},.149,cream,1.8);
   hero(M{p}.yaw(-.39).scale(.87),true,true);
   knight(M{p+V{-.84,0,0}}.yaw(-.75).scale(.92),false,7);
   link(M{p},{-.71,.814,.398},{-.344,1.133,-.08},.054,gold,.55);
   for(int j=0;j<17;j++){
    double u=j/16.;V w=p+V{.666+.388*u,1.643+.165*sin(t*4-u*4)+.57*u,0};
    double r=.39-.368*u;
    ball(M{w},{},{r,r*1.22,r},j<5?ice:gold,-1.73);
   }
  }
  V stomp=M{A}.yaw(-1.01).scale(2.02)({.193,.008,.103});
  if(f>=246)cracks(stomp,1.77,E(246,252));
  if(f>=565)cracks({0,.019,0},5.62,E(565,592));
  for(int mode=0;mode<2;mode++){
   double dt=(f-(mode?565:246))/30.;
   if(dt<0||dt>1.9)continue;
   V center=mode?V{0,.054,0}:stomp;
   double r=dt*(mode?6.8:3.01);
   for(int j=0;j<115;j++){
    double a=j*2*pi/114;V d={sin(a),0,cos(a)};
    if(r<(mode?8:1.81)){
     V d2={sin(a+.057),0,cos(a+.057)};
     double w=mode?.14:.034;
     flat(center+d*r,center+d*(r+w),center+d2*(r+w),center+d2*r,mode?ice:cream,mode?2:1);
     if(mode)flat(center+d*r*.82,center+d*(r*.82+.061),center+d2*(r*.82+.061),center+d2*r*.82,gold,1.68);
    }
    double u=dt-.16*rnd(j*42),y=u*((mode?7:3)*rnd(j*3+2)+.75)-5.81*u*u;
    if(y>0&&u>0){
     V p=center+d*((.34+u*(mode?5.2:2.82))*(.69+rnd(j)))+Y*y;
     double s=.025+.066*rnd(j+7);
     box(M{p}.roll(j+u*10).yaw(a+u*6),{}, {s,s*1.29,s},j%4?0x544266:gold,.14,j%4?.07:-1.66);
    }
   }
  }
  if(f>=437&&f<493||f>=564&&f<567){
   double k=E(437,463),r=.282*k+.012*sin(t*18);
   r=max(.01,r);
   ball(M{orb},{},one*(2*r),0xffb62b,-2,7);
   ball(M{orb+Z*(r*.31)},{},one*(1.64*r),cream,-2.37);
   for(int j=0;j<3;j++){
    M m=M{orb}.roll(j*1.047+t*2).tilt(.93);
    for(int l=0;l<45;l++){
     double a=l*.12+f*.158+j;
     auto pt=[&](double b){return V{sin(b),cos(b),0}*(r*(1.57+.32*sin(a*3+t)));};
     link(m,pt(a),pt(a+.13),.014+.018*l/45.,gold,-1.83);
    }
   }
   for(int j=0;j<62;j++){
    double u=fmod(rnd(j)+t*1.35,1.),a=j+u*4;
    star(M{orb+V{.676*sin(a),-.99,.563*cos(a)}*u},{},.029*(1-u),gold);
   }
  }
  if(f>=556&&f<=612){
   double s=E(555,563),v=1-E(579,613);
   V end=mix(source,hit,s);
   M m{source};m.y=(end-source).unit();m.x=m.y.cross(Z).unit();m.z=m.x.cross(m.y);
   for(int j=0;j<3;j++){
    V a=source;
    for(int i=1;i<=26;i++){
     double u=i/26.,theta=u*15+t*20+j*2.094;
     V b=mix(source,end,u)+(m.x*sin(theta)+m.z*cos(theta))*(v*(.139+.17*u+.096*rnd(i+f)));
     link(M{},a,b,v*(.027+.023*rnd(i*4+f))+.003,j?ice:gold,-2);a=b;
    }
   }
   link(M{},source,end,.025+.293*v,ice,-1.72);
   link(M{},source+Z*(.154*v),end+Z*(.154*v),.02+.135*v,cream,-2.15);
   for(int j=0;j<110;j++){
    double dt=(f-564)/30.,a=j*2.4;if(dt<=0)continue;
    V p=orb+V{cos(a),sin(a),rnd(j+41)-.39}*(dt*(1.38+5*rnd(j))) - Y*(3*dt*dt);
    if(p.y>.08)box(M{p}.roll(a+dt*5),{}, {.031,.159*rnd(j)+.02,.036},gold,.149,-1.72);
   }
  }
  if(f>=565&&f<660){
   // The shaft clears the hand as both gauntlets snap up to the visor.
   double v=E(565,590);
   M pole=M{V{.475+1.885*v,1.709*cos(1.57*v)+.089,-1.06-.96*v}}.roll(-1.57*v).yaw(-1.01);
   link(pole,{0,-1.67,0},{0,2.19,0},.112,0x462339);
   box(pole.at({0,2.22,0}).roll(.785),{},{.474,.474,.129},gold,.12,.46);
   box(pole.at({0,2.22,.072}).roll(.785),{},{.293,.293,.056},amber,.15,-1.43);
  }
  if(f>=570&&f<643){
   for(int j=0;j<92;j++){
    double u=fmod(t*2.4+rnd(17*j),1.);
    V a=A+V{.11+u*(rnd(j+3)*1.73),.051+u*(1-u)*1.374*rnd(j),.543+1.16*(rnd(j+14)-.5)};
    link(M{},a,a+V{.094,.052-u*.11,.012},.021*(1-u)+.004,gold,-1.94);
   }
  }
  if(f>=579&&f<730){
   for(int j=0;j<172;j++){
    double u=fmod(rnd(j)+t*.66,1.);V p=A+V{(rnd(j*2)-.5)*5-u,3.9*u,rnd(j*17+3)*2.87-.54};
    star(M{p},{},(.013+.042*rnd(j*8))*(1-u)*(1-E(681,730)),j%3?ice:gold);
   }
  }
 }
 void record(int id,int side,V pos){
  printf("%d %d %d %.6f %.6f %.6f\n",f,id,side,pos.x,pos.y,pos.z);
 }
 void render(int frame,int width){
  f=frame;t=f/30.;W=width;H=W*16/9;
  buf.resize(W*H);out.resize(W*H*4);
  kneel=E(610,634);skid=.9*E(567,592)+.79*E(594,617);
  A=A+V{skid,0,-.39*skid};
  flare=E(437,466)*(1-E(555,568))*(f>=493&&f<564?.136:1);
  power=E(521,524)*(1-E(601,653));
  orb=mix({.572,1.57,.605},{-.014,1.732,.742},E(440,481));
  source=B+V{.28,1.63,.341};
  double w=E(0,84),whip=E(145,155);
  if(f<52)camera({.045,1.811,.08},-.404-.267*w,-.19,6.19-.694*w,1.09,.039);
  else if(f<86)camera({.01-.018*f,1.07,-1.984},-.131,.045,3.854-.38*E(52,85),1.132,-.064);
  else if(f<150)camera(T+V{.146+.005*sin(f*2.2)+1.22*whip,1.56+.009*cos(f*1.63),.217},.624,.05,1.923-.226*E(88,132),1.69,-.063);
  else if(f<225)camera(B+V{.209-1.11*(1-whip),1.333+.112*E(185,211),.145},.687,-.083,2.379-.495*E(183,207),1.43,.035);
  else if(f<270){
   double b=pulse(245,247,258);
   V toe=M{A}.yaw(-1.01).scale(2.02)({.193,.196,.169});
   camera(toe+V{.031*b*sin(f*2),.235*(1-E(235,246))+.103*b*cos(f*2),0},-.422,-.134,1.648+.21*E(245,268),1.11,.08*b);
  }else if(f<343){
   double s=E(270,293);
   camera(A+V{-.542,.944+1.927*s,.423},-.657,-.145-.251*s,3.736-.563*E(293,323),1.014,-.077);
  }else if(f<418)camera(B+V{.249,1.522,.182},.952,.082,1.668,1.53);
  else if(f<493){
   double u=E(418,493);camera({-.158+.24*u*u,2.11-.313*u,.17},-.36+.367*u,-.11+.156*u,5.887-2.39*u*u,1.10,-.063);
  }else if(f<555){
   double u=E(519,526);camera(B+V{.264,1.706+.008*u,.241},.918,-.169,1.387-.29*u+.079*E(532,554),1.675,.033-.067*u);
  }else if(f<564)camera(B+V{.21,1.641,.272},.747,-.145,1.61+.141*(f-555),1.59,.134);
  else if(f<660){
   double u=E(563,636),shock=pulse(564,568,584);
   camera({.28+.47*u,1.96-1.19*u+.13*shock*sin(f*2),-.147-.806*u},-.324+.927*u,.052+1.041*u,4.98+6.36*u,1.032,-.134+.22*u);
  }else if(f<735)camera(A+V{-.646,2.122,.384},-.902,.117,3.118-.414*E(669,714),1.13,-.123+.121*E(660,731));
  else if(f<795)camera(B+V{.224,1.527,.186},.822,.04,1.626+.268*E(758,792),1.534,.014);
  else{
   double u=E(806,826),v=E(868,894);
   camera(mix(T+V{.611,1.32,-.19},{1.014-1.126*v,1.052+.201*v,.762+.19*v},u),.396-.388*u, .018+.633*u-.209*v,3.415+4.997*u-3.074*v,1.222);
  }
  contacts={{B,.57},{T,.52},{A,1.91}};if(f>=52&&f<86)contacts={{{.08-.018*f,0,-1.97},.46},{{-.76-.018*f,0,-1.97},.49}};
  V guards[6]={{-3.14,0,-1.98},{-2.42,0,-3.34},{-1.312,0,-4.16},{.051,0,-4.45},{1.46,0,-4.31},{2.87,0,-3.636}};
  for(V g:guards)contacts.push_back({g,.39});
  if(W){floorSky();town();}
  if(W&&f>=795){shadow(true);shadow(false);}
  for(int j=0;j<6;j++)knight(M{guards[j]}.yaw(-guards[j].x*.221).scale(.92+.04*(j%3)),false,j);
  if((f<52||f>=225&&f<343||f>=418&&f<493||f>=564&&f<735||f>=795))knight(M{A}.yaw(-1.01).scale(2.02),true);
  if(f<52||f>=86)hero(M{T}.yaw(.53),true);
  if(f<52||f>=86)hero(M{B}.yaw(.79),false);
  if(W){fx();finish();}
 }
 void finish(){
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){
   int idx=y*W+x;auto p=buf[idx];double occ=0;
   for(int j:{1,4,12}){
    if(x<j||x>=W-j||y<j||y>=H-j)continue;
    for(int k:{-j,j,-j*W,j*W}){
     double d=p.d-buf[idx+k].d;
     if(d>.022&&d<.64)occ+=.036*(1-d/.64);
     if(j==1&&d>.101)occ+=.13;
    }
   }
   double a=1-min(.48,occ);
   auto dst=&out[4*idx];
   auto mapc=[&](double v){return (unsigned char)clamp(v*a,0.,255.);};
   dst[0]=mapc(p.r);dst[1]=mapc(p.g);dst[2]=mapc(p.b);dst[3]=clamp(118*(p.d-focus-.39),0.,255.);
  }
 }
};
int main(int argc,char **argv){
 _setmode(_fileno(stdout),_O_BINARY);
 FILE *fp=fopen("lips.txt","r");if(!fp)return 2;
 for(auto&row:lip)for(auto&v:row)if(fscanf(fp,"%lf",&v)!=1)return 3;
 fclose(fp);
 int width=atoi(argv[1]);
 if(width==0){for(int f=0;f<900;f++){Scene s;s.render(f,0);}return 0;}
 #pragma omp parallel for ordered schedule(dynamic,1) num_threads(5)
 for(int j=2;j<argc;j++){
  Scene s;s.render(atoi(argv[j]),width);
  #pragma omp ordered
  fwrite(s.out.data(),1,s.out.size(),stdout);
 }
 return 0;
}







