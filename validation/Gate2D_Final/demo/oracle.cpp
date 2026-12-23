// Independent exhaustive scan. Units are quarters of a forward pitch.
// No use of shadows, propagation, angular lenses, slopes, or stopping by layer.
#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <string>
using namespace std;
int main(int argc,char**){
 bool hist=argc>1; int id=0,m; double w,g,cx[24],cy[24];
 string names[]={"square","fine","oblique","critical","negative"};
 int H[]={4,2,5,8,10},Q[]={0,0,-2,-4,-5};
 cout<<"id,grid,n,count,turn,length\n"<<setprecision(14);
 while(cin>>w>>g>>m){
  for(int i=0;i<m;i++)cin>>cx[i]>>cy[i];
  for(int n=hist?1024:80;n<=1280;n*=4)for(int b=0;b<(hist?1:5);b++){
   int X=4*n,Y=int(g*X);double R2=pow(.55*X/w,2);
   double u[24],v[24];for(int i=0;i<m;i++){u[i]=cx[i]*X;v[i]=cy[i]*X;}
   auto clear=[&](double x,double y,double dx,double dy){
    double l2=dx*dx+dy*dy;
    for(int k=0;k<m;k++){
     double a=u[k]-x,c=v[k]-y;
     double t=clamp((a*dx+c*dy)/l2,0.,1.);
     a-=t*dx;c-=t*dy;if(a*a+c*c<R2)return false;
    }
    return true;
   };
   int count=0;double best=1e100;long long bd=0,bc=1;
   for(int j=1;j<n;j++){
    int x=j*4;
    int start=-2*n+((j*Q[b]+2*n)%H[b]+H[b])%H[b];
    for(int y=start;y<=2*n;y+=H[b]){
     int d=x*(X-x)+y*(Y-y),c=abs(y*X-x*Y);
     if(d<=0)continue;
     if(!clear(0,0,x,y)||!clear(X,Y,x-X,y-Y))continue;
     ++count;
     if(d*bc>bd*c){bd=d;bc=c;}
     best=min(best,sqrt(double(x*x+y*y))+sqrt(double((X-x)*(X-x)+(Y-y)*(Y-y))));
    }
   }
   cout<<id<<','<<names[b]<<','<<n<<','<<count<<','<<(count?atan2(double(bc),double(bd))*180/M_PI:-1)<<','<<(count?best*w/X:-1)<<'\n';
  }
  id++;if(id%40==0){cerr<<id<<endl;cout.flush();}
 }
}
