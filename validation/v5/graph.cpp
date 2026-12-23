#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iostream>
#include <queue>
#include <random>
#include <vector>
#include <cassert>
using namespace std;
struct P{double x,y;P operator-(P b)const{return{x-b.x,y-b.y};}};
double dot(P a,P b){return a.x*b.x+a.y*b.y;}
double norm(P a){return sqrt(dot(a,a));}
double cross(P a,P b){return a.x*b.y-a.y*b.x;}
struct Scene{double w,g;int m;P b[8];};
int N,id; P S{0,0},G,B[8];double R;int M;
struct Out{long pred=0,tests=0,nodes=0;double len=0;int ok=0,legs=0;P p{-1,0};};
Out o;
bool hit(P a,P z,P c){
 o.pred++; P d=z-a,w=c-a;double t=dot(d,w),l=dot(d,d);
 if(t<=0)return dot(w,w)<R*R;
 if(t>=l)return dot(z-c,z-c)<R*R;
 double h=cross(d,w);return h*h<R*R*l;
}
bool clearseg(P a,P z){
 o.tests++;
 for(int i=0;i<M;i++)if(hit(a,z,B[i]))return false;
 return true;
}
bool capped;
bool test(int x,int y){
 o.nodes++;
 P p{double(x),double(y)},q=G-p;
 if(dot(p,q)<=0||(capped&&abs(cross(p,q))>dot(p,q)))return false;
 if(!clearseg(S,p)||!clearseg(p,G))return false;
 o.len=norm(p)+norm(q);o.p=p;o.legs=2;o.ok=1;return true;
}
bool adp(bool multi){
 int s=G.y>0?1:-1;
 for(int k=multi?N/2:1;k;k/=2)
 if(test(N-k,int(G.y)-s*k)||test(k,s*k))return true;
 return false;
}
bool spiral(){
 int x=N/2,y=int(G.y)/2;
 auto go=[](int i,int j){return i>0&&i<N&&abs(j)<=N/2&&test(i,j);};
 if(go(x,y))return true;
 for(int r=1;r<=N;r++)for(int k=-r;k<r;k++)
 if(go(x+k,y-r)||go(x+r,y+k)||go(x-k,y+r)||go(x-r,y-k))return true;
 return false;
}
// An obstacle's shadow from a fixed origin is convex: union of dilations
// of its disk by factors >=1. Four blocked corners certify the entire tile.
bool tree(int l,int r,int b,int t){
 // Max of dot(p,G-p)+sign*cross(p,G) over a rectangle.
 for(int sign=capped?-1:0;sign<=(capped?1:0);sign++){
  double a=G.x+sign*G.y,c=G.y-sign*G.x;
  double x=clamp(a/2,double(l),double(r)),y=clamp(c/2,double(b),double(t));
  double upper=x*(a-x)+y*(c-y);
  if(upper<0||(!sign&&upper==0))return false;
 }
 if((r-l+1)*(t-b+1)<=16){
  for(int i=l;i<=r;i++)for(int j=b;j<=t;j++)if(test(i,j))return true;
  return false;
 }
 P a{double(l),double(b)},z{double(r),double(t)},v{a.x,z.y},w{z.x,a.y};
 for(int i=0;i<M;i++)for(P f:{S,G}){
  o.tests++; if(!hit(f,a,B[i]))continue;
  o.tests++; if(!hit(f,z,B[i]))continue;
  o.tests++; if(!hit(f,v,B[i]))continue;
  o.tests++; if(hit(f,w,B[i]))return false;
 }
 if(r-l>=t-b){
  int m=(l+r)/2;
  return tree(l,m,b,t)||tree(m+1,r,b,t);
 }
 int m=(b+t)/2;
 if(G.y>b+t)return tree(l,r,m+1,t)||tree(l,r,b,m);
 return tree(l,r,b,m)||tree(l,r,m+1,t);
}
bool indexSearch(){return tree(1,N-1,-N/2,N/2);}
struct Node{double g=1e50;int par=-1;bool done=false;int stamp=0;};
struct Entry{double f,g;int k;bool operator<(Entry a)const{return f!=a.f?f>a.f:g<a.g;}};
void grid(int mode){
 int side=N+1,start=N/2,goal=N*side+N/2+int(G.y);
 static vector<Node> a(side*side);static int gen=0;++gen;
 auto touch=[&](int j){if(a[j].stamp!=gen)a[j]={1e50,-1,false,gen};};priority_queue<Entry> q;
 auto pt=[&](int i){return P{double(i/side),double(i%side-N/2)};};
 auto h=[&](P p){P d=G-p;double x=abs(d.x),y=abs(d.y);return (mode==1||mode==3)?norm(d):(mode==2?1.5:1.)*(max(x,y)+.4142135623730951*min(x,y));};
 q.push({h(S),0,start});a[start]={0,start,false,gen};
 while(!q.empty()){
  int k=q.top().k;q.pop();
  if(a[k].done)continue;
  P here=pt(k);
  if(mode==3&&k!=start&&!clearseg(pt(a[k].par),here)){
   a[k].g=1e50;
   for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){
    int j=k+x*side+y;
    if(here.x+x<0||here.x+x>N||abs(here.y+y)>N/2||a[j].stamp!=gen||!a[j].done)continue;
    double gg=a[j].g+norm(pt(j)-here);
    if(gg<a[k].g&&clearseg(pt(j),here)){a[k].par=j;a[k].g=gg;}
   }
   assert(a[k].g<1e49);
  }
  a[k].done=true;o.nodes++;
  if(k==goal){
   o.len=a[k].g;o.ok=1;
   vector<P> path;
   for(int j=k;j!=start;j=a[j].par)path.push_back(pt(j));
   path.push_back(S);reverse(path.begin(),path.end());
   #ifdef CHECK
   static ofstream log("graphpaths.txt");log<<id<<" "<<mode;for(auto u:path)log<<" "<<u.x<<" "<<u.y;log<<"\n";
   #endif
   P last{1,0};
   for(size_t i=1;i<path.size();i++){
    P d=path[i]-path[i-1];
    if(d.x<=0||dot(last,d)<=0)o.ok=0;
    if(i==1||cross(last,d)!=0)o.legs++;
    last=d;
   }
   return;
  }
  P p=pt(k);
  for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){
   int j=k+x*side+y;
   if(p.x+x<0||p.x+x>N||abs(p.y+y)>N/2)continue;touch(j);if(a[j].done)continue;
   P v=pt(j);
   int parent=k;double g=a[k].g+norm(v-p);
   if(mode==3&&k!=start){parent=a[k].par;g=a[parent].g+norm(v-pt(parent));}
   if(mode==1&&k!=start){
    int u=a[k].par;double ng=a[u].g+norm(v-pt(u));
    if(ng>=a[j].g-1e-10&&g>=a[j].g-1e-10)continue;
    if(ng<a[j].g-1e-10&&clearseg(pt(u),v)){parent=u;g=ng;}
   }
   if(g>=a[j].g-1e-10)continue;
   if(!clearseg(p,v))continue;
   a[j]={g,parent,false,gen};q.push({g+h(v),g,j});
  }
 }
}
double radical(int j,int base){
 double a=1.,x=0;while(j){a/=base;x+=a*(j%base);j/=base;}return x;
}
bool probe(int k){
 if(k==1||k==2)return adp(k==2);
 minstd_rand rng(20270119+id*4096+N);uniform_int_distribution<int> pick(0,(N-1)*(N+1)-1);
 for(int i=1;i<=18;i++){
  int x,y;
  if(k==3){int z=pick(rng);x=1+z/(N+1);y=z%(N+1)-N/2;}
  else if(k==4){x=round(N*radical(i,2));y=round(N*(radical(i,3)-.5));}
  else {x=N/2;y=round(N*(radical(i,2)-.5));}
  if(test(x,y))return true;
 }
 return false;
}
vector<string> names={"Astar","Theta","WAstar","Lazy","LiteralLazy","DyLazy","HaltonLazy","TreeLazy","DyTreeLazy","HaltonTreeLazy"};
int front;
Out solve(int k){
 o={};capped=false;front=0;
 if(k<4)grid(k);
 else {
 if(k==4)front=probe(1);
 if(k==5||k==8)front=probe(2);
 if(k==6||k==9)front=probe(4);
 if(!front&&k>=7)front=indexSearch()?2:0;
 if(!front)grid(3);
 }
 return o;
}
int main(){
 vector<Scene> scenes;Scene s;ifstream f("scenes.txt");
 while(f>>s.w>>s.g>>s.m){for(int i=0;i<s.m;i++)f>>s.b[i].x>>s.b[i].y;scenes.push_back(s);}
 assert(scenes.size()==240);
 cout<<"n,id,width,g,method,us,tests,nodes,length_m,legal,legs,x,y,t1,t2,t3,t4,t5,front,pred\n";
 for(N=512;N<=512;N*=2){
 for(id=0;id<240;id++){
 s=scenes[id];G={double(N),N*s.g};R=.55*N/s.w;M=s.m;
 for(int j=0;j<M;j++)B[j]={s.b[j].x*N,s.b[j].y*N};
 int K=10;if(!id)solve(3);
 double ts[16][5];int early[16];Out out[16];
 for(int rep=0;rep<5;rep++)for(int j=0;j<K;j++){
 int k=(j+id+rep*3)%K;
 int batch=10;
 #ifdef CHECK
 batch=1;
 #endif
 auto start=chrono::steady_clock::now();
 for(int i=0;i<batch;i++){out[k]=solve(k);early[k]=front;asm volatile("":::"memory");}
 ts[k][rep]=chrono::duration<double,micro>(chrono::steady_clock::now()-start).count()/batch;
 }
 for(int k=0;k<K;k++){
 auto z=out[k];vector<double> times(ts[k],ts[k]+5);sort(times.begin(),times.end());
 
 cout<<N<<','<<id<<','<<s.w<<','<<s.g<<','<<names[k]<<','<<times[2]<<','<<z.tests<<','<<z.nodes<<','<<z.len*s.w/N<<','<<z.ok<<','<<z.legs<<','<<z.p.x<<','<<z.p.y<<','<<ts[k][0]<<','<<ts[k][1]<<','<<ts[k][2]<<','<<ts[k][3]<<','<<ts[k][4]<<','<<early[k]<<','<<z.pred<<'\n';
 }
 }
 cout.flush();cerr<<N<<" done\n";
 }
}
