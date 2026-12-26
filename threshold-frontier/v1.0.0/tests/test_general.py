import sys,unittest,json,math,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from threshold_frontier import read_csv,audit
R=Path(__file__).resolve().parents[1]
class GeneralTests(unittest.TestCase):
    def test_examples(self):
        for name,l,u in [('manufacturing',10,65),('water_monitoring',20,130),('laboratory_quality',4,20),('photovoltaics',200,1300)]:
            a=audit(read_csv(R/'examples'/f'{name}.csv'),l,u,.5,2,.5,'user units',.1)
            self.assertTrue(a['curve_complete']);self.assertEqual(a['contrast_units'],'user units')
            g,h=a['models'];self.assertLessEqual(g['worst_margin_at_error'],h['worst_margin_at_error']+1e-12)
            # A finer group partition cannot lower the first-loss radius.
            for x,y in zip(g['curve'],h['curve']):
                if y['radius'] is not None:self.assertIsNotNone(x['radius']);self.assertLessEqual(x['radius'],y['radius']+1e-12)
                if x['radius'] is None:self.assertIsNone(y['radius'])
            # Zero budget cannot change a strictly positive nominal target margin.
            self.assertIsNone(g['curve'][0]['radius']);self.assertIsNone(h['curve'][0]['radius'])
    def test_unit_scaling(self):
        rows=read_csv(R/'examples'/'photovoltaics.csv')
        a=audit(rows,200,1300,.5,2,.5,'pp',.1)
        b=audit([(x*2,y*3,z) for x,y,z in rows],400,2600,.5,2,.5,'arbitrary',.1)
        for x,y in zip(a['models'],b['models']):
            self.assertEqual(x['certificate']['radius'],y['certificate']['radius'])
            self.assertAlmostEqual(3*x['worst_margin_at_error'],y['worst_margin_at_error'])
    def test_negative_nominal(self):
        a=audit([(10,-1,'a'),(11,-4,'a'),(20,8,'a')],10,20,.5,1,0,'units',.1)
        self.assertLess(a['nominal_contrast'],0)
        self.assertEqual(a['models'][0]['certificate']['status'],'open_infimum')
    def test_invalid(self):
        rows=read_csv(R/'examples'/'photovoltaics.csv')
        for args in [(0,100,.5,1,.5),(200,100,.5,1,.5),(200,1300,1,1,.5),(200,1300,.5,-1,.5),(200,1300,.5,1,1.1)]:
            with self.assertRaises(ValueError):audit(rows,*args,error=.1)
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'bad.csv';p.write_text('measurement,contrast,group\nNaN,1,a\n')
            with self.assertRaises(ValueError):read_csv(p)
    def test_cap_zero(self):
        r=audit([(10,1,'x'),(15,2,'x')],10,20,0,3,0,'unit',0)
        self.assertEqual(r['effective_budget'],2);self.assertIsNone(r['models'][0]['certificate']['radius'])
if __name__=='__main__':unittest.main()
