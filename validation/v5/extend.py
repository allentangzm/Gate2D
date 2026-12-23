from pathlib import Path
s=Path('bench.cpp').read_text()
v=s.replace('o.len=a[k].g;', 'o.len=a[k].g;').replace('return o;','return o;')
v=v.replace('path.push_back(S);reverse(path.begin(),path.end());','''path.push_back(S);reverse(path.begin(),path.end());
   static ofstream traces("traces.txt");
   int code=(N*240+id)*3+mode;
   static vector<bool> seen(1000000);
   if(!seen[code]){seen[code]=true; traces<<N<<" "<<id<<" "<<mode;
    for(P t:path)traces<<" "<<t.x<<" "<<t.y;
    traces<<"\\n";}''').replace('rep<3','rep<1').replace('k<=2?200:k<9&&k!=3?5:1','1').replace('double ts[16][3];','double ts[16][3]={};').replace('N<=1024','N<=512')
Path('trace.cpp').write_text(v)
s=s.replace('long tests','long pred=0,tests').replace(' P d=z-a',' o.pred++; P d=z-a')
s=s.replace(' if((r-l+1)', ''' // Max of dot(p,G-p)+sign*cross(p,G) over a rectangle.
 for(int sign=capped?-1:0;sign<=(capped?1:0);sign++){
  double a=G.x+sign*G.y,c=G.y-sign*G.x;
  double x=clamp(a/2,double(l),double(r)),y=clamp(c/2,double(b),double(t));
  double upper=x*(a-x)+y*(c-y);
  if(upper<0||(!sign&&upper==0))return false;
 }
 if((r-l+1)''')
s=s[:s.index('vector<string> names')]+'''double radical(int j,int base){
 double a=1.,x=0;while(j){a/=base;x+=a*(j%base);j/=base;}return x;
}
bool probe(int k){
 if(k==1||k==2)return adp(k==2);
 minstd_rand rng(20270119+id*4096+N);uniform_int_distribution<int> pick(0,(N-1)*(N+1)-1);
 for(int i=1;i<=20;i++){
  int x,y;
  if(k==3){int z=pick(rng);x=1+z/(N+1);y=z%(N+1)-N/2;}
  else if(k==4){x=round(N*radical(i,2));y=round(N*(radical(i,3)-.5));}
  else {x=N/2;y=round(N*(radical(i,2)-.5));}
  if(test(x,y))return true;
 }
 return false;
}
vector<string> names={"Tree","Literal","Dyadic","Uniform","Halton","Column","Cap","Widen"};
int front;
Out solve(int k){
 o={};capped=k>=6;front=0;
 if(k>=1&&k<=5&&probe(k))front=1;
 else if(!indexSearch()&&k==7){capped=false;indexSearch();}
 return o;
}
'''+s[s.index('int main()'):]
s=s.replace('scenes.txt','holdout.txt').replace('==240','==480').replace('id<240','id<480').replace('N=16','N=1024').replace('N<=512?16:9','8').replace('double ts[16][3];','double ts[16][3];int early[16];').replace('k<=2?200:k<9&&k!=3?5:1','10').replace('out[k]=solve(k);','out[k]=solve(k);early[k]=front;').replace('if(k<=8&&k!=7)assert(k<=2?z.len<=0||out[3].len>0:bool(z.len)==bool(out[3].len));','if(k!=6)assert(bool(z.len)==bool(out[0].len));').replace('t1,t2,t3','t1,t2,t3,front,pred').replace("<<ts[k][2]<<","<<ts[k][2]<<','<<early[k]<<','<<z.pred<<")
Path('extra.cpp').write_text(s)
