"""Optional. python3 figures.py --source baseline --out runs/overview.png"""
import argparse,csv
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

def read(root,file):
    with (root/file).open(newline='') as f: return list(csv.DictReader(f))

def plot(root,out):
    if out.exists(): raise FileExistsError(out)
    out.parent.mkdir(exist_ok=True,parents=True)
    plan={r['method']:r for r in read(root,'main/planning.csv') if r['subset']=='blocked' and r['box_count']=='2'}
    sims=read(root,'main/execution.csv')
    ref={r['method']:r for r in sims if r['mode']=='reference' and r['sd']=='3'}
    scale=[r for r in read(root,'scaling/scaling.csv') if r['n']=='7' and r['subset']=='all']
    ink,teal,red,grey='#153650','#037d75','#ad4b21','#557085'
    methods=['D+','E+','G','H','H0']
    colors=[grey,grey,teal,red,ink]
    plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,
                         'axes.spines.left':False,'axes.spines.bottom':False,'text.color':ink,
                         'xtick.color':grey,'ytick.color':ink,'font.size':11})
    fig,axes=plt.subplots(1,3,figsize=(14.2,5.9),gridspec_kw={'width_ratios':[1.05,1,1.1]})
    fig.subplots_adjust(top=.69,bottom=.25,wspace=.31,left=.065,right=.965)
    fig.text(.045,.925,'THE 90° GATE    /    PLANAR SIMULATION',size=10,weight='bold',color=teal)
    fig.text(.045,.827,'Fewer checks do not guarantee a smaller endpoint error',size=22,weight='bold')
    for ax,t,st in zip(axes,['Clearance checks','Endpoint RMSE','Checks saved by G vs D+'],
                       ['1,004 blocked two-box layouts','961 solved layouts × 256 walks','120 layouts per box count, 7 × 7 grid']):
        ax.set_title(t,loc='left',weight='bold',pad=25,size=13)
        ax.text(0,1.024,st,transform=ax.transAxes,size=9.4,color=grey)
        ax.tick_params(length=0,pad=6)
    for ax,key,data,xlim in [(axes[0],'checks',plan,118),(axes[1],'rmse_cm',ref,18.3)]:
        vals=[float(data[m][key]) for m in methods]
        ax.barh(methods,vals,color=colors,height=.56)
        ax.set_xlim(0,xlim)
        ax.invert_yaxis()
        ax.set_xticks([0,25,50,75,100] if key=='checks' else [0,5,10,15])
        ax.set_axisbelow(True)
        ax.grid(axis='x',color='#edf0f1')
        for i,v in enumerate(vals): ax.text(v+xlim*.024,i,f'{v:.2f}',va='center',size=10,weight='bold')
        ax.set_xlabel('Mean per layout' if key=='checks' else 'Centimetres',color=grey,labelpad=9)
    a=axes[2]
    y=[]
    for k in range(1,5):
        d={r['method']:float(r['checks']) for r in scale if int(r['box_count'])==k}
        y.append(100*(1-d['G']/d['D+']))
    a.plot(range(1,5),y,'o-',lw=2.5,color=teal)
    a.set(xticks=[1,2,3,4],xlim=(.65,4.35),ylim=(0,40))
    a.set_xlabel('Boxes per layout',color=grey,labelpad=9)
    a.yaxis.set_major_formatter(PercentFormatter(100,0))
    a.grid(axis='y',color='#edf0f1')
    for k,v in enumerate(y,1): a.text(k,v+2,f'{v:.1f}%',color=teal,weight='bold',ha='center',size=10)
    fig.text(.045,.106,'D+  direct     E+  midpoint     G  lattice     H  error-aware lattice     H0  full error-cost search',size=11,weight='bold')
    fig.text(.045,.049,'Assumed SDs: distance 2%, setup 1°, turns 3°. No robot measurements. The clutter sweep uses a separate sample, including direct paths.',color=grey,size=10)
    fig.savefig(out,dpi=160)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    plot(args.source,args.out)
