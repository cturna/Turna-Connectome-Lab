#!/usr/bin/env python3
"""Recreate structural visual evidence and exact independent CPU reference."""
import argparse,json,math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.sparse import csr_matrix

BG='#0c0d13';PANEL='#161521';LIME='#c6f400';PURPLE='#bb73ff';WHITE='#eff1f4';MUTED='#bcb8c9'
def graph(path):
    with path.open() as f:
        n,m,k=map(int,f.readline().split());stim=list(map(int,f.readline().split()));edges=np.loadtxt(f, dtype=np.int64,ndmin=2)
    if len(stim)!=k or edges.shape!=(m,3):raise ValueError('Graph length mismatch')
    return n,stim,edges

def simulate(n,stim,edges,steps):
    adj=csr_matrix((edges[:,2],(edges[:,1],edges[:,0])),shape=(n,n),dtype=np.int64)
    norm=np.maximum(1,np.asarray(adj.sum(axis=1)).ravel());drive=np.zeros(n,dtype=np.int64);drive[stim]=1
    p=np.zeros(n,dtype=np.int64);v=p.copy();counts=p.copy();raster=[]
    for t in range(steps):
        u=(v*3)//4+((adj@p)*384)//norm+128*drive*(t%40<8)
        p=(u>=256).astype(np.int64);v=np.where(p,0,u);counts+=p;raster.append(int(p.sum()))
    h=14695981039346656037
    for b in np.concatenate((counts,v,p)).astype('<u4').tobytes():h=((h^b)*1099511628211)&((1<<64)-1)
    return counts,np.array(raster),f'{h:x}'

def themed(ax):
    ax.set_facecolor(PANEL);ax.tick_params(colors=MUTED,labelsize=9);ax.grid(alpha=.12,color=MUTED);ax.spines[['top','right']].set_visible(False)
    for s in ax.spines.values():s.set_color('#494454')

