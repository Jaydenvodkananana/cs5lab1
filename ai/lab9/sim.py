"""Lab 9: independent STRIPS plan simulator for Blocksworld, Logistics, Hanoi."""
from pathlib import Path
import argparse


def applicable(state, pre):
    return pre <= state


def apply(state, add, delete):
    return frozenset((state - delete) | add)


def make_action(name, args):
    p = lambda *x: tuple(x)
    if name == 'turn-on':
        (x,) = args
        pre = {p('off', x)}
        add = {p('on', x)}
        delete = {p('off', x)}
    elif name == 'pick-up':
        (x,) = args
        pre = {p('ontable', x), p('clear', x), p('handempty')}
        add = {p('holding', x)}
        delete = {p('ontable', x), p('clear', x), p('handempty')}
    elif name == 'put-down':
        (x,) = args
        pre = {p('holding', x)}
        add = {p('ontable', x), p('clear', x), p('handempty')}
        delete = {p('holding', x)}
    elif name == 'stack':
        x, y = args
        pre = {p('holding', x), p('clear', y)}
        add = {p('on', x, y), p('clear', x), p('handempty')}
        delete = {p('holding', x), p('clear', y)}
    elif name == 'unstack':
        x, y = args
        pre = {p('on', x, y), p('clear', x), p('handempty')}
        add = {p('holding', x), p('clear', y)}
        delete = {p('on', x, y), p('clear', x), p('handempty')}
    elif name.startswith('load-'):
        pkg, veh, loc = args
        pre = {p('at', veh, loc), p('at', pkg, loc)}
        add = {p('in', pkg, veh)}
        delete = {p('at', pkg, loc)}
    elif name.startswith('unload-'):
        pkg, veh, loc = args
        pre = {p('at', veh, loc), p('in', pkg, veh)}
        add = {p('at', pkg, loc)}
        delete = {p('in', pkg, veh)}
    elif name == 'drive-truck':
        truck, old, new, city = args
        pre = {p('at', truck, old), p('in-city', old, city), p('in-city', new, city)}
        add = {p('at', truck, new)}
        delete = {p('at', truck, old)}
    elif name == 'fly-airplane':
        plane, old, new = args
        pre = {p('at', plane, old)}
        add = {p('at', plane, new)}
        delete = {p('at', plane, old)}
    elif name == 'move':
        disk, old, new = args
        pre = {p('on', disk, old), p('clear', disk), p('clear', new), p('smaller', new, disk)}
        add = {p('on', disk, new), p('clear', old)}
        delete = {p('on', disk, old), p('clear', new)}
    else:
        raise ValueError('Unknown action: ' + name)
    return frozenset(pre), frozenset(add), frozenset(delete)


def parse_plan(path):
    result = []
    for line in Path(path).read_text(encoding='utf8').splitlines():
        line = line.split(';')[0].strip().strip('()')
        if line:
            parts = line.lower().split()
            result.append((parts[0], parts[1:]))
    return result


def check(init, goal, plan, verbose=True):
    state = frozenset(init)
    goal = frozenset(goal)
    for i, (name, args) in enumerate(plan):
        pre, add, delete = make_action(name, args)
        if not applicable(state, pre):
            missing = sorted(pre - state)
            if verbose:
                print(f'FAIL: {i}-r alham, ({name} {" ".join(args)}) precondition biyelegdeegui: {missing}')
            return False, state
        state = apply(state, add, delete)
        if verbose:
            print(f'{i + 1:>2}. ({name} {" ".join(args)}) -> OK')
    missing = sorted(goal - state)
    if verbose:
        print(f'RESULT: {"ZOV / VALID" if not missing else "BURUU / GOAL NOT MET"}; steps={len(plan)}')
        if missing:
            print('Missing goal facts:', missing)
    return not missing, state


def main():
    parser = argparse.ArgumentParser(description='Verify a PDDL plan against separate STRIPS rules.')
    parser.add_argument('problem', help='Problem PDDL, for example pddl/p01.pddl')
    parser.add_argument('plan', help='Plan file, for example pddl/p01.pddl.soln')
    opts = parser.parse_args()
    try:  # run from ai/lab9 (python sim.py ...)
        from local_planner import read_sexp, get_problem
    except ModuleNotFoundError:  # run from repo root (python -m ai.lab9.sim ...)
        from ai.lab9.local_planner import read_sexp, get_problem
    obj = read_sexp(Path(opts.problem).read_text(encoding='utf8'))
    data = get_problem(obj)
    init = [tuple(x) for x in data['init']]
    goal = [tuple(x) for x in data['goal']]
    valid, _ = check(init, goal, parse_plan(opts.plan))
    raise SystemExit(0 if valid else 1)


if __name__ == '__main__':
    main()
