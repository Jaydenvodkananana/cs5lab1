"""Лаб 14: FrozenLake орчинд Q-learning.

Ажиллуулах:  python qlearn.py
Энэ файл Алхам 1-7-г ажиллуулж, curve_det.png, curve_slip.png зурж,
results_*.txt файлд хүснэгтийн тоог хадгална.
"""
import sys
import numpy as np
import gymnasium as gym
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ACTION_NAMES = {0: "зүүн", 1: "доош", 2: "баруун", 3: "дээш"}
ARROWS = {0: "←", 1: "↓", 2: "→", 3: "↑"}


# Орчин үүсгэнэ. slippery=True бол гулгамтгай (тодорхойгүй) FrozenLake.
def make_env(slippery):
    return gym.make("FrozenLake-v1", is_slippery=slippery)


# Алхам 1: үйлдлийг санамсаргүй сонгодог агентын амжилтын хувийг бодно.
def random_agent(env, episodes=5000, seed=0):
    env.action_space.seed(seed)
    wins = 0
    for ep in range(episodes):
        s, _ = env.reset(seed=seed + ep)
        done = False
        r = 0
        while not done:
            s, r, terminated, truncated, _ = env.step(env.action_space.sample())
            done = terminated or truncated
        wins += r
    return wins / episodes


# Нэг Q-шинэчлэл: Q(s,a) <- Q(s,a) + alpha*[r + gamma*max Q(s') - Q(s,a)].
# terminated үед ирээдүйн утга 0 (төгсгөл төлөвөөс цааш явахгүй).
def q_update(Q, s, a, r, s2, terminated, alpha, gamma):
    future = 0.0 if terminated else np.max(Q[s2])
    target = r + gamma * future
    Q[s, a] += alpha * (target - Q[s, a])
    return Q[s, a]


# Алхам 2: гар тооцоог кодоор шалгана (4 шинэчлэл дарааллаар).
def hand_calc(alpha=0.8, gamma=0.95):
    Q = np.zeros((16, 4))
    steps = [(14, 2, 1, 15, True), (10, 1, 0, 14, False),
             (14, 2, 1, 15, True), (13, 2, 0, 14, False)]
    rows = []
    for i, (s, a, r, s2, term) in enumerate(steps, 1):
        old = Q[s, a]
        fut = 0.0 if term else np.max(Q[s2])
        new = q_update(Q, s, a, r, s2, term, alpha, gamma)
        rows.append(f"({i}) Q({s},{a}) = {old:.4g} + {alpha}*({r} + {gamma}*{fut:.4g} - {old:.4g}) = {new:.4f}")
    return rows


# ε-greedy: eps магадлалаар санамсаргүй үйлдэл, үгүй бол argmax Q[s].
# Тэнцүү утгатай үед санамсаргүй tie-break хийхийн тулд маш жижиг шуугиан нэмнэ.
def choose_action(Q, s, eps, rng):
    if rng.random() < eps:
        return int(rng.integers(Q.shape[1]))
    return int(np.argmax(Q[s] + 1e-9 * rng.random(Q.shape[1])))


# Алхам 3: Q-learning сургалт. Q хүснэгт ба эпизод бүрийн нийт шагналыг буцаана.
def train(env, episodes, alpha, gamma, eps_decay, eps_min=0.05, seed=0):
    rng = np.random.default_rng(seed)
    Q = np.zeros((env.observation_space.n, env.action_space.n))
    eps = 1.0
    returns = []
    for ep in range(episodes):
        s, _ = env.reset(seed=int(rng.integers(1_000_000)))
        done = False
        R = 0
        while not done:
            a = choose_action(Q, s, eps, rng)                       # ε-greedy
            s2, r, terminated, truncated, _ = env.step(a)
            q_update(Q, s, a, r, s2, terminated, alpha, gamma)      # TD шинэчлэл
            s = s2
            R += r
            done = terminated or truncated                          # truncated = 100 алхам
        eps = max(eps_min, eps * eps_decay)
        returns.append(R)
    return Q, np.array(returns)


# ε-гүй greedy бодлогыг (зөвхөн argmax Q) үнэлж амжилтын хувийг буцаана.
def evaluate(env, Q, episodes=1000, seed=123):
    wins = 0
    for ep in range(episodes):
        s, _ = env.reset(seed=seed + ep)
        done = False
        r = 0
        while not done:
            s, r, terminated, truncated, _ = env.step(int(np.argmax(Q[s])))
            done = terminated or truncated
        wins += r
    return wins / episodes


# Greedy бодлогоор эхлэлээс явсан замыг (төлөвийн жагсаалт) буцаана.
def greedy_path(env, Q, max_steps=100):
    s, _ = env.reset(seed=0)
    path = [s]
    for _ in range(max_steps):
        s, r, terminated, truncated, _ = env.step(int(np.argmax(Q[s])))
        path.append(s)
        if terminated or truncated:
            break
    return path


# Бодлогыг 4x4 тор хэлбэрээр сумаар хэвлэнэ (нүх H, зорилго G).
def policy_grid(env, Q):
    desc = env.unwrapped.desc.astype(str)
    lines = []
    for i in range(4):
        row = []
        for j in range(4):
            s = i * 4 + j
            row.append(desc[i, j] if desc[i, j] in "HG" else ARROWS[int(np.argmax(Q[s]))])
        lines.append(" ".join(row))
    return "\n".join(lines)


