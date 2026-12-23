#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
struct P { double x,y; P operator-(P b)const{return {x-b.x,y-b.y};} };
inline double dot(P a,P b){return a.x*b.x+a.y*b.y;}
inline double det(P a,P b){return a.x*b.y-a.y*b.x;}
inline double norm(P a){return sqrt(dot(a,a));}
struct Scene { double w,g; int m; P obs[24]; };
vector<Scene> readscenes(string file){
 ifstream in(file); vector<Scene> all;Scene a{};
 while(in>>a.w>>a.g>>a.m){assert(a.m>0&&a.m<=24);for(int k=0;k<a.m;k++)in>>a.obs[k].x>>a.obs[k].y;all.push_back(a);}
 return all;
}
struct Basis {string name;double h,q;};
const vector<Basis> bases={{"square",1,0},{"fine",.5,0},{"oblique",1.25,-.5},{"critical",2,-1},{"negative",2.5,-1.25}};
struct Answer {
 P p{-1,0}; double length=1e90, cot=0;
 long long predicates=0,points=0,layers=0,forced=0,tiles=0;
 bool restart=false;
};
enum Goal {FIRST,ANGLE,LENGTH};
struct Problem{
 int n,m; double h,q,g,dy,R,width,step,thetaCot;P C[24],D;
 Answer z;Goal goal;
 Problem(Scene a,Basis b,int N):n(N),m(a.m),h(b.h),q(b.q),g(a.g),dy(g*N),R(.55*N/a.w),width(a.w){
  D={double(n),dy};step=gcd(int(4*h),int(-4*q))*.25;thetaCot=(1+q*(h+q))/h;
  for(int i=0;i<m;i++)C[i]={a.obs[i].x*n,a.obs[i].y*n};
  assert((dy-q*n)/h==round((dy-q*n)/h));
 }
 bool hits(P a,P t,int k,bool promotion=false){
  z.predicates++;P w=C[k]-a,d=t-a;double r=dot(d,w),l=dot(d,d);
  // Continuous intersections may be rounded near tangency. A doubtful
  // promotion is unnecessary. Leave it to the actual discrete layer test.
  double rr=R*R-(promotion?128*2.220446049250313e-16*n*n:0.);
  if(r<=0)return dot(w,w)<rr;
  if(r>=l)return dot(C[k]-t,C[k]-t)<rr;
  double u=det(w,d);return u*u<rr*l;
 }
 int block(P p){for(int i=0;i<m;i++)if(hits({0,0},p,i)||hits(D,p,i))return i;return -1;}
 // A continuous lower bound may tie a discrete solution, so allow a tolerance here.
 bool possible(P p){
  P v=D-p; double d=dot(p,v),c=abs(det(p,D));
  if(d+1e-6<z.cot*c)return false;
  return goal!=LENGTH||norm(p)+norm(v)<=z.length+1e-8;
 }
 bool useful(P p){
  P v=D-p;double d=dot(p,v),c=abs(det(p,D));
  if(d<=0||d<z.cot*c)return false;
  return goal!=LENGTH||norm(p)+norm(v)<z.length;
 }
 void keep(P p){
  z.p=p;z.length=norm(p)+norm(D-p);
  if(goal==ANGLE)z.cot=dot(p,D-p)/abs(det(p,D)); // direct segment is blocked
 }
 bool test(P p){
  ++z.points;
  if(!useful(p)||block(p)>=0)return false;
  keep(p);return goal==FIRST;
 }
 // In reflected coordinates, the forced disk must lie below the tent.
 // Largest slope from the origin to its open positive-x portion.
 double tangent(double x,double y){
  if(x<=R&&y>=0)return INFINITY;
  double v=R*sqrt(max(0.,x*x+y*y-R*R));
  return y<0?(y*y-R*R)/(x*y-v):(x*y+v)/(x*x-R*R);
 }
 bool bounds(int k,int sign,double &a,double &b){
  double x=C[k].x,y=sign*C[k].y;
  a=max(a,tangent(x,y)); b=max(b,tangent(n-x,y-sign*dy));
  return isfinite(a)&&isfinite(b);
 }
 // Find the least continuous tent for this side. Every collision forces a whole disk.
 bool closure(int sign,double &a,double &b,double &xc){
  unsigned used=0;P p{double(n)*.5,dy*.5};
  for(int it=0;it<=m;it++){
   int k=0;
   while(k<m&&((used&(1u<<k))||(!hits({0,0},p,k,it>0)&&!hits(D,p,k,it>0))))++k;
   if(k==m)return true;
   z.forced++;used|=1u<<k;
   if(!bounds(k,sign,a,b))return false;
   assert(a+b>0);
   xc=(sign*dy+n*b)/(a+b);
   if(xc*a>n*.5+1e-8)return false;
   p={xc,sign*xc*a};
  }
  assert(false);return false;
 }
 // On each integer layer jump directly to the next possible height.
 bool layer(int j,int sign,double a,double b,bool canStop){
  ++z.layers;double x=j;
  double low=max(a*x,sign*dy+b*(n-x));
  if(canStop&&!possible({x,sign*low}))return false;
  double off=sign*q*x;
  for(int it=0;it<=m;it++){
   double y=off+h*ceil((low-off)/h-1e-9);
   if(y>n*.5)break;
   P p{x,sign*y};z.points++;
   if(!useful(p))break;
   int k=block(p);
   if(k<0){keep(p);break;}
   if(!bounds(k,sign,a,b))break;
   low=max({y+h,a*x,sign*dy+b*(n-x)});
  }
  return true;
 }
 void layers(int variant){
  for(int sign:{1,-1}){
   double a=sign*g,b=-a,xc=n*.5;
   if(variant&&!closure(sign,a,b,xc))continue;
   if(variant==2&&!possible({xc,sign*a*xc}))continue;
   int l=int(floor(xc)),r=l+1;
   while(l>=1||r<n){
    if(l>=1){if(!layer(l,sign,a,b,variant==2))l=0;else l--;if(goal==FIRST&&z.p.x>0)return;}
    if(r<n){if(!layer(r,sign,a,b,variant==2))r=n;else r++;if(goal==FIRST&&z.p.x>0)return;}
   }
  }
 }
 // Rectangle bound for d +/- cot(theta)*det. d is strictly concave.
 bool tilePossible(double l,double r,double b,double t){
  double u=abs(z.cot);
  for(int i=0;i<(u>0?2:1);i++){
   double a=n+u*dy,c=dy-u*n;
   double x=clamp(.5*a,l,r),y=clamp(.5*c,b,t);
   if(x*(a-x)+y*(c-y)<-1e-6)return false;
   u=-u;
  }
  if(goal==LENGTH&&z.p.x>0){
   // The shortest broken line via a box is direct if the chord intersects.
   // Otherwise it touches the nearest horizontal side, by vertical monotonicity.
   double y;
   if(b>max(g*l,g*r))y=b;
   else if(t<min(g*l,g*r))y=t;
   else return true;
   double x=clamp(n*abs(y)/(abs(y)+abs(y-dy)),l,r);
   P p{x,y};
   if(norm(p)+norm(D-p)>z.length+1e-8)return false;
  }
  return true;
 }
 bool tree(int l,int r,int lo,int hi){
  ++z.tiles;
  double b=step*lo,t=step*hi;
  if(!tilePossible(l,r,b,t))return false;
  if((r-l+1)*(hi-lo+1)<=16){
   for(int i=l;i<=r;i++){
    double off=q*i;
    for(double y=off+h*ceil((b-off)/h);y<=t;y+=h)if(test({double(i),y}))return true;
   }
   return false;
  }
  P p{double(l),b},v{double(r),t},u{double(l),t},w{double(r),b};
  for(int k=0;k<m;k++)for(P f:{P{0,0},D})
   if(hits(f,p,k)&&hits(f,v,k)&&hits(f,u,k)&&hits(f,w,k))return false;
  if((r-l>=t-b&&r>l)||lo==hi){
   int j=(l+r)/2;
   return tree(l,j,lo,hi)||tree(j+1,r,lo,hi);
  }
  int j=lo+(hi-lo)/2;
  return dy>b+t?(tree(l,r,j+1,hi)||tree(l,r,lo,j)):(tree(l,r,lo,j)||tree(l,r,j+1,hi));
 }
 static double rad(int i,int base){double a=1,v=0;for(;i;i/=base){a/=base;v+=(i%base)*a;}return v;}
 void spatial(bool halton){
  if(halton){
   for(int i=1;i<=20;i++){
    double x=round(n*rad(i,2)),y=q*x+h*round((n*(rad(i,3)-.5)-q*x)/h);
    if(abs(y)<=n*.5&&test({x,y}))return;
   }
  }else{
   int s=(g-q>=0?1:-1);
   for(int j=n/2;j;j/=2){
    P a{double(j),j*(q+s*h)};
    if((abs(dy-a.y)<=n*.5&&test(D-a))||(abs(a.y)<=n*.5&&test(a)))return;
   }
  }
  int end=int(floor(.5*n/step));tree(1,n-1,-end,end);
 }
 Answer solve(int k){
  z={};goal=k<=2?FIRST:(k>=8?LENGTH:ANGLE);
  if(k==0||k==1||k==3||k==8)spatial(k!=1);
  else if(k==7&&thetaCot>0){
   z.cot=thetaCot;layers(2);
   if(z.p.x<0){z.restart=true;z.cot=0;layers(2);}
  }else layers(k==4?0:k==5?1:2);
  return z;
 }
};
const vector<string> methods={"HaltonFirst","DyadicFirst","LayerFirst","TreeAngle","RowAngle","ClosureAngle","LayerAngle","PaperAngle","TreeLength","LayerLength"};
