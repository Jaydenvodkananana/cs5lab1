"""Run actual pyperplan for Lab 9, save official plans and benchmark tables.

Setup: python -m pip install pyperplan
Usage: python run_all.py
Optional: python run_all.py --timeout 45
"""
import argparse
import csv
import importlib.util
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent
PDDL = BASE / 'pddl'
RESULTS = BASE / 'results'
RESULTS.mkdir(exist_ok=True)


def run(domain, problem, search='bfs', heuristic=None, timeout=60):
    # Run with a temporary copy of the problem: experiments do not overwrite the reference plan.
    with tempfile.TemporaryDirectory() as tmp:
        local_problem = Path(tmp) / problem
        shutil.copy2(PDDL / problem, local_problem)
        cmd = [sys.executable, '-m', 'pyperplan', '-s', search]
        if heuristic:
            cmd += ['-H', heuristic]
        cmd += [str(PDDL / domain), str(local_problem)]
        begin = time.perf_counter()
        try:
            proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, timeout=timeout)
            elapsed = time.perf_counter() - begin
            output = proc.stdout
            solution = Path(str(local_problem) + '.soln')
            content = solution.read_text(encoding='utf8') if solution.exists() else None
            count = len([line for line in content.splitlines() if line.strip()]) if content is not None else None
            status = 'ok' if content is not None else ('no-plan' if proc.returncode == 0 else 'error')
        except subprocess.TimeoutExpired:
            elapsed = time.perf_counter() - begin
            output = 'TIMEOUT'
            content, count, status = None, None, 'timeout'
        matches = re.findall(r'(?:expanded|expansions|visited|nodes)\s*[:=]?\s*(\d+)', output, re.I)
        nodes = matches[-1] if matches else ''
        return {'status':status, 'length':count, 'seconds':round(elapsed,4),
                'nodes':nodes, 'output':output, 'soln':content}


def csv_save(path, rows, fields):
    with (RESULTS / path).open('w', newline='', encoding='utf8') as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--timeout',type=int,default=60)
    args=ap.parse_args()
    if importlib.util.find_spec('pyperplan') is None:
        print('pyperplan is not installed. Run: python -m pip install pyperplan')
        sys.exit(1)
    tests = [('light_domain.pddl','light_problem.pddl'),
             *[('blocks_domain.pddl',x+'.pddl') for x in ('p01','p02','p03','p04')],
             *[('logistics_domain.pddl',x+'.pddl') for x in ('lp01','lp02','lp03')],
             *[('hanoi_domain.pddl',x+'.pddl') for x in ('hanoi3','hanoi4')]]
    official=[]
    for dom,prob in tests:
        r=run(dom,prob,'astar','lmcut',args.timeout) if dom!='light_domain.pddl' else run(dom,prob,'bfs',None,args.timeout)
        official.append({'problem':prob,**r})
        if r['soln'] is not None:
            (PDDL / (prob + '.soln')).write_text(r['soln'],encoding='utf8')
        print(f'{prob:22} {r["status"]:10} steps={r["length"]} time={r["seconds"]}s')
    csv_save('pyperplan_plans.csv',official,['problem','status','length','seconds','nodes'])

    options=[('bfs',None),('astar','blind'),('astar','hmax'),
             ('astar','lmcut'),('astar','hff'),('gbf','hff')]
    comparison=[]
    for search,heur in options:
        row={'search':search,'heuristic':heur or '-'}
        for prob in ('p03','p04'):
            r=run('blocks_domain.pddl',prob+'.pddl',search,heur,args.timeout)
            for k in ('status','length','seconds','nodes'):
                row[prob+'_'+k]=r[k]
        print(search,heur,'p03',row.get('p03_length'),'p04',row.get('p04_length'))
        comparison.append(row)
    fields=['search','heuristic'] + [p+'_'+field for p in ('p03','p04') for field in ('status','length','seconds','nodes')]
    csv_save('pyperplan_comparison.csv',comparison,fields)

    logistics=[]
    for prob in ('lp01','lp02','lp03'):
        for search,heur in [('bfs',None),('astar','lmcut'),('gbf','hff')]:
            r=run('logistics_domain.pddl',prob+'.pddl',search,heur,args.timeout)
            logistics.append({'problem':prob,'search':search,'heuristic':heur or '-',**r})
            print('logistics',prob,search,heur,r['status'],r['length'],r['seconds'])
    csv_save('pyperplan_logistics.csv',logistics,['problem','search','heuristic','status','length','seconds','nodes'])

    broken=[]
    for n,probs in [(1,['p01']),(2,['p02']),(3,['p01','p02','p03']),(4,['p03'])]:
        for prob in probs:
            r=run(f'broken{n}.pddl',prob+'.pddl','bfs',None,args.timeout)
            if r['soln'] is not None:
                # Broken plans are stored in results, not mixed into correct problem files.
                out=RESULTS/f'broken{n}_{prob}.soln'
                out.write_text(r['soln'],encoding='utf8')
            broken.append({'change':n,'problem':prob,**r})
    csv_save('pyperplan_broken.csv',broken,['change','problem','status','length','seconds','nodes'])
    (RESULTS / 'pyperplan_run_notes.txt').write_text(
        'These CSV results were measured with the real pyperplan using run_all.py.\n'
        'All timings are machine dependent and include interpreter startup.\n',encoding='utf8')
    print('Official pyperplan outputs saved under pddl/ and results/.')


if __name__ == '__main__':
    main()
