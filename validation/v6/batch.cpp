#include "solver.hpp"
#include <random>
namespace old{
#include "adapted.hpp"
}
double oldSolve(const Scene& s,int i,int n,int method){
 old::id=i; old::M=s.m; old::N=n; old::R=.55*n/s.w;old::G={double(n),s.g*n};
 for(int j=0;j<s.m;j++)old::B[j]={s.obs[j].x*n,s.obs[j].y*n};
 auto z=old::solve(method);return z.len;
}
double simple(Problem &p,int i,const Scene &s){
 int k=0; while(k<p.m&&!p.hits({0,0},p.D,k))++k;
 assert(k<p.m);
 p.goal=FIRST;
 for(int sign:{1,-1}){
  double a=sign*s.g,b=-a;
  if(!p.bounds(k,sign,a,b))continue;
  double x=(sign*p.dy+p.n*b)/(a+b);
  for(int j:{int(floor(x)),int(floor(x))+1})if(j>=1&&j<p.n){
   double y=ceil(max(j*a,sign*p.dy+(p.n-j)*b)-1e-9);
   if(y<=.5*p.n&&p.test({double(j),sign*y}))return p.z.length;
  }
 }
 return oldSolve(s,i,p.n,4);
}
int main(){
 mt19937 gen(20270123);
 vector<string> names={"V5Tree","V5Literal","V5Dyadic","V5Uniform","V5Halton","V5Column","OneDisk","LayerFirst","LayerAngle","LayerLength"};
 cout<<"N,rep,method,us,count,checksum\n";
 for(int n:{1024,1280}){
 auto s=readscenes(n==1024?"historical.txt":"scenes.txt");
 vector<int> ids(s.size()),methods(10);
 iota(ids.begin(),ids.end(),0);iota(methods.begin(),methods.end(),0);
 for(int rep=-1;rep<21;rep++){
  shuffle(ids.begin(),ids.end(),gen);shuffle(methods.begin(),methods.end(),gen);
  for(int k:methods){
   double sum=0;int count=0;
   auto tic=chrono::steady_clock::now();
   for(int i:ids){
    double len;
    if(k<6)len=oldSolve(s[i],i,n,k);
    else{
     Problem p(s[i],bases[0],n);
     if(k==6)len=simple(p,i,s[i]);
     else{auto a=p.solve(k==7?2:k==8?6:9);len=a.p.x>0?a.length:0;}
    }
    count+=len>0;sum+=len;
   }
   double us=chrono::duration<double,micro>(chrono::steady_clock::now()-tic).count()/ids.size();
   if(rep>=0)cout<<n<<','<<rep<<','<<names[k]<<','<<us<<','<<count<<','<<sum<<'\n';
  }
 }
 }
}
