import unittest
from unittest.mock import patch
import solver


class Routing(unittest.TestCase):
    def test_general(self):
        with patch.object(solver, 'execute', side_effect=AssertionError), patch.object(solver, 'infer', return_value='ok') as model:
            for request in [dict(prompt='Ask: print(1)'), dict(prompt='print(1)', mode='General Assistant')]:
                self.assertEqual(solver.solve(request), 'ok')
                self.assertEqual(model.call_args.args[0][-1]['content'], 'print(1)')
            with self.assertRaises(ValueError):
                solver.solve(dict(prompt='ask: '))

    def test_guest(self):
        self.assertEqual(solver.solve(dict(prompt='fix = 2\nwhile fix:\n    print(fix)\n    fix -= 1')), '2\n1\n')
        block='~~~python\nprint(6)\n~~~'
        self.assertEqual(solver.solve(dict(prompt=block+'\nA. 1\nE. 6')), 'E. 6')
        with patch.object(solver, 'infer', return_value='explained') as model:
            self.assertEqual(solver.solve(dict(prompt='Explain this:\n'+block, speed='Fast')), 'explained')
            self.assertIn('Observed execution:\n6', model.call_args.args[0][-1]['content'])


if __name__ == '__main__':
    unittest.main()
