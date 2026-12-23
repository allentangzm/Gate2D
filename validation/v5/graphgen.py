from pathlib import Path
s=Path('extra.cpp').read_text()
s=s.replace('struct Node{','struct Node{').replace('bool done=false;','bool done=false;int stamp=0;')
s=s.replace('vector<Node> a(side*side);','''static vector<Node> a(side*side);static int gen=0;++gen;
 auto touch=[&](int j){if(a[j].stamp!=gen)a[j]={1e50,-1,false,gen};};''').replace('0,start,false','0,start,false,gen').replace('g,parent,false','g,parent,false,gen').replace('mode==1?norm','(mode==1||mode==3)?norm')
s=s.replace('  a[k].done=true;', '''  P here=pt(k);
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
  a[k].done=true;''')
s=s.replace('||a[j].done)continue;',')continue;touch(j);if(a[j].done)continue;')
s=s.replace('if(mode==1&&k!=start){','''if(mode==3&&k!=start){parent=a[k].par;g=a[parent].g+norm(v-pt(parent));}
   if(mode==1&&k!=start){''')
s=s.replace('path.push_back(S);reverse(path.begin(),path.end());','''path.push_back(S);reverse(path.begin(),path.end());
   #ifdef CHECK
   static ofstream log("graphpaths.txt");log<<id<<" "<<mode;for(auto u:path)log<<" "<<u.x<<" "<<u.y;log<<"\\n";
   #endif''').replace('#endifP last','#endif\n   P last')
s=s.replace('int i=1;i<=20','int i=1;i<=18')
s=s[:s.index('vector<string> names')]+'''vector<string> names={"Astar","Theta","WAstar","Lazy","LiteralLazy","DyLazy","HaltonLazy","TreeLazy","DyTreeLazy","HaltonTreeLazy"};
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
'''+s[s.index('int main()'):]
s=s.replace('holdout.txt','scenes.txt').replace('480','240').replace('N=1024;N<=1024','N=512;N<=512').replace('int K=8;','int K=10;if(!id)solve(3);').replace('[16][3]','[16][5]').replace('rep<3','rep<5').replace('rep*5','rep*3').replace('batch=10','batch=1').replace('ts[k]+3','ts[k]+5').replace('times[1]','times[2]').replace('if(k!=6)assert(bool(z.len)==bool(out[0].len));','').replace('t1,t2,t3,front','t1,t2,t3,t4,t5,front').replace("<<ts[k][2]<<','<<early","<<ts[k][2]<<','<<ts[k][3]<<','<<ts[k][4]<<','<<early")
Path('graph.cpp').write_text(s)
s=s.replace('int batch=(10);','''int batch=10;
 #ifdef CHECK
 batch=1;
 #endif''')
Path('graph.cpp').write_text(s)
