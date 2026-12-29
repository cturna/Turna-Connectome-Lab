#!/usr/bin/env python3
"""Prepare verified structural graphs. No raw research data is redistributed."""
from collections import Counter
from pathlib import Path
import argparse,csv,hashlib,json,math,urllib.request,xml.etree.ElementTree as ET
from prepare_larva import prepare as prepare_fly

ROOT=Path(__file__).resolve().parent
REGISTRY=json.loads((ROOT/'datasets.json').read_text())

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def acquire(spec,source_dir,download):
    path=source_dir/spec['file'];source_dir.mkdir(parents=True,exist_ok=True)
    if not path.exists() and download:
        part=path.with_suffix(path.suffix+'.part')
        try:
            with urllib.request.urlopen(spec['url'],timeout=60) as response,part.open('wb') as f:
                while chunk:=response.read(1<<20):f.write(chunk)
            if sha(part)!=spec['sha256']:raise ValueError(f'Checksum mismatch: {spec["id"]}')
            part.replace(path)
        finally:part.unlink(missing_ok=True)
    if not path.exists():raise FileNotFoundError(f'{path}; use --download or provide original file')
    if sha(path)!=spec['sha256']:raise ValueError(f'Checksum mismatch: {path}')
    return path

def worm(path):
    data=json.loads(path.read_text());nodes=set();edges=Counter()
    for r in data:
        a=r['pre'];targets=r['post']
        if not isinstance(a,str) or not a or not isinstance(targets,list) or not all(isinstance(b,str) and b for b in targets):raise ValueError('Invalid neuron label')
        nodes.add(a)
        for b in targets:nodes.add(b);edges[a,b]+=1  # one contact entry per listed post partner, including repetition
    return nodes,edges,'postsynaptic partner entries (not unique presynaptic sites)'

def binary_matrix(path):
    with path.open(newline='') as f:
        rr=csv.reader(f,delimiter='\t');cols=next(rr)[1:];rows=set();edges=Counter()
        if len(set(cols))!=len(cols) or not all(cols):raise ValueError('Duplicate/empty column label')
        for r in rr:
            a=r[0]
            if not a or a in rows or len(r)!=len(cols)+1:raise ValueError('Invalid row')
            rows.add(a)
            for b,val in zip(cols,r[1:]):
                x=float(val or 0)
                if not math.isfinite(x) or x<0:raise ValueError('Invalid nonnegative weight')
                if x>0:edges[a,b]=1
    return rows|set(cols),edges,'binary presence of nonzero comparative matrix value; original weights not interpreted as counts'

def gexf(path):
    root=ET.parse(path).getroot();ns={'g':root.tag.split('}')[0][1:]};g=root.find('g:graph',ns)
    if g is None or g.attrib.get('defaultedgetype')!='directed':raise ValueError('Expected directed GEXF')
    nodes={x.attrib['id'] for x in g.findall('g:nodes/g:node',ns)};edges=Counter()
    for e in g.findall('g:edges/g:edge',ns):
        a,b=e.attrib['source'],e.attrib['target'];v=float(e.attrib['weight'])
        if a not in nodes or b not in nodes or not math.isfinite(v) or v<1 or v!=int(v):raise ValueError('Invalid graph edge')
        if e.attrib.get('type','directed')!='directed':raise ValueError('Mixed graph type')
        edges[a,b]+=int(v)
    return nodes,edges,'integer weights in published GEXF structural export'

