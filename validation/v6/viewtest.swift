import Foundation
import JavaScriptCore
let js=JSContext()!
js.exceptionHandler={_,v in print(v!);exit(1)}
let src=try String(contentsOfFile:"Explorer.html",encoding:.utf8).components(separatedBy:"<script>")[1].components(separatedBy:"</script>")[0]
let mock="""
const ctx0=new Proxy({createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)})},{get:(a,b)=>a[b]||(()=>{})});
const items={scene:{value:25},cap:{value:45},plot:{getContext:()=>ctx0}};
const document={getElementById:id=>items[id]||(items[id]={}),querySelectorAll:()=>[]};
"""
let test="""
if(data.length!==360||!el('cards').innerHTML.includes('41.593'))throw Error('initial scene');
el('over').onclick();if(!el('msg').textContent.includes('excludes'))throw Error('angle');
el('cap').value=90;el('cap').oninput();if(!el('msg').textContent.includes('exists'))throw Error('slider');
el('none').onclick();if(el('cards').innerHTML!==''||!el('msg').textContent.includes('No feasible'))throw Error('none');
show(230);if(!el('cards').innerHTML.includes('40.396'))throw Error('length');
data.filter(v=>v.routes.LayerAngle[3]>=0&&v.routes.LayerAngle[3]<=45).length
"""
let val=js.evaluateScript(mock+src+test)!
print("UI logic, simulated canvas, count at 45 degrees",val);assert(val.toInt32()==215)