def main():
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=Path('benchmark/data'));p.add_argument('--report',type=Path,default=Path('benchmark/results-local/summary.json'));p.add_argument('--out',type=Path,default=Path('assets'));a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    datasets=json.loads(a.report.read_text())['datasets'];plt.style.use('dark_background')
    nplots=len(datasets);fig,axes=plt.subplots(2,nplots,figsize=(3.1*nplots,6.6),facecolor=BG,squeeze=False);fig.subplots_adjust(left=.045,right=.985,top=.84,bottom=.15,wspace=.31,hspace=.48)
    fig.suptitle('TURNA CONNECTOME LAB  /  REAL STRUCTURAL NETWORK ATLAS',color=LIME,fontsize=18,fontweight='bold',y=.96)
    fig.text(.5,.90,'Published connectivity · artificial fixed-point model · schematic indexes, NOT anatomy',ha='center',color=MUTED,fontsize=11)
    verified=[]
    for j,item in enumerate(datasets):
        m=item['dataset'];r=next(x for x in item['benchmark']['results'] if x['backend']=='cpu' and x['copies']==1)
        n,stim,e=graph(a.data/m['id']/'network.graph');counts,raster,digest=simulate(n,stim,e,r['steps']);assert digest==r['state_digest_fnv1a64'] and counts.sum()==r['total_spikes'],m['id'];verified.append({'id':m['id'],'digest':digest,'spikes':int(counts.sum()),'exact_reference':True})
        x,y=axes[:,j];themed(x);themed(y)
        x.scatter(e[:,0],e[:,1],s=max(.1,min(4,1600/len(e))),color=PURPLE,alpha=.55,rasterized=True);x.set_title(m['label']+f'\n{n:,} nodes · {len(e):,} pairs',fontsize=10,color=WHITE);x.set_xlabel('Presynaptic index',fontsize=9);x.set_ylabel('Postsynaptic index' if j==0 else '',fontsize=9);x.set_xlim(-1,n);x.set_ylim(-1,n)
        y.plot(raster,color=LIME,linewidth=1.1);y.fill_between(range(len(raster)),raster,color=PURPLE,alpha=.18);y.set_title(f'{int(counts.sum()):,} modeled spikes',fontsize=10,color=WHITE);y.set_xlabel('Simulation step',fontsize=9);y.set_ylabel('Population spikes / step' if j==0 else '',fontsize=9)
    fig.text(.045,.035,'Witvliet (2021) · Ryan (2016, comparative matrix) · Verasztó & Jasek (2025) · Winding (2023). Source records and limits in docs/DATASETS.md.',color=MUTED,fontsize=9)
    fig.savefig(a.out/'connectome-atlas.png',dpi=155);plt.close(fig)
    fig,ax=plt.subplots(1,2,figsize=(12,5.6),facecolor=BG);fig.subplots_adjust(left=.18,right=.97,top=.79,bottom=.16,wspace=.52)
    fig.suptitle('TURNA CONNECTOME LAB  /  MEASURED NATIVE PERFORMANCE',fontsize=16,color=LIME,fontweight='bold',y=.96)
    base=next(x for x in datasets[0]['benchmark']['results'] if x['backend']=='cpu');fig.text(.5,.885,f"CPU threads: {base['cpu_threads']} · {base['steps']} simulation steps · median of {base['repeats']} repeats",color=MUTED,ha='center')
    names=[x['dataset']['label'] for x in datasets];pairs=[x['dataset']['directed_pairs'] for x in datasets];idx=np.arange(len(names));themed(ax[0]);ax[0].barh(idx,pairs,color=PURPLE);ax[0].set_yticks(idx,names);ax[0].invert_yaxis();ax[0].set_xscale('log');ax[0].set_title('Real directed pairs (log scale)');ax[0].set_xlabel('Directed pairs');
    for i,v in enumerate(pairs):ax[0].text(v*1.03,i,f'{v:,}',va='center',color=WHITE,fontsize=9)
    ax[0].set_xlim(min(pairs)*.5,max(pairs)*3)
    themed(ax[1]);
    for li,item in enumerate(datasets):
        rr=sorted([x for x in item['benchmark']['results'] if x['backend']=='cpu'],key=lambda x:x['copies']);ax[1].plot([x['copies'] for x in rr],[x['edge_checks_per_s']/1e6 for x in rr],marker=['o','s','^','D','P'][li%5],color=['#c6f400','#a66cff','#78b40c','#e4bcff','#e5ff83'][li%5],label=item['dataset']['label'])
    ax[1].set_xticks(sorted({x['copies'] for d in datasets for x in d['benchmark']['results'] if x['backend']=='cpu'}));ax[1].set_title('CPU throughput by replicated load');ax[1].set_xlabel('Independent copies of each graph');ax[1].set_ylabel('Million directed pair checks/s');ax[1].legend(fontsize=8,loc='best',facecolor=PANEL)
    has_cuda=any(x['backend'].startswith('cuda:') for item in datasets for x in item['benchmark']['results']);fig.text(.18,.04,('CUDA results: see separate speedup figure. ' if has_cuda else 'CUDA: not measured in report. ')+'Graph copies are not larger biological organisms.',color=LIME,fontsize=9)
    fig.savefig(a.out/'cpu-comparison.png',dpi=155);plt.close(fig)
    if has_cuda:
        fig,ax=plt.subplots(figsize=(12,5.6),facecolor=BG);fig.subplots_adjust(left=.12,right=.96,top=.82,bottom=.18);themed(ax)
        fig.suptitle('TURNA CONNECTOME LAB / MEASURED CUDA SPEEDUP',color=LIME,fontsize=16,fontweight='bold',y=.95)
        for j,item in enumerate(datasets):
            rr=item['benchmark']['results'];gpu=sorted([x for x in rr if x['backend'].startswith('cuda:') and x.get('mode')=='sequential'],key=lambda x:x['copies'])
            for i,dev in enumerate(sorted(set(x['backend'] for x in gpu))):
                ss=[x for x in gpu if x['backend']==dev];ax.plot([x['copies'] for x in ss],[x['speedup_vs_configured_cpu'] for x in ss],marker='o',label=item['dataset']['label']+' / '+dev,linestyle='-' if i==0 else '--')
        ax.axhline(1,color=MUTED,linestyle=':');ax.set_title('Per-device speed relative to matching configured CPU runs');ax.set_xlabel('Independent graph copies');ax.set_ylabel('Speedup (×)');ax.legend(fontsize=8,ncol=2);fig.text(.12,.06,'Synchronized compute wall time, excludes data transfer; independent GPU results, not aggregate VRAM or energy.',color=MUTED,fontsize=9);fig.savefig(a.out/'cuda-comparison.png',dpi=155);plt.close(fig)
    (a.report.parent/'independent-verification.json').write_text(json.dumps(verified,indent=2)+'\n');print('Independent SciPy verification:',len(verified),'datasets')
if __name__=='__main__':main()
