#include <iostream>
#include <cmath>
#include <algorithm>
using namespace std;
int main(int argc,char**argv){
 double W,g,x[8],y[8];int m,id=0;
 while(cin>>W>>g>>m){
  for(int i=0;i<m;i++)cin>>x[i]>>y[i];
  auto open=[&](double u,double v,double a,double b){
   double dx=a-u,dy=b-v;
   for(int i=0;i<m;i++){
    double t=clamp(((x[i]-u)*dx+(y[i]-v)*dy)/(dx*dx+dy*dy),0.,1.);
    double h=x[i]-u-t*dx,k=y[i]-v-t*dy;
    if((h*h+k*k)*W*W<.55*.55)return false;
   }
   return true;
  };
  for(int n=argc>1?1024:16;n<=1024;n*=2){
   bool ok=false,cap=false;
   for(int i=1;i<n&&!cap;i++)for(int j=-n/2;j<=n/2;j++){
    double u=double(i)/n,v=double(j)/n;
    double a=abs(atan2(v,u)-atan2(g-v,1-u))*180/M_PI;
    if(a>=90-1e-9||(ok&&a>45+1e-9))continue;
    if(open(0,0,u,v)&&open(1,g,u,v)){ok=true;if(a<=45+1e-9){cap=true;break;}}
   }
   cout<<n<<" "<<id<<" "<<ok<<" "<<cap<<"\n";
  }
  id++;
 }
}
