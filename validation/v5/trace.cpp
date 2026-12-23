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
struct Out{long tests=0,nodes=0;double len=0;int ok=0,legs=0;P p{-1,0};};
Out o;
bool hit(P a,P z,P c){
 P d=z-a,w=c-a;double t=dot(d,w),l=dot(d,d);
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
struct Node{double g=1e50;int par=-1;bool done=false;};
struct Entry{double f,g;int k;bool operator<(Entry a)const{return f!=a.f?f>a.f:g<a.g;}};
void grid(int mode){
 int side=N+1,start=N/2,goal=N*side+N/2+int(G.y);
 vector<Node> a(side*side);priority_queue<Entry> q;
 auto pt=[&](int i){return P{double(i/side),double(i%side-N/2)};};
 auto h=[&](P p){P d=G-p;double x=abs(d.x),y=abs(d.y);return mode==1?norm(d):(mode==2?1.5:1.)*(max(x,y)+.4142135623730951*min(x,y));};
 q.push({h(S),0,start});a[start]={0,start,false};
 while(!q.empty()){
  int k=q.top().k;q.pop();
  if(a[k].done)continue;
  a[k].done=true;o.nodes++;
  if(k==goal){
   o.len=a[k].g;o.ok=1;
   vector<P> path;
   for(int j=k;j!=start;j=a[j].par)path.push_back(pt(j));
   path.push_back(S);reverse(path.begin(),path.end());
   static ofstream traces("traces.txt");
   int code=(N*240+id)*3+mode;
   static vector<bool> seen(1000000);
   if(!seen[code]){seen[code]=true; traces<<N<<" "<<id<<" "<<mode;
    for(P t:path)traces<<" "<<t.x<<" "<<t.y;
    traces<<"\n";}P last{1,0};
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
   if(p.x+x<0||p.x+x>N||abs(p.y+y)>N/2||a[j].done)continue;
   P v=pt(j);
   int parent=k;double g=a[k].g+norm(v-p);
   if(mode==1&&k!=start){
    int u=a[k].par;double ng=a[u].g+norm(v-pt(u));
    if(ng>=a[j].g-1e-10&&g>=a[j].g-1e-10)continue;
    if(ng<a[j].g-1e-10&&clearseg(pt(u),v)){parent=u;g=ng;}
   }
   if(g>=a[j].g-1e-10)continue;
   if(!clearseg(p,v))continue;
   a[j]={g,parent,false};q.push({g+h(v),g,j});
  }
 }
}
vector<string> names={"ADP","Random2","Dyadic","Ring","Tree","ADPtree","DyTree","Cap45","Widen","Astar","Theta","WAstar","ADPTheta","DyTheta","TreeTheta","DyTreeTheta"};
Out solve(int k){
 o={};capped=k==7||k==8;
 switch(k){
 case 0:adp(false);break;
 case 1:{minstd_rand rng(20270117+id*4096+N);uniform_int_distribution<int> pick(0,(N-1)*(N+1)-1);
 int a=pick(rng),b;do b=pick(rng);while(b==a);
 for(int i:{a,b})if(test(i/(N+1)+1,i%(N+1)-N/2))break;
 break;}
 case 2:adp(true);break;
 case 3:spiral();break;
 case 4:case 7:indexSearch();break;
 case 5:if(!adp(false))indexSearch();break;
 case 6:if(!adp(true))indexSearch();break;
 case 8:if(!indexSearch()){capped=false;indexSearch();}break;
 case 9:case 10:case 11:grid(k-9);break;
 case 12:if(!adp(false))grid(1);break;
 case 13:if(!adp(true))grid(1);break;
 case 14:if(!indexSearch())grid(1);break;
 case 15:if(!adp(true)&&!indexSearch())grid(1);break;
 }
 return o;
}
int main(){
 vector<Scene> scenes;Scene s;ifstream f("scenes.txt");
 while(f>>s.w>>s.g>>s.m){for(int i=0;i<s.m;i++)f>>s.b[i].x>>s.b[i].y;scenes.push_back(s);}
 assert(scenes.size()==240);
 cout<<"n,id,width,g,method,us,tests,nodes,length_m,legal,legs,x,y,t1,t2,t3\n";
 for(N=16;N<=512;N*=2){
 for(id=0;id<240;id++){
 s=scenes[id];G={double(N),N*s.g};R=.55*N/s.w;M=s.m;
 for(int j=0;j<M;j++)B[j]={s.b[j].x*N,s.b[j].y*N};
 int K=N<=512?16:9;
 double ts[16][3]={};Out out[16];
 for(int rep=0;rep<1;rep++)for(int j=0;j<K;j++){
 int k=(j+id+rep*5)%K;
 int batch=(1);
 auto start=chrono::steady_clock::now();
 for(int i=0;i<batch;i++){out[k]=solve(k);asm volatile("":::"memory");}
 ts[k][rep]=chrono::duration<double,micro>(chrono::steady_clock::now()-start).count()/batch;
 }
 for(int k=0;k<K;k++){
 auto z=out[k];vector<double> times(ts[k],ts[k]+3);sort(times.begin(),times.end());
 if(k<=8&&k!=7)assert(k<=2?z.len<=0||out[3].len>0:bool(z.len)==bool(out[3].len));
 cout<<N<<','<<id<<','<<s.w<<','<<s.g<<','<<names[k]<<','<<times[1]<<','<<z.tests<<','<<z.nodes<<','<<z.len*s.w/N<<','<<z.ok<<','<<z.legs<<','<<z.p.x<<','<<z.p.y<<','<<ts[k][0]<<','<<ts[k][1]<<','<<ts[k][2]<<'\n';
 }
 }
 cout.flush();cerr<<N<<" done\n";
 }
}
