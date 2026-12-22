"""Forward-only 7 x 7 lattice benchmark. Coordinates in 0.2 m units."""
from functools import lru_cache
from math import hypot,dist,radians,inf
from itertools import count
from heapq import heappush, heappop

S = (0,0)
NODES = tuple((x,y) for x in range(0,13,2) for y in range(-6,7,2))
METHODS = ('A','C','D','E','F','D+','E+','G','Pick','H','H0','PickNoSplit','PickZero')

def delta(a,b): return b[0]-a[0],b[1]-a[1]
def dot(v,w): return v[0]*w[0]+v[1]*w[1]
def turning(v,w): return v[0]*w[1]!=v[1]*w[0]

def clearance(a,b,c):
    v,w = delta(a,b),delta(a,c)
    t = max(0,min(1,dot(w,v)/dot(v,v)))
    return .2*hypot(w[0]-t*v[0],w[1]-t*v[1])

def merge(path):
    out = []
    for p in path:
        if len(out)>1 and not turning(delta(*out[-2:]),delta(out[-1],p)):
            out.pop()
        out.append(p)
    return out

def length(path):
    return .2*sum(dist(a,b) for a,b in zip(path,path[1:]))

def score(path,sd=3.0):
    """First-order MSE in square metres including setup, fixed starting heading."""
    g = path[-1]
    total = (.2*radians(1)*dist(S,g))**2
    d = (1,0)
    for a,b in zip(path,path[1:]):
        v = delta(a,b)
        total += (.004*hypot(*v))**2
        if turning(d,v): total += (.2*radians(sd)*dist(a,g))**2
        d = v
    return total

@lru_cache(None)
def candidates(a,g,mid):
    x,y = delta(a,g)
    if x<4: return ()
    if mid:
        pts = [p for p in NODES if a[0]<p[0]<g[0]]
        return tuple(sorted(pts,key=lambda p:((2*p[0]-a[0]-g[0])**2+
                                              (2*p[1]-a[1]-g[1])**2,p))[:2])
    if not y: return ()
    dy = 2 if y>0 else -2
    return tuple(dict.fromkeys([(a[0]+2,a[1]+dy),(g[0]-2,g[1]-dy)]))

@lru_cache(None)
def successors(a,g,near):
    return [(b,delta(a,b),dist(a,b),dist(b,g)) for b in NODES
            if (a[0]<b[0]<g[0] or b==g)
            and (not near or (b[0]==a[0]+2 and abs(b[1]-a[1])<=2))]

def solve(g,boxes,method,radius=.55,sd=3.0):
    """Return merged path or None, exit label, distinct checks, all calls, expanded states."""
    assert method in METHODS
    by_error = method in ('H','H0')
    use_pick = method in ('Pick','PickNoSplit','PickZero','H')
    cache = {}
    calls = expanded = 0
    def clear(a,b):
        nonlocal calls
        calls+=1
        if (a,b) not in cache:
            cache[a,b] = all(clearance(a,b,c)>=radius for c in boxes)
        return cache[a,b]
    def done(path,kind):
        return merge(path) if path else None,kind,len(cache),calls,expanded,path
    def link(path,d):
        a = path[-1]
        valid = []
        if dot(d,delta(a,g))>0 and clear(a,g):
            if not use_pick: return path+[g],'direct'
            valid.append((path+[g],'direct'))
        if method not in ('D','D+'):
            for p in candidates(a,g,method in ('E','E+')):
                u,v = delta(a,p),delta(p,g)
                if dot(d,u)<=0 or dot(u,v)<=0: continue
                if clear(a,p) and clear(p,g):
                    if not use_pick: return path+[p,g],'shot'
                    valid.append((path+[p,g],'shot'))
        if valid:
            return min(valid,key=lambda item:score(merge(item[0]),sd))
        return None
    seq = count()
    first = (S,(1,0))
    best = {first:0.0}
    q = [(0.,next(seq),0.,first,[S])]
    while q:
        _,_,cost,state,path = heappop(q)
        if cost>best[state]: continue
        a,d = state
        if a==g: return done(path,'search')
        if method in ('D+','E+','G','Pick','PickNoSplit','PickZero','H') or (a==S and method in ('D','E','F')):
            hit = link(path,d)
            if hit:
                result,kind = hit
                return done(result,kind if a==S else 'inner_'+kind)
        expanded+=1
        for b,v,L,h in successors(a,g,method=='A'):
            if dot(d,v)<=0: continue
            if method in ('PickNoSplit','PickZero') and a!=S and not turning(d,v): continue
            if method=='PickZero': h=0
            if by_error:
                # Full straight runs are single actions. The first leg may be straight ahead.
                if a!=S and not turning(d,v): continue
                new = cost+(.004*L)**2
                if turning(d,v): new += (.2*radians(sd)*dist(a,g))**2
                h=0
            else: new=cost+L
            if new>=best.get((b,v),inf) or not clear(a,b): continue
            best[b,v] = new
            heappush(q,(new+h,next(seq),new,(b,v),path+[b]))
    return done(None,'no_route')
