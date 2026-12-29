#!/usr/bin/env python3
import json, tempfile, subprocess, unittest
from pathlib import Path
import numpy as np
from prepare import worm,binary_matrix,gexf,acquire,write_graph
from import_edges import convert
from plots import simulate
ROOT=Path(__file__).resolve().parent
class TestLab(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t=tempfile.TemporaryDirectory();cls.p=Path(cls.t.name);cls.exe=cls.p/'native'
        subprocess.run(['g++','-O3','-std=c++17','-Wall','-Wextra','-fopenmp',str(ROOT/'neuro_bench.cpp'),'-o',str(cls.exe)],check=True)
    @classmethod
    def tearDownClass(cls):cls.t.cleanup()
    def file(self,name,data):p=self.p/name;p.write_text(data);return p
    def test_worm_polyadic(self):
        n,e,u=worm(self.file('w.json','[{"pre":"A","post":["B","C","B"]}]'));self.assertEqual(n,{'A','B','C'});self.assertEqual(e['A','B'],2);self.assertEqual(sum(e.values()),3)
    def test_rectangular_binary(self):
        n,e,u=binary_matrix(self.file('m.txt','\tB\tC\nA\t0.2\t\nB\t0\t1.2\n'));self.assertEqual(n,{'A','B','C'});self.assertEqual(e,{('A','B'):1,('B','C'):1})
    def test_gexf_directed(self):
        xml='<gexf xmlns="http://www.gexf.net/1.3"><graph defaultedgetype="directed"><nodes><node id="a"/><node id="b"/></nodes><edges><edge source="a" target="b" weight="3"/></edges></graph></gexf>'
        n,e,u=gexf(self.file('g.gexf',xml));self.assertEqual(e,{('a','b'):3})
    def test_integrity(self):
        self.file('wrong','a');spec={'id':'wrong','file':'wrong','sha256':'0'*64}
        with self.assertRaisesRegex(ValueError,'Checksum mismatch'):acquire(spec,self.p,False)
    def test_generic_exact_ids_and_aggregate(self):
        n,e=convert(self.file('a.csv','source,target,weight\n9007199254740993,9007199254740994,2\n9007199254740993,9007199254740994,3\n'),['source','target','weight'],10,10)
        self.assertEqual(e,{('9007199254740993','9007199254740994'):5});self.assertEqual(len(n),2)
    def test_invalid_and_bounds(self):
        p=self.file('bad.csv','source,target,weight\nA,B,0.2\n')
        with self.assertRaises(ValueError):convert(p,['source','target','weight'],10,10)
        with self.assertRaises(ValueError):convert(p,['source','target','weight'],1,10,True)
    def test_native_reference(self):
        from collections import Counter
        o=self.p/'graph';meta=write_graph({'id':'fixture','label':'fixture'},{'A','B','C'},Counter({('A','B'):2,('B','C'):1,('C','A'):1}),'count',o,['A'])
        r=json.loads(subprocess.check_output([str(self.exe),str(o/'network.graph'),'cpu','50','2','1','1'],text=True))
        counts,trace,h=simulate(3,[0],np.array([[0,1,2],[1,2,1],[2,0,1]]),50)
        self.assertEqual(r['state_digest_fnv1a64'],h);self.assertEqual(r['total_spikes'],int(counts.sum()));self.assertTrue(r['exact_cpu_reference'])
        v=json.loads((o/'viewer.json').read_text());self.assertEqual(len(v['nodes']),3);self.assertEqual(len(v['edges']),3)
    def test_no_cuda_fallback(self):
        f=self.file('tiny.graph','1 0 0\n\n');r=subprocess.run([str(self.exe),str(f),'cuda:0','2','1','1','1'],text=True,capture_output=True);self.assertNotEqual(r.returncode,0);self.assertIn('no silent CPU fallback',r.stderr)
if __name__=='__main__':unittest.main(verbosity=2)
