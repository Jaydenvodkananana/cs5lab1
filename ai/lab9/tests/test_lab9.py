import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from local_planner import make_task, search  # lab9 folder is on sys.path (line above)
from sim import check, parse_plan

ROOT=Path(__file__).resolve().parents[1]/'pddl'

class PlanTests(unittest.TestCase):
    def test_reference_plans(self):
        cases={'light_problem':('light_domain',1),
               'p01':('blocks_domain',4),'p02':('blocks_domain',6),
               'p03':('blocks_domain',8),'p04':('blocks_domain',10),
               'lp01':('logistics_domain',10),'lp02':('logistics_domain',18),
               'lp03':('logistics_domain',26),
               'hanoi3':('hanoi_domain',7),'hanoi4':('hanoi_domain',15)}
        for prob,(domain,length) in cases.items():
            with self.subTest(problem=prob):
                ini,go,actions=make_task(ROOT/(domain+'.pddl'), ROOT/(prob+'.pddl'))
                plan=parse_plan(ROOT/(prob+'.pddl.soln'))
                self.assertEqual(len(plan),length)
                self.assertTrue(check(ini,go,plan,False)[0])
    def test_bad_plans(self):
        ini,go,actions=make_task(ROOT/'blocks_domain.pddl',ROOT/'p01.pddl')
        self.assertFalse(check(ini,go,[('stack',['a','b'])],False)[0])
        self.assertFalse(check(ini,go,[('pick-up',['a']),('pick-up',['b'])],False)[0])
    def test_broken_domains(self):
        for n,prob in [(1,'p01'),(2,'p02'),(4,'p03')]:
            with self.subTest(broken=n):
                ini,go,actions=make_task(ROOT/f'broken{n}.pddl',ROOT/f'{prob}.pddl')
                plan,nodes,sec=search(ini,go,actions)
                self.assertIsNotNone(plan)
                self.assertFalse(check(ini,go,[(a[0],list(a[1:])) for a in plan],False)[0])
        ini,go,actions=make_task(ROOT/'broken3.pddl',ROOT/'p01.pddl')
        self.assertIsNone(search(ini,go,actions)[0])

if __name__=='__main__':
    unittest.main()
