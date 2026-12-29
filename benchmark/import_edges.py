#!/usr/bin/env python3
"""Import user-downloaded real structural edges from CSV/gzip CSV, Feather or Parquet.
Explicit column mapping; no automatically inferred transmitter signs or weights.
"""
from collections import Counter
from pathlib import Path
import argparse,csv,gzip
from decimal import Decimal,InvalidOperation
from prepare import sha,write_graph

def rows(path,columns):
    if path.suffix.lower() in ('.parquet','.feather','.arrow'):
        import pyarrow as pa
        import pyarrow.parquet as pq
        import pyarrow.ipc as ipc
        if path.suffix.lower()=='.parquet':
            for b in pq.ParquetFile(path).iter_batches(columns=columns):
                yield from zip(*(c.to_pylist() for c in b.columns))
        else:
            with pa.memory_map(str(path),'r') as f:
                reader=ipc.open_file(f)
                idx=[reader.schema.get_field_index(c) for c in columns]
                if min(idx)<0:raise ValueError('Missing required column')
                for i in range(reader.num_record_batches):
                    b=reader.get_batch(i);yield from zip(*(b.column(j).to_pylist() for j in idx))
    else:
        op=gzip.open if path.suffix.lower()=='.gz' else open
        with op(path,'rt',encoding='utf-8-sig',newline='') as f:
            r=csv.DictReader(f)
            if not r.fieldnames or not set(columns)<=set(r.fieldnames):raise ValueError('Missing required CSV columns: '+str(columns))
            for x in r:yield tuple(x[c] for c in columns)

def convert(path,columns,max_nodes,max_edges,binary=False):
    nodes=set();edges=Counter();seen=0
    for a,b,w in rows(path,columns):
        if a is None or b is None or w is None or isinstance(a,float) or isinstance(b,float):raise ValueError('Missing or floating-point identifiers (use strings or integers)')
        a,b=str(a).strip(),str(b).strip()
        if not a or not b or len(a)>128 or len(b)>128:raise ValueError('Invalid ID')
        try:v=Decimal(str(w))
        except InvalidOperation as e:raise ValueError('Invalid weight') from e
        if not v.is_finite() or v<=0:raise ValueError('Weights must be finite and positive')
        if not binary and (v!=v.to_integral_value() or v>1_000_000):raise ValueError('Integer counts required; explicitly choose --binary for non-integer positive weights')
        if binary:edges[a,b]=1
        else:edges[a,b]+=int(v)
        seen+=1;nodes.update((a,b))
        if len(nodes)>max_nodes or len(edges)>max_edges or seen>max_edges*10:raise ValueError('Graph exceeds explicit bounds; export a bounded circuit instead')
    return nodes,edges

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--edges',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--dataset',required=True);p.add_argument('--source-url',required=True);p.add_argument('--columns',nargs=3,default=['source','target','weight']);p.add_argument('--max-nodes',type=int,default=200000);p.add_argument('--max-edges',type=int,default=2000000);p.add_argument('--binary',action='store_true');p.add_argument('--stimulus-id',action='append');a=p.parse_args()
    if not a.source_url.startswith('https://') or not (1<=a.max_nodes<=2000000) or not (1<=a.max_edges<=30000000) or len(set(a.columns))!=3:p.error('Invalid URL, limits or duplicate columns')
    before=sha(a.edges);nodes,edges=convert(a.edges,a.columns,a.max_nodes,a.max_edges,a.binary)
    if sha(a.edges)!=before:raise ValueError('Source file changed during import')
    m=write_graph({'id':'user-import','label':a.dataset,'url':a.source_url,'sha256':before,'scope':'User-selected structural edge export; provenance not independently verified.'},nodes,edges,'binary presence' if a.binary else 'user-declared integer structural weights',a.out,a.stimulus_id)
    print(m)
if __name__=='__main__':main()