# 100 эпизодын гүйдэг дундаж (moving average).
def moving_avg(x, w=100):
    return np.convolve(x, np.ones(w) / w, mode="valid")


# Сургалтын муруйг зурж хадгална.
def plot_curve(returns_list, fname, title, w=100):
    plt.figure(figsize=(7, 4))
    for i, ret in enumerate(returns_list):
        plt.plot(moving_avg(ret, w), alpha=0.35 if len(returns_list) > 1 else 1, lw=1,
                 label=f"seed {i}" if len(returns_list) > 1 else None)
    if len(returns_list) > 1:
        plt.plot(moving_avg(np.mean(returns_list, axis=0), w), color="k", lw=2, label="дундаж")
        plt.legend(fontsize=8)
    plt.xlabel("Episode")
    plt.ylabel(f"Success rate (moving avg, w={w})")
    plt.title(title)
    plt.ylim(-0.02, 1.02)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(fname, dpi=150)
    plt.close()


def main():
    out = []
    def log(*a):
        line = " ".join(str(x) for x in a)
        print(line)
        out.append(line)

    # ---------- Алхам 1 ----------
    log("=== Алхам 1: Орчин ба санамсаргүй агент ===")
    for slip in (False, True):
        env = make_env(slip)
        log(f"is_slippery={slip}: төлөв={env.observation_space.n}, үйлдэл={env.action_space.n}, "
            f"санамсаргүй агентын амжилт={random_agent(env):.4f}")

    # ---------- Алхам 2 ----------
    log("\n=== Алхам 2: Q шинэчлэлийг гараар бодох (alpha=0.8, gamma=0.95) ===")
    for row in hand_calc():
        log(row)

    # ---------- Алхам 3 ----------
    log("\n=== Алхам 3: train() шалгалт (50 эпизод) ===")
    env = make_env(False)
    Q, ret = train(env, 50, 0.8, 0.95, 0.999)
    log("Q shape:", Q.shape, " returns урт:", len(ret))
    log("Нүх/зорилгын Q бүгд 0 юу:", bool(np.all(Q[[5, 7, 11, 12, 15]] == 0)))
    log("Эерэг Q-тэй төлөвүүд:", sorted(set(np.nonzero(Q > 0)[0].tolist())))

    # ---------- Алхам 4 ----------
    log("\n=== Алхам 4: Тодорхой орчин (2000 эпизод) ===")
    env = make_env(False)
    for seed in range(5):
        Q, ret = train(env, 2000, 0.8, 0.95, 0.999, seed=seed)
        log(f"seed {seed}: greedy амжилт={evaluate(env, Q):.3f}, max Q(0,.)={Q[0].max():.4f}, "
            f"сүүлийн 100 эпизодын дундаж={ret[-100:].mean():.2f}")
        if seed == 0:
            Q0 = Q
    np.set_printoptions(precision=3, suppress=True)
    log("Эцсийн Q (seed 0):\n" + str(Q0))
    path = greedy_path(env, Q0)
    log("Greedy зам:", path, f"({len(path) - 1} алхам)")
    log("0.95^5 =", round(0.95 ** 5, 4))
    log("Бодлого:\n" + policy_grid(env, Q0))

    # ---------- Алхам 5 ----------
    log("\n=== Алхам 5: Сургалтын муруй (500 эпизод, eps_decay=0.99) ===")
    rets = [train(env, 500, 0.8, 0.95, 0.99, seed=s)[1] for s in range(5)]
    mean_ret = np.mean(rets, axis=0)
    blocks = [mean_ret[i:i + 100].mean() for i in range(0, 500, 100)]
    log("Эпизод 1-100 .. 401-500 дундаж:", [round(float(b), 2) for b in blocks])
    plot_curve(rets, "curve_det.png", "Q-learning, FrozenLake 4x4 (is_slippery=False)")

    # ---------- Алхам 6 ----------
    log("\n=== Алхам 6: Гулгамтгай орчин (20000 эпизод) ===")
    env = make_env(True)
    rets = []
    for seed in range(5):
        Q, ret = train(env, 20000, 0.1, 0.99, 0.9997, seed=seed)
        rets.append(ret)
        log(f"seed {seed}: greedy амжилт={evaluate(env, Q, 2000):.3f}, "
            f"сүүлийн 1000 эпизодын сургалтын дундаж={ret[-1000:].mean():.3f}")
        if seed == 0:
            np.save("Q_slip.npy", Q)
            log("Бодлого (seed 0):\n" + policy_grid(env, Q))
    plot_curve(rets, "curve_slip.png", "Q-learning, FrozenLake 4x4 (is_slippery=True)")

    # ---------- Алхам 7 ----------
    if "--skip7" not in sys.argv:
        log("\n=== Алхам 7: Параметрийн туршилт (10000 эпизод, 3 seed) ===")
        for name, vals in (("alpha", (0.01, 0.1, 0.5)), ("gamma", (0.5, 0.9, 0.99))):
            for v in vals:
                alpha = v if name == "alpha" else 0.1
                gamma = v if name == "gamma" else 0.99
                res = [evaluate(env, train(env, 10000, alpha, gamma, 0.9995, seed=s)[0], 2000)
                       for s in range(3)]
                log(f"{name}={v}: " + ", ".join(f"{x:.3f}" for x in res) + f" | дундаж={np.mean(res):.3f}")

    with open("results_qlearn.txt", "w") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
