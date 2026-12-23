struct Node{double g=1e50;int par=-1;bool done=false;int stamp=0;};
struct Entry{double f,g;int k;bool operator<(Entry a)const{return f!=a.f?f>a.f:g<a.g;}};
void grid(int mode){
 int side=N+1,start=N/2,goal=N*side+N/2+int(G.y);
 static vector<Node> a(side*side);static int gen=0;++gen;
 auto touch=[&](int j){if(a[j].stamp!=gen)a[j]={1e50,-1,false,gen};};priority_queue<Entry> q;
 auto pt=[&](int i){return P{double(i/side),double(i%side-N/2)};};
 auto h=[&](P p){P d=G-p;double x=abs(d.x),y=abs(d.y);return mode==4?0.:(mode==1||mode==3)?norm(d):(mode==2?1.5:1.)*(max(x,y)+.4142135623730951*min(x,y));};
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
   saved=path;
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
