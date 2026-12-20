import json
import sys
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from analysis import simulate,district_frame,CORE

class Tests(unittest.TestCase):
    def test_simulation_reproducible(self):
        a,b=simulate([1,2,3,4],sizes=[5,25],repetitions=500)
        c,d=simulate([1,2,3,4],sizes=[5,25],repetitions=500)
        pd.testing.assert_frame_equal(a,c)
        np.testing.assert_array_equal(b[5],d[5])
        self.assertAlmostEqual(a.loc[0,"theoretical_se"],np.std([1,2,3,4])/np.sqrt(5))
        self.assertGreater(a.loc[0,"empirical_se"],a.loc[1,"empirical_se"])
    def test_invalid_frame(self):
        with self.assertRaises(ValueError):simulate([1,float("nan")])
    def test_core_missing_and_gender(self):
        d=pd.DataFrame({"STATCD":[1,1],"DISTCD":[101,102],"DISTNAME":["A","B"],"STATNAME":["S","S"],
                        "BLOCKS":[1,2],"VILLAGES":[3,4],"CLUSTERS":[5,6],"TOTPOPULAT":[100,None],
                        "OVERALL_LI":[70,None],"FEMALE_LIT":[60,65],"MALE_LIT":[80,75],"SCHTOT":[4,5]})
        raw,e=district_frame(d);self.assertEqual(len(e),1)
        self.assertEqual(raw.gender_gap_pp.tolist(),[20,10])
        with self.assertRaises(ValueError):district_frame(pd.concat([d,d]))
    def test_published_consistency(self):
        s=json.loads((ROOT/"results/summary.json").read_text())
        states=pd.read_csv(ROOT/"results/state_summary.csv")
        samples=pd.read_csv(ROOT/"results/sampling_summary.csv")
        self.assertEqual(states.district_rows.sum(),s["district_rows"])
        self.assertEqual(states.complete_core_n.sum(),s["eligible_core_rows"])
        self.assertEqual(len(states),s["jurisdictions"])
        self.assertEqual(s["district_rows"]-s["eligible_core_rows"],s["excluded_incomplete_core"])
        self.assertTrue(np.allclose(samples.theoretical_se,s["frame_sd"]/np.sqrt(samples.sample_size)))
        self.assertTrue(samples.empirical_se.is_monotonic_decreasing)

if __name__=="__main__":unittest.main()
