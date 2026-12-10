"""Лаб 14, нэмэлт даалгавар: 14.8 Taxi-v3 ба 14.9 SARSA.

Ажиллуулах: python extras.py
"""
import numpy as np
import gymnasium as gym
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from qlearn import train, evaluate, choose_action, moving_avg


# Taxi-д eps-г 1.0-оос 0.05 хүртэл бууруулах decay-г олох (episodes-ийн 80%-д хүрнэ).
def decay_for(episodes, eps_min=0.05, frac=0.8):
    return eps_min ** (1 / (episodes * frac))


# Taxi-v3 үүсгэнэ. Gymnasium 1.4+ дээр v3 хуучирсан тул Taxi-v4-ийг ашиглана (дүрэм ижил).
def make_taxi():
    try:
        return gym.make("Taxi-v3")
    except gym.error.DeprecatedEnv:
        return gym.make("Taxi-v4")


# Greedy бодлогын дундаж шагнал ба алхмын тоо (Taxi).
def eval_reward(env, Q, episodes=100, seed=777):
    rewards, steps = [], []
    for ep in range(episodes):
        s, _ = env.reset(seed=seed + ep)
        done, R, n = False, 0, 0
        while not done:
            s, r, term, trunc, _ = env.step(int(np.argmax(Q[s])))
            R += r
            n += 1
            done = term or trunc
        rewards.append(R)
        steps.append(n)
    return float(np.mean(rewards)), float(np.mean(steps))


# SARSA (on-policy): шинэчлэлд бодитоор сонгосон дараагийн үйлдэл a'-ийн Q(s', a')-ийг ашиглана.
def train_sarsa(env, episodes, alpha, gamma, eps_decay, eps_min=0.05, seed=0):
    rng = np.random.default_rng(seed)
    Q = np.zeros((env.observation_space.n, env.action_space.n))
    eps = 1.0
    returns = []
    for ep in range(episodes):
        s, _ = env.reset(seed=int(rng.integers(1_000_000)))
        a = choose_action(Q, s, eps, rng)
        done, R = False, 0
        while not done:
            s2, r, terminated, truncated, _ = env.step(a)
            a2 = choose_action(Q, s2, eps, rng)                 # дараагийн үйлдлийг ε-greedy-ээр
            future = 0.0 if terminated else Q[s2, a2]           # max биш, бодит a2
            Q[s, a] += alpha * (r + gamma * future - Q[s, a])
            s, a = s2, a2
            R += r
            done = terminated or truncated
        eps = max(eps_min, eps * eps_decay)
        returns.append(R)
    return Q, np.array(returns)


def main():
    out = []
    def log(*a):
        line = " ".join(str(x) for x in a)
        print(line)
        out.append(line)

    # ---------- 14.8 Taxi-v3 ----------
    log("=== 14.8 Taxi-v3 ===")
    env = make_taxi()
    log("төлөв:", env.observation_space.n, " үйлдэл:", env.action_space.n)
    episodes = 10000
    Q, ret = train(env, episodes, 0.1, 0.99, decay_for(episodes), seed=0)
    ma = moving_avg(ret, 100)
    first_pos = int(np.argmax(ma > 0)) + 100 if np.any(ma > 0) else None
    log("100 эпизодын гүйдэг дундаж анх эерэг болсон эпизод:", first_pos)
    avg_r, avg_steps = eval_reward(env, Q)
    log(f"Greedy (100 эпизод): дундаж шагнал={avg_r:.2f}, дундаж алхам={avg_steps:.1f}")
    plt.figure(figsize=(7, 4))
    plt.plot(ma)
    plt.axhline(0, color="gray", lw=0.8)
    plt.xlabel("Episode")
    plt.ylabel("Average reward (moving avg, w=100)")
    plt.title("Q-learning, Taxi-v3")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig("curve_taxi.png", dpi=150)
    plt.close()

    # ---------- 14.9 SARSA vs Q-learning ----------
    log("\n=== 14.9 SARSA ба Q-learning (гулгамтгай FrozenLake, 10000 эпизод, 3 seed) ===")
    env = gym.make("FrozenLake-v1", is_slippery=True)
    for name, fn in (("Q-learning", train), ("SARSA", train_sarsa)):
        res, tr = [], []
        for seed in range(3):
            Q, ret = fn(env, 10000, 0.1, 0.99, 0.9995, seed=seed)
            res.append(evaluate(env, Q, 2000))
            tr.append(ret[-1000:].mean())
        log(f"{name}: greedy амжилт = " + ", ".join(f"{x:.3f}" for x in res)
            + f" | дундаж={np.mean(res):.3f} | сургалтын (ε-тэй) сүүлийн 1000 дундаж={np.mean(tr):.3f}")

    with open("results_extras.txt", "w") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