def write_graph(spec,nodes,edges,unit,out,explicit_seeds=None):
    ids=sorted(nodes);index={x:i for i,x in enumerate(ids)}
    if not ids or not edges or len(ids)>2_000_000 or len(edges)>30_000_000:raise ValueError('Unsupported graph size or empty graph')
    if any(not isinstance(w,int) or not 1<=w<=1_000_000 for w in edges.values()):raise ValueError('Invalid integer weight')
    # Artificial source selection: high outgoing weight, deterministic; not a sensory stimulus claim.
    degree=Counter()
    for (a,b),w in edges.items():degree[a]+=w
    seeds=sorted(degree,key=lambda x:(-degree[x],x))[:16] if explicit_seeds is None else list(dict.fromkeys(explicit_seeds))
    if not seeds or not set(seeds)<=set(ids):raise ValueError('Stimulus ID not present')
    out.mkdir(parents=True,exist_ok=True);graph=out/'network.graph'
    with graph.open('w') as f:
        f.write(f'{len(ids)} {len(edges)} {len(seeds)}\n');f.write(' '.join(str(index[x]) for x in seeds)+'\n')
        for (a,b),w in sorted(edges.items()):f.write(f'{index[a]} {index[b]} {w}\n')
    (out/'ids.json').write_text(json.dumps(ids)+'\n')
    meta={'id':spec['id'],'label':spec['label'],'organism':spec.get('organism'),'study':spec.get('study'),'publication':spec.get('doi'),'source_url':spec.get('url'),'source_sha256':spec.get('sha256'),'scope':spec.get('scope'),'nodes':len(ids),'directed_pairs':len(edges),'sum_weights':sum(edges.values()),'weight_unit':unit,'graph_sha256':sha(graph),'stimulus_ids':seeds,'stimulus_protocol':'Artificial high-outgoing-weight source IDs; simplified unsigned fixed-point LIF, no physiology.' if explicit_seeds is None else 'Artificial explicit source selection.'}
    # Viewer is a bounded induced subgraph around the artificial sources.
    scores=Counter();seedset=set(seeds)
    for (a,b),w in edges.items():
        if a in seedset and b not in seedset:scores[b]+=w
        if b in seedset and a not in seedset:scores[a]+=w
    selected=seeds[:128]+[x for x in sorted(scores,key=lambda x:(-scores[x],x)) if x not in seedset][:max(0,128-len(seeds))]
    chosen=set(selected);v={'schema':'turna-connectome/v1','kind':'structural-subgraph','provenance':{'dataset':spec['label'],'source_url':spec.get('url') or '', 'sha256':spec.get('sha256') or '', 'license':'Consult original data license; locally derived','note':meta['scope']},'nodes':[{'id':x,'label':x,'seed':x in seedset} for x in selected],'edges':[{'source':a,'target':b,'weight':w} for (a,b),w in sorted(edges.items()) if a in chosen and b in chosen]}
    (out/'viewer.json').write_text(json.dumps(v,indent=2)+'\n')
    (out/'dataset.json').write_text(json.dumps(meta,indent=2)+'\n');return meta

def prepare(spec,source_dir,out,download=False):
    path=acquire(spec,source_dir,download)
    if spec['kind']=='fly-matrix':
        _,_,_,_,m=prepare_fly(path,out)
        (out/'larva.graph').replace(out/'network.graph');(out/'larva-viewer.json').replace(out/'viewer.json')
        m.update(id=spec['id'],label=spec['label'],organism=spec['organism'],study=spec['study'],nodes=m['neurons'],sum_weights=m['synapse_count_sum'],weight_unit='summed synaptic counts in supplied matrix',stimulus_ids=m['stimulated_ids'],stimulus_protocol='16 annotated sensory IDs, artificial drive')
        (out/'dataset.json').write_text(json.dumps(m,indent=2)+'\n');return m
    fn={'worm-json':worm,'binary-matrix':binary_matrix,'gexf':gexf}[spec['kind']]
    nodes,edges,unit=fn(path);return write_graph(spec,nodes,edges,unit,out)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--download',action='store_true');p.add_argument('--source-dir',type=Path,default=ROOT/'data/sources');p.add_argument('--out',type=Path,default=ROOT/'data');p.add_argument('--datasets',nargs='+',choices=[x['id'] for x in REGISTRY['datasets']]);a=p.parse_args()
    for s in REGISTRY['datasets']:
        if a.datasets and s['id'] not in a.datasets:continue
        m=prepare(s,a.source_dir,a.out/s['id'],a.download);print(f'{m["id"]}: {m["nodes"]:,} nodes, {m["directed_pairs"]:,} directed pairs, weight unit: {m["weight_unit"]}')
if __name__=='__main__':main()
