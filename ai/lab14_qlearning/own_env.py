"""Лаб 14, Алхам 9: Өөрийн орчин — 5x5 "агуулах".

Тор (мөр 0 нь дээд):
    S . . # .
    . # . . .
    . # X # .
    . . . # .
    X . . . G
S = эхлэл (0,0), G = ачаа хүлээн авах цэг (+1, төгсгөл),
# = тавиур (хана, мөргөвөл байрандаа үлдэнэ), X = ачааны машины зам (−1, төгсгөл).
Үйлдэл: 0 = зүүн, 1 = доош, 2 = баруун, 3 = дээш (FrozenLake-тэй адил).
slip > 0 бол зорьсон чиглэлээс хажуу тийш гулсах магадлал (тал бүрт slip/2).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from qlearn import train, evaluate, moving_avg, ARROWS

LAYOUT = ["S..#.",
          ".#...",
          ".#X#.",
          "...#.",
          "X...G"]
MOVES = {0: (0, -1), 1: (1, 0), 2: (0, 1), 3: (-1, 0)}
SIDES = {0: (1, 3), 2: (1, 3), 1: (0, 2), 3: (0, 2)}


class Space:
    """gymnasium-ийн space-тэй ижил .n ба sample()-тэй энгийн объект."""
    def __init__(self, n):
        self.n = n
        self.rng = np.random.default_rng()

    def sample(self):
        return int(self.rng.integers(self.n))


# Gymnasium-ийн reset/step интерфейстэй ижил энгийн орчин.
class Warehouse:
    def __init__(self, step_reward=0.0, slip=0.0, max_steps=100):
        self.N = 5
        self.step_reward = step_reward
        self.slip = slip
        self.max_steps = max_steps
        self.observation_space = Space(25)
        self.action_space = Space(4)
        self.rng = np.random.default_rng()

    def reset(self, seed=None):
        if seed is not None:
            self.rng = np.random.default_rng(seed)
        self.pos = (0, 0)
        self.t = 0
        return 0, {}

    # Нэг нүд шилжинэ. Хана эсвэл захад мөргөвөл байрандаа үлдэнэ.
    def _move(self, pos, a):
        r, c = pos[0] + MOVES[a][0], pos[1] + MOVES[a][1]
        if 0 <= r < self.N and 0 <= c < self.N and LAYOUT[r][c] != "#":
            return (r, c)
        return pos

    def step(self, a):
        if self.slip > 0 and self.rng.random() < self.slip:
            a = SIDES[a][int(self.rng.integers(2))]
        self.pos = self._move(self.pos, a)
        self.t += 1
        cell = LAYOUT[self.pos[0]][self.pos[1]]
        if cell == "G":
            reward, terminated = 1.0, True
        elif cell == "X":
            reward, terminated = -1.0, True
        else:
            reward, terminated = self.step_reward, False
        truncated = (not terminated) and self.t >= self.max_steps
        return self.pos[0] * self.N + self.pos[1], reward, terminated, truncated, {}


# Бодлогыг тор хэлбэрээр хэвлэх.
def show_policy(Q):
    rows = []
    for r in range(5):
        row = []
        for c in range(5):
            ch = LAYOUT[r][c]
            row.append(ch if ch in "#XG" else ARROWS[int(np.argmax(Q[r * 5 + c]))])
        rows.append(" ".join(row))
    return "\n".join(rows)


# Greedy бодлогын амжилтын хувь ба дундаж алхмын тоо.
def greedy_stats(env, Q, episodes=1000):
    wins, steps = 0, []
    for ep in range(episodes):
        s, _ = env.reset(seed=10_000 + ep)
        done, n, r = False, 0, 0
        while not done:
            s, r, term, trunc, _ = env.step(int(np.argmax(Q[s])))
            n += 1
            done = term or trunc
        wins += r == 1.0
        steps.append(n)
    return wins / episodes, float(np.mean(steps))


# Санамсаргүй агентын амжилтын хувь.
def random_stats(env, episodes=5000):
    wins = 0
    for ep in range(episodes):
        env.reset(seed=ep)
        done, r = False, 0
        while not done:
            _, r, term, trunc, _ = env.step(env.action_space.sample())
            done = term or trunc
        wins += r == 1.0
    return wins / episodes


def main():
    out = []
    def log(*a):
        line = " ".join(str(x) for x in a)
        print(line)
        out.append(line)

    log("Орчин:\n" + "\n".join(" ".join(r) for r in LAYOUT))
    curves = {}
    for label, sr, slip in (("step=0, slip=0", 0.0, 0.0),
                            ("step=-0.01, slip=0", -0.01, 0.0),
                            ("step=0, slip=0.2", 0.0, 0.2),
                            ("step=-0.01, slip=0.2", -0.01, 0.2)):
        env = Warehouse(step_reward=sr, slip=slip)
        Q, ret = train(env, 3000, 0.1, 0.99, 0.998, seed=0)
        win, steps = greedy_stats(env, Q)
        log(f"\n[{label}] greedy амжилт={win:.3f}, дундаж алхам={steps:.1f}, "
            f"санамсаргүй агент={random_stats(env):.3f}")
        log(show_policy(Q))
        curves[label] = (ret > 0).astype(float)   # амжилт = +1-д хүрсэн эсэх

    plt.figure(figsize=(7, 4))
    for label, ret in curves.items():
        plt.plot(moving_avg(ret, 100), label=label)
    plt.xlabel("Episode")
    plt.ylabel("Success rate (moving avg, w=100)")
    plt.title("Q-learning, 5x5 warehouse")
    plt.legend(fontsize=8)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig("curve_warehouse.png", dpi=150)
    plt.close()

    with open("results_own_env.txt", "w") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
