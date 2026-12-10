"""Small dependency-free STRIPS planner used for independent local validation.

It is NOT pyperplan. Planner timings here must not be submitted as pyperplan timings.
The supplied run_all.py runs the actual pyperplan once installed on the student's PC.
"""
import re
import itertools
import heapq
import time
from collections import deque
from pathlib import Path


def read_sexp(text):
    text = re.sub(r';[^\n]*', '', text).lower()
    words = re.findall(r'\(|\)|[^\s()]+', text)
    stack = []
    root = []
    current = root
    for word in words:
        if word == '(':
            child = []
            current.append(child)
            stack.append(current)
            current = child
        elif word == ')':
            if not stack:
                raise ValueError('Unmatched right parenthesis')
            current = stack.pop()
        else:
            current.append(word)
    if stack or len(root) != 1:
        raise ValueError('Unmatched parentheses or multiple expressions')
    return root[0]


def typed(tokens, default='object'):
    result = []
    pending = []
    i = 0
    while i < len(tokens):
        if tokens[i] == '-':
            if i + 1 >= len(tokens) or not pending:
                raise ValueError('Invalid typed sequence')
            result.extend((x, tokens[i + 1]) for x in pending)
            pending = []
            i += 2
        else:
            pending.append(tokens[i]); i += 1
    result.extend((x, default) for x in pending)
    return result


def conjunction(node):
    if not node:
        return []
    if node[0] == 'and':
        return node[1:]
    return [node]


def get_domain(node):
    sections = node[1:]
    assert sections[0][0] == 'domain'
    name = sections[0][1]
    parents = {'object': None}
    actions = []
    for sec in sections[1:]:
        if sec[0] == ':types':
            for typ, parent in typed(sec[1:]):
                parents[typ] = parent
        if sec[0] == ':action':
            act = {'name': sec[1]}
            for i in range(2, len(sec), 2):
                key, val = sec[i], sec[i + 1]
                if key == ':parameters': act['args'] = typed(val)
                elif key == ':precondition': act['pre'] = conjunction(val)
                elif key == ':effect': act['effects'] = conjunction(val)
            actions.append(act)
    return {'name':name,'parents':parents,'actions':actions}


def get_problem(node):
    sections = node[1:]
    assert sections[0][0] == 'problem'
    data = {'name': sections[0][1]}
    for sec in sections[1:]:
        if sec[0] == ':domain': data['domain'] = sec[1]
        elif sec[0] == ':objects': data['objects'] = typed(sec[1:])
        elif sec[0] == ':init': data['init'] = sec[1:]
        elif sec[0] == ':goal': data['goal'] = conjunction(sec[1])
    return data


def is_type(candidate, expected, parents):
    while candidate is not None:
        if candidate == expected: return True
        candidate = parents.get(candidate)
    return False


def make_task(domain_path, problem_path):
    dom = get_domain(read_sexp(Path(domain_path).read_text(encoding='utf8')))
    prob = get_problem(read_sexp(Path(problem_path).read_text(encoding='utf8')))
    if prob['domain'] != dom['name']:
        raise ValueError('Domain name does not match problem file')
    init = frozenset(map(tuple, prob['init']))
    goal = frozenset(map(tuple, prob['goal']))
    actions = []
    for act in dom['actions']:
        choices = [[obj for obj, typ in prob['objects'] if is_type(typ, ptyp, dom['parents'])]
                    for _, ptyp in act['args']]
        for args in itertools.product(*choices):
            bind = dict(zip((x for x, _ in act['args']), args))
            pre = frozenset(tuple(bind.get(tok, tok) for tok in lit) for lit in act['pre'])
            add = set()
            delete = set()
            for lit in act['effects']:
                if lit[0] == 'not':
                    delete.add(tuple(bind.get(tok, tok) for tok in lit[1]))
                else:
                    add.add(tuple(bind.get(tok, tok) for tok in lit))
            if any(len(x) == 0 for x in pre):
                raise ValueError('Empty precondition atom')
            actions.append(((act['name'], *args), pre, frozenset(add), frozenset(delete)))
    return init,goal,actions


def search(init,goal,actions,mode='bfs', max_expansions=1500000):
    start = time.perf_counter()
    if goal <= init:
        return [],0,time.perf_counter()-start
    parent={init:(None,None)}
    n=0
    if mode == 'bfs':
        fringe = deque([init])
        while fringe:
            state=fringe.popleft()
            n+=1
            if n > max_expansions:
                return None,n,time.perf_counter()-start
            for act,pre,add,delete in actions:
                if pre <= state:
                    nxt = (state - delete) | add
                    if nxt not in parent:
                        parent[nxt]=(state,act)
                        if goal <= nxt:
                            return recover(nxt,parent),n,time.perf_counter()-start
                        fringe.append(nxt)
        return None,n,time.perf_counter()-start
    # A* with h(goal-facts), an admissible underestimate for this domain set.
    # Greedy uses same heuristic for a non-optimal search example.
    seq = itertools.count()
    queue = [(len(goal-init),0,next(seq),init)]
    best = {init:0}
    while queue:
        f,g,_,state = heapq.heappop(queue)
        if g != best[state]: continue
        n += 1
        if n > max_expansions: return None,n,time.perf_counter()-start
        if goal <= state: return recover(state,parent),n,time.perf_counter()-start
        for act,pre,add,delete in actions:
            if pre <= state:
                nxt=(state-delete)|add
                ng=g+1
                if ng < best.get(nxt,10**10):
                    best[nxt]=ng
                    parent[nxt]=(state,act)
                    h=len(goal-nxt)
                    score=h if mode == 'gbf' else ng+h
                    heapq.heappush(queue,(score,ng,next(seq),nxt))
    return None,n,time.perf_counter()-start


def recover(state,parent):
    out=[]
    while parent[state][0] is not None:
        prev,act=parent[state]
        out.append(act)
        state=prev
    return out[::-1]


def write_soln(path,plan):
    Path(path).write_text(''.join('('+' '.join(act)+')\n' for act in plan),encoding='utf8')


if __name__ == '__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('domain'); parser.add_argument('problem')
    parser.add_argument('-s','--search',default='bfs',choices=['bfs','astar','gbf'])
    o=parser.parse_args()
    init,goal,actions=make_task(o.domain,o.problem)
    plan,n,elapsed=search(init,goal,actions,o.search)
    print('steps:',len(plan) if plan is not None else 'NO SOLUTION','expanded:',n,'seconds:',round(elapsed,3))
    if plan is not None: write_soln(o.problem+'.soln',plan)
