// Shared triangle rasterizer and lighting. The new runtime never calls the old timeline.
#define main replay_main
#include "square.cpp"
#undef main
#include <fstream>
#include <cstdint>
struct Stage: Scene {
 const float *cur;
 double get(){return *cur++;}
 V xyz(){return {get(),get(),get()};}
 void paint(int w,const float *data){
  cur=data; W=w;H=w*16/9; f=get(); t=f/30.;
  buf.resize(W*H);out.resize(W*H*4);
  V aim=xyz(); double a=get(),b=get(),d=get(),lens=get(),bank=get();
  camera(aim,a,b,d,lens,bank);
  auto col=[&](){return color(int(get()));};
  V sky=col(),top=col(),ground=col();int tile=get();
  source=xyz();power=get();orb=xyz();flare=get();
  int n=get();
  while(n--){V p=xyz();contacts.push_back({p,get()});}
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){
   V ray=fw+right*((x-W*.5)/L)+up*((H*.5-y)/L);
   double depth=120; V c=mix(sky,top,sat(ray.y*1.32+.04));
   if(ray.y<-.0001&&eye.y>.001){
    depth=-eye.y/ray.y;V p=eye+ray*depth;
    double u=p.x*(tile==2?.69:1.2),v=p.z*(tile==2?2.7:1.2);
    if(tile==2)u+=.5*(int(floor(v))&1);
    double shade=.9+.14*rnd(int(floor(u)+271*floor(v)));
    if(tile==0)shade=.96+.04*sin(8*p.x+sin(3*p.z))+.04*sin(p.z*13);
    else if(abs(u-round(u))<.013||abs(v-round(v))<.013)shade*=.55;
    c=ground*shade+V{31,22,38}*(1/(1+p.sq()*.22));
    c=c+V{12,150,204}*(power/(1+(p-source).sq()))+V{225,93,16}*(flare/(1+(p-orb).sq()));
    for(auto s:contacts){
     V q=p-s.first;double e=(q.x*q.x+q.z*q.z*1.75)/s.second;
     if(e<1)c=c*(1-.76*(1-e)*(1-e));
    }
    c=mix(c,sky,sat((depth-focus-1)*.047));
   }
   buf[y*W+x]={float(c.x),float(c.y),float(c.z),float(depth)};
  }
  vector<M> stack(1);
  for(int op=get();op;op=get()){
   M m=stack.back();
   if(op==1){
    V p=xyz(),r=xyz();double s=get();
    stack.push_back(m.at(p).yaw(r.x).tilt(r.y).roll(r.z).scale(s));
   }else if(op==2)stack.pop_back();
   else if(op==3){V p=xyz(),size=xyz();int c=get();double rad=get(),met=get();box(m,p,size,c,rad,met);}
   else if(op==4){V p=xyz(),q=xyz();double w=get();int c=get();double met=get();link(m,p,q,w,c,met);}
   else if(op==5){V p=xyz(),q=xyz(),r=xyz();double w=get();int c=get();arc(m,p,q,r,w,c);}
   else if(op==6){V p=xyz();double w=get();int c=get();star(m,p,w,c);}
   else if(op==7){V p=xyz();int c=get();hand(m.at(p),c);}
   else if(op==8){
    V p=m(xyz()),q=m(xyz()),r=m(xyz()),c=col();
    tri({proj(p),c},{proj(q),c},{proj(r),c});
   }
   else abort();
  }
  finish();
 }
};
int main(int argc,char **argv){
 if(argc!=3)return 2;
 _setmode(_fileno(stdout),_O_BINARY);
 ifstream in(argv[1],ios::binary);
 int width=atoi(argv[2]);
 while(true){
  vector<vector<float>> data;
  for(int i=0;i<10;i++){
   uint32_t count;
   if(!in.read((char*)&count,4))break;
   if(count<25||count>5000000)return 3;
   data.emplace_back(count);
   if(!in.read((char*)data.back().data(),4*count))return 4;
  }
  if(data.empty())return 0;
  int n=data.size();
  #pragma omp parallel for ordered schedule(dynamic,1) num_threads(5)
  for(int j=0;j<n;j++){
   Stage stage{};stage.paint(width,data[j].data());
   #pragma omp ordered
   fwrite(stage.out.data(),1,stage.out.size(),stdout);
  }
 }
}
