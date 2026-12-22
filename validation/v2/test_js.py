"""macOS JavaScriptCore with mock DOM, no browser or network."""
import ctypes as c,json,csv
from pathlib import Path
lib=c.CDLL('/System/Library/Frameworks/JavaScriptCore.framework/JavaScriptCore')
P=c.c_void_p
def fn(n,ret,*args):
 f=getattr(lib,n);f.restype=ret;f.argtypes=args;return f
ctx=fn('JSGlobalContextCreate',P,P)(None)
def evaluate(js):
 s=fn('JSStringCreateWithUTF8CString',P,c.c_char_p)(js.encode())
 ex=P()
 val=fn('JSEvaluateScript',P,P,P,P,P,c.c_int,P)(ctx,s,None,None,1,c.byref(ex))
 st=fn('JSValueToStringCopy',P,P,P,P)(ctx,ex.value or val,None)
 buf=c.create_string_buffer(3000000)
 fn('JSStringGetUTF8CString',c.c_size_t,P,P,c.c_size_t)(st,buf,len(buf))
 assert not ex.value,buf.value
 return buf.value.decode()
js=Path('simulator.html').read_text().split('<script>')[1].split('</script>')[0]
mock="""const nodes={},document={getElementById:id=>nodes[id]??={value:id=='method'?'G':2,children:[],getContext:()=>new Proxy({},{get:()=>()=>{}}),getBoundingClientRect:()=>({left:0,top:0,width:700,height:700})}},setTimeout=f=>f();
"""
evaluate(mock+js)
print(evaluate("""$('go').onclick();$('bad').onclick();if(results.G.p)throw Error('failure');$('clear').onclick();
$('edit').selectedIndex=1;canvas.onclick({clientX:150,clientY:350});
$('edit').selectedIndex=2;canvas.onclick({clientX:650,clientY:350});
$('edit').selectedIndex=0;canvas.onclick({clientX:350,clientY:350});
if(S[0]!=2||G[0]!=12||B.length!=1||!results.G.p||rmse(results.G.p,0,0,0)>1e-8||rmse(results.G.p,2,1,3)<=0)throw Error('edit');
$('v2').oninput();$('good').onclick();'controls PASS'"""))
cases=[[json.loads(r['goal']),json.loads(r['boxes'])] for r in csv.DictReader(open('../v1/manifest.csv'))]
rows=list(csv.DictReader(open('data/routes.csv')))
res=json.loads(evaluate("JSON.stringify("+json.dumps(cases)+".flatMap(([g,b])=>{G=g;B=b;return methods.map(m=>{let r=plan(m);return [r.p,r.trace.length]})}))"))
assert len(res)==len(rows)==9000
for j in range(6):
 pairs=list(zip(res[j::6],rows[j::6]))
 assert all(bool(p)==bool(json.loads(r['path'])) for (p,n),r in pairs)
 print(rows[j]['method'],'feasibility matches 1500, route differences',sum(p!=json.loads(r['path']) for (p,n),r in pairs),'check differences',sum(n!=int(r['checks']) for (p,n),r in pairs))
