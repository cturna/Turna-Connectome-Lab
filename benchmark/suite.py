#!/usr/bin/env python3
"""Run each verified graph through the same native CPU/CUDA kernel."""
import argparse,json,subprocess,sys
from pathlib import Path
from prepare import REGISTRY
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cpu-only',action='store_true');p.add_argument('--devices',nargs='+',default=['cuda:0','cuda:1']);p.add_argument('--copies',nargs='+',type=int,default=[1,4,16]);p.add_argument('--steps',type=int,default=500);p.add_argument('--repeats',type=int,default=5);p.add_argument('--cpu-threads',type=int,default=1);p.add_argument('--concurrent-gpus',action='store_true');p.add_argument('--arch',default='sm_86');p.add_argument('--data',type=Path,default=ROOT/'data');p.add_argument('--out',type=Path,default=ROOT/'results-local');p.add_argument('--datasets',nargs='+',choices=[x['id'] for x in REGISTRY['datasets']]);a=p.parse_args()
a.out.mkdir(parents=True,exist_ok=True);combined=[]
for spec in REGISTRY['datasets']:
    id=spec['id']
    if a.datasets and id not in a.datasets:continue
    base=a.data/id;meta=json.loads((base/'dataset.json').read_text());report=a.out/f'{id}.json'
    cmd=[sys.executable,str(ROOT/'run_benchmark.py'),'--graph',str(base/'network.graph'),'--out',str(report),'--copies',*map(str,a.copies),'--steps',str(a.steps),'--repeats',str(a.repeats),'--cpu-threads',str(a.cpu_threads),'--devices',*a.devices,'--arch',a.arch]
    if a.cpu_only:cmd.append('--cpu-only')
    if a.concurrent_gpus:cmd.append('--concurrent-gpus')
    subprocess.run(cmd,check=True);r=json.loads(report.read_text())
    if r['metadata']['graph_sha256']!=meta['graph_sha256']:raise RuntimeError('Graph checksum mismatch')
    combined.append({'dataset':meta,'benchmark':r})
(a.out/'summary.json').write_text(json.dumps({'datasets':combined},indent=2)+'\n')
print(a.out/'summary.json')
