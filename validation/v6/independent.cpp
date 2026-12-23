#include "solver.hpp"
#include <random>
// In this test all endpoints, radii and centers are exact integers; compare
// strict intersections with 64-bit arithmetic (all fields <= 80 pitches).
bool collision(int x,int y,int dx,int dy,int cx,int cy,int R){
 long long a=cx-x,b=cy-y,t=a*dx+b*dy,len=dx*dx+dy*dy;
 if(t<=0)return a*a+b*b<R*R;
 if(t>=len)return (a-dx)*(a-dx)+(b-dy)*(b-dy)<R*R;
 long long c=a*dy-b*dx;return c*c<R*R*len;
}
int main(){
 mt19937 r(20270125);int count=0,bad=0,tangencies=0,solved=0;
 while(count<50000){
  int n=4+2*(r()%39),G=int(r()%(n+1))-n/2,R=1+r()%(n/3);
  Scene s{};s.w=.55*n/R;s.g=double(G)/n;s.m=1+r()%10;bool blocked=false,invalid=false;
  int X[10],Y[10];
  for(int k=0;k<s.m;k++){
   int x=X[k]=r()%(n+1), y=Y[k]=int(r()%(n+1))-n/2;
   s.obs[k]={double(x)/n,double(y)/n};
   if(x*x+y*y<=R*R||(x-n)*(x-n)+(y-G)*(y-G)<=R*R)invalid=true;
   if(collision(0,0,n,G,x,y,R))blocked=true;
  }
  if(invalid||!blocked)continue;
  s.g=0;Problem p(s,bases[0],n);p.R=R;p.dy=G;p.D.y=G;p.g=double(G)/n;
  for(int k=0;k<s.m;k++)p.C[k]={double(X[k]),double(Y[k])};
  double ba=1e80,bl=1e80;bool touch=false;
  for(int j=1;j<n;j++)for(int i=-n/2;i<=n/2;i++){
   int d=j*(n-j)+i*(G-i);
   if(d<=0)continue;
   bool clear=true,t=false;
   for(int k=0;k<s.m;k++){
    if(collision(0,0,j,i,X[k],Y[k],R)||collision(n,G,j-n,i-G,X[k],Y[k],R)){clear=false;break;}
    for(int side:{0,1}){
     int u=X[k]-side*n,v=Y[k]-side*G,a=j-side*n,b=i-side*G;
     int f=u*a+v*b,l=a*a+b*b,c=u*b-v*a;
     if((f>=0&&f<=l&&c*c==R*R*l)||((u-a)*(u-a)+(v-b)*(v-b)==R*R))t=true;
    }
   }
   if(clear){touch|=t;ba=min(ba,abs(double(j*G-i*n))/d);bl=min(bl,hypot(j,i)+hypot(n-j,G-i));}
  }
  bool ok=ba<1e70;solved+=ok;tangencies+=touch;
  for(int k:{2,6,7,9}){
   auto z=p.solve(k);
   bool err=(z.p.x>0)!=ok;
   if(ok&&!err){
    int j=z.p.x,i=z.p.y;
    for(int t=0;t<s.m;t++)if(collision(0,0,j,i,X[t],Y[t],R)||collision(n,G,j-n,i-G,X[t],Y[t],R))err=true;
    if(k==9)err|=abs(z.length-bl)>1e-9;
    if(k==6||k==7)err|=abs(1/z.cot-ba)>1e-9;
   }
   if(err){if(bad<10)cout<<"mismatch "<<count<<" "<<k<<" "<<n<<" "<<G<<" "<<R<<" "<<ba<<" "<<bl<<"\n";bad++;}
  }
  count++;
 }
 cout<<count<<" problems, "<<solved<<" solved, "<<tangencies<<" admitting a tangent path, "<<bad<<" mismatched rows\n";
 return bad!=0;
}
