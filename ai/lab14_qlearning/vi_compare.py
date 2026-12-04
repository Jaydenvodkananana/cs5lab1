"""Лаб 14, Алхам 8: FrozenLake дээр value iteration (оновчтой бодлого)
ба Q-learning-ийн бодлогыг харьцуулна.

Ажиллуулах: python vi_compare.py   (qlearn.py-ийн хадгалсан Q_slip.npy-г ашиглана)
"""
import os
import numpy as np
import gymnasium as gym
from qlearn import make_env, train, evaluate, ARROWS


# Value iteration: V[s] = max_a Σ p * (r + gamma * V[s'] * (1 - terminated)).
# FrozenLake-ийн шилжилтийн загварыг env.unwrapped.P[s][a]-аас авна.
def value_iteration(P, nS, nA, gamma=0.99, eps=1e-10):
    V = np.zeros(nS)
    while True:
        Q = np.zeros((nS, nA))
        for s in range(nS):
            for a in range(nA):
                Q[s, a] = sum(p * (r + gamma * V[s2] * (1 - term)) for p, s2, r, term in P[s][a])
        V2 = Q.max(axis=1)
        if np.max(np.abs(V2 - V)) < eps:
            return V2, Q
        V = V2


# V-ээс гарсан Q-ээс бодлого (argmax). Тэнцүү үед хамгийн бага индекс.
def policy_from_Q(Q):
    return np.argmax(np.round(Q, 12), axis=1)


# Бодлогыг тор хэлбэрээр хэвлэх (нүх, зорилгыг "-" гэж).
def show(policy, desc, numeric=False):
    rows = []
    for i in range(4):
        row = []
        for j in range(4):
            c = desc[i, j]
            if c in "HG":
                row.append("-")
            else:
                a = int(policy[i * 4 + j])
                row.append(str(a) if numeric else ARROWS[a])
        rows.append(" ".join(row))
    return "\n".join(rows)


def main():
    env = make_env(True)
    P = env.unwrapped.P
    nS, nA = env.observation_space.n, env.action_space.n
    desc = env.unwrapped.desc.astype(str)
    out = []
    def log(*a):
        line = " ".join(str(x) for x in a)
        print(line)
        out.append(line)

    V99, Q99 = value_iteration(P, nS, nA, gamma=0.99)
    V1, _ = value_iteration(P, nS, nA, gamma=1.0, eps=1e-12)
    log(f"Оновчтой V(0), gamma=0.99: {V99[0]:.4f}")
    log(f"Оновчтой V(0), gamma=1.0 : {V1[0]:.4f}")
    pi_opt = policy_from_Q(Q99)
    log("Оновчтой бодлого (0=зүүн, 1=доош, 2=баруун, 3=дээш):\n" + show(pi_opt, desc, numeric=True))
    log("Сумаар:\n" + show(pi_opt, desc))

    # Оновчтой бодлогыг 100 алхмын хязгаартай симуляциар үнэлнэ.
    Qopt = np.eye(nA)[pi_opt]          # argmax нь pi_opt болох "хуурамч" Q
    log(f"Оновчтой бодлогын амжилт (симуляц, 20000 эпизод): {evaluate(env, Qopt, 20000):.4f}")

    # Q-learning-ийн бодлого
    if os.path.exists("Q_slip.npy"):
        Qq = np.load("Q_slip.npy")
    else:
        Qq, _ = train(env, 20000, 0.1, 0.99, 0.9997, seed=0)
    pi_q = np.argmax(Qq, axis=1)
    safe = [s for s in range(nS) if desc[s // 4, s % 4] not in "HG"]
    match = sum(int(pi_q[s] == pi_opt[s]) for s in safe)
    log("Q-learning бодлого:\n" + show(pi_q, desc, numeric=True))
    log(f"Таарсан нүд: {match}/{len(safe)} (нүх, зорилгоос бусад)")
    diff = [s for s in safe if pi_q[s] != pi_opt[s]]
    for s in diff:
        log(f"  ялгаатай нүд {s}: Q-learning={pi_q[s]}, оновчтой={pi_opt[s]}, "
            f"оновчтой Q[s]={np.round(Q99[s], 4).tolist()}")
    log(f"Q-learning greedy амжилт (20000 эпизод): {evaluate(env, Qq, 20000):.4f}")

    with open("results_vi.txt", "w") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
