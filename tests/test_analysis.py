import csv
import json
import hashlib
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'analysis'))
from topics import classify,normalize,strict_price
from analyze import price_data
from robustness import shift_correlation, shift_window_contrast
import pandas as pd
import numpy as np

class Tests(unittest.TestCase):
    def test_turkish_normalization(self):
        self.assertEqual(normalize('#HayatPahalılığı'),'hayatpahaliligi')
        self.assertIn('Prices',classify('#Enflasyon'))
        self.assertIn('Income/employment',classify('#AsgariÜcret'))
        self.assertIn('Housing',classify('Kira'))
        self.assertNotIn('Housing',classify('#KusursuzKiracı'))
        self.assertNotIn('Housing',classify('Kira Coin'))
        self.assertNotIn('Currency',classify('Euro 2024'))
        self.assertNotIn('Prices',classify('uygunfiyatlara ttyapılır'))
        self.assertFalse(strict_price('20 ZAM'))
        self.assertTrue(strict_price('Hayat Pahalılığı'))
        self.assertEqual(classify('Manchester United'),())
    def test_cpi(self):
        c=price_data()
        self.assertEqual(len(c),48)
        self.assertTrue(c.yoy_pct.notna().all())
        self.assertTrue(c.mom_pct.notna().all())
        self.assertAlmostEqual(float(c[(c.country=='TUR')&(c.metric=='Headline')&(c.month=='2023-06')].price_index_june22.iloc[0]),138.213531,5)
    def test_outputs(self):
        with open(ROOT/'results/summary.json',encoding='utf-8') as f:s=json.load(f)
        self.assertEqual(s['snapshots'],92549)
        self.assertEqual(s['slots'],4512953)
        self.assertEqual(s['valid_days'],730)
        with open(ROOT/'results/daily_attention.csv',encoding='utf-8') as f:d=list(csv.DictReader(f))
        self.assertEqual(len(d),730)
        self.assertEqual(sum(int(x['slots']) for x in d),s['slots'])
        self.assertTrue(all(int(x['strict'])<=int(x['economic'])<=int(x['slots']) for x in d))
        self.assertTrue(all(0<=float(x['economic_pct'])<=100 for x in d))
        self.assertTrue(all(0<=int(x['economic_distinct'])<=int(x['distinct_names'])<=int(x['slots']) for x in d))
        with open(ROOT/'results/monthly_attention.csv',encoding='utf-8') as f:m=list(csv.DictReader(f))
        self.assertEqual(len(m),24)
        self.assertTrue(all(int(x['valid_days'])==int(x['all_days']) for x in m))

    def test_raw_provenance(self):
        source=pd.read_csv(ROOT/'results/source_manifest.csv')
        ids=pd.read_csv(ROOT/'data/source_files.csv')
        self.assertEqual(len(source),24)
        self.assertEqual(set(source.file),set(ids.file))
        self.assertEqual(int(source.retained_slots.sum()),4512953)
        for r in source.itertuples():
            self.assertEqual(hashlib.sha256((ROOT/'data/raw'/r.file).read_bytes()).hexdigest(),r.sha256)
        d=pd.read_csv(ROOT/'results/daily_attention.csv')
        self.assertTrue(d.Currency.le(d.economic).all())
        np.testing.assert_allclose(d.economic_no_currency_pct,100*(d.economic-d.Currency)/d.slots,atol=0.000001)

    def test_alignment_checks(self):
        a=pd.read_csv(ROOT/'results/alignment_checks.csv')
        self.assertEqual(len(a),10)
        self.assertTrue((a.extreme.between(1,a.shifts)).all())
        self.assertTrue(np.allclose(a.reference_fraction,a.extreme/a.shifts,atol=1e-6))
        stat,count,n=shift_correlation([1,3,2,5,4],[1,3,2,5,4])
        self.assertAlmostEqual(stat,1)
        self.assertEqual((count,n),(1,5))
        stat,count,n=shift_window_contrast(np.arange(50),0)
        self.assertEqual(stat,28)
        self.assertEqual(n,50)
        broad=a[(a.check=='Post- vs pre-election window')&(a.measure=='economic_pct')].iloc[0]
        self.assertAlmostEqual(broad.statistic,1.672246,5)
        self.assertEqual(int(broad.extreme),1)
        nc=a[(a.check=='Post- vs pre-election window')&(a.measure=='economic_no_currency_pct')].iloc[0]
        self.assertAlmostEqual(nc.statistic,0.543415,5)
        self.assertEqual(int(nc.extreme),43)
        c=pd.read_csv(ROOT/'results/coding_review.csv')
        audit=pd.read_csv(ROOT/'results/audit_sample.csv')
        pd.testing.assert_frame_equal(c[audit.columns],audit,check_dtype=False)

if __name__=='__main__':unittest.main()
