#pragma once
#include "solver.hpp"
#include <random>
#include <iomanip>
#include <map>
using Clock=chrono::steady_clock;
double micros(Clock::time_point t){return chrono::duration<double,micro>(Clock::now()-t).count();}
enum Search {V6,Htree,H1tree,H4tree,H20tree,H1V,H4V,H20V,Open,Tree,Dyadic,Uniform,Column,One,Only,Angle,TA,Rows,Close,Length,TL,Cap,Num};
const vector<string> labels={"V6","HaltonTree","H1Tree","H4Tree","H20Tree","H1V6","H4V6","H20V6","OpenMix","Tree","DyadicTree","UniformTree","ColumnTree","TangentTree","H20only","V6Angle","HaltonTreeAngle","LayerScanAngle","ClosureAngle","V6Length","HaltonTreeLength","CapRestartAngle"};
struct Probes{
 P hal[20],col[20],uni[20];
 Probes(int n){
  mt19937 rng(20270129);uniform_int_distribution<int> dx(1,n-1),dy(-n/2,n/2);
  for(int i=0;i<20;i++){
   hal[i]={round(n*Problem::rad(i+1,2)),round(n*(Problem::rad(i+1,3)-.5))};
   col[i]={n*.5,round(n*(Problem::rad(i+1,2)-.5))};
   uni[i]={double(dx(rng)),double(dy(rng))};
  }
 }
};
inline Answer call(Problem &p,int k,const Probes &cache){
 switch(k){
 case V6:return p.solve(2);
 case Htree:return p.solve(0);
 case Dyadic:return p.solve(1);
 case Angle:return p.solve(6);
 case TA:return p.solve(3);
 case Rows:return p.solve(4);
 case Close:return p.solve(5);
 case Length:return p.solve(9);
 case TL:return p.solve(8);
 case Cap:return p.solve(7);
 }
 p.z={};p.goal=FIRST;
 if(k==One){
  int j=0;while(j<p.m&&!p.hits({0,0},p.D,j))++j;assert(j<p.m);
  for(int sign:{1,-1}){
   double a=sign*p.g,b=-a;
   if(!p.bounds(j,sign,a,b))continue;
   double xc=(sign*p.dy+p.n*b)/(a+b);
   for(int x:{int(floor(xc)),int(floor(xc))+1})if(x>0&&x<p.n){
    double y=ceil(max(a*x,sign*p.dy+b*(p.n-x))-1e-9);
    if(abs(y)<=p.n*.5&&p.test({double(x),sign*y}))return p.z;
   }
  }
 }else if(k!=Tree){
  int budget=k==H1tree||k==H1V?1:k==H4tree||k==H4V?4:k==Open?(p.width==12?4:0):20;
  auto probe=k==Uniform?cache.uni:k==Column?cache.col:cache.hal;
  for(int i=0;i<budget;++i)if(p.test(probe[i]))return p.z;
 }
 if(k==H1V||k==H4V||k==H20V||k==Open)p.layers(2);
 else if(k!=Only)p.tree(1,p.n-1,-p.n/2,p.n/2);
 return p.z;
}
