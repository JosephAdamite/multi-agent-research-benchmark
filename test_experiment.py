import json
import unittest
from model import Model
from experiment import run, score, CONDITIONS

class TestBenchmark(unittest.TestCase):
    def test_scoring(self):
        expected={'answer':'yes','citations':['A','B']}
        self.assertTrue(score(json.dumps(expected),expected)['correct'])
        self.assertFalse(score('{"answer":"yes","citations":["A"]}',expected)['correct'])
        self.assertFalse(score('{"answer":"no","citations":["A","B"]}',expected)['correct'])
        self.assertFalse(score('malformed',expected)['correct'])
        self.assertFalse(score('{"answer":"yes","citations":[[]]}',expected)['correct'])
    def test_calls_and_categories(self):
        model=Model('mock')
        result=run(model,24)
        self.assertEqual(len(result['trials']),24*len(CONDITIONS))
        self.assertEqual(model.calls,24*7)
        self.assertTrue(all(r['correct'] for r in result['trials']))
        self.assertEqual(result['metrics']['single']['calls_per_case'],1)
        self.assertEqual(result['metrics']['single_review']['calls_per_case'],3)
        self.assertEqual(result['metrics']['specialists']['calls_per_case'],3)
        self.assertEqual(len(result['metrics']['single']['by_kind']),4)
if __name__=='__main__':
    unittest.main()
