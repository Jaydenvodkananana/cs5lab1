"""Лаб 10, Алхам 9: Өөрийн сүлжээ — "Шалгалтын өдөр".

Зангилаа (бүгд 0 = үгүй, 1 = тийм):
  Stress  — шалгалтын өмнө стресстэй байсан
  Sleep   — хангалттай унтсан          (эцэг: Stress)
  Study   — сайн хичээллэсэн
  Grade   — шалгалтад сайн дүн авсан    (эцэг: Study, Sleep)  <- collider
  Happy   — шалгалтын дараа баяртай     (эцэг: Grade)

Бүтэц:  Stress -> Sleep -> Grade <- Study,   Grade -> Happy

Ажиллуулах:  python mynet.py   (mynet.png зургийг мөн үүсгэнэ)
"""
import os
import sys
from itertools import product

# enum.py (заавар шаардсан нэр) стандарт enum-ыг дарахаас сэргийлнэ
_HERE = os.path.dirname(os.path.abspath(__file__))
try:  # Windows дээр Монгол бичвэрийг хэвлэхэд алдаа гаргахгүй
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
if "enum" not in sys.modules or getattr(sys.modules["enum"], "__file__", "").startswith(_HERE):
    sys.modules.pop("enum", None)
    _saved = sys.path[:]
    sys.path[:] = [p for p in sys.path if os.path.abspath(p or os.curdir) != _HERE]
    import enum  # noqa: F401
    sys.path[:] = _saved

import warnings  # noqa: E402
warnings.filterwarnings("ignore")

from pgmpy.factors.discrete import TabularCPD  # noqa: E402
from pgmpy.inference import VariableElimination  # noqa: E402
try:
    from pgmpy.models import DiscreteBayesianNetwork as BN  # noqa: E402
except ImportError:
    from pgmpy.models import BayesianNetwork as BN  # noqa: E402

# ---------------------------------------------------------------- CPT (P(=1 | эцэг)) ба тайлбар
PARENTS = {"Stress": [], "Sleep": ["Stress"], "Study": [],
           "Grade": ["Study", "Sleep"], "Happy": ["Grade"]}
P1 = {
    # Оюутнуудын ~30% нь шалгалтын өмнө стресстэй
    "Stress": {(): 0.30},
    # Стресстэй бол хангалттай унтах нь хэцүү
    "Sleep": {(0,): 0.80, (1,): 0.40},
    # Ихэнх нь (60%) сайн хичээллэдэг
    "Study": {(): 0.60},
    # Хичээллэх ба нойр хоёулаа чухал: аль нэг нь л байвал ~50%, хоёулаа бол 90%,
    # аль нь ч байхгүй бол бараг боломжгүй (5%)
    "Grade": {(0, 0): 0.05, (0, 1): 0.45, (1, 0): 0.55, (1, 1): 0.90},   # (Study, Sleep)
    # Сайн дүн авбал баяртай байх магадлал өндөр, гэхдээ бусад шалтгаан ч бий
    "Happy": {(0,): 0.30, (1,): 0.85},
}
ORDER = ["Stress", "Sleep", "Study", "Grade", "Happy"]


# pgmpy загвар: P1 хүснэгтээс TabularCPD үүсгэнэ
def build():
    model = BN([(p, v) for v in ORDER for p in PARENTS[v]])
    cpds = []
    for v in ORDER:
        pars = PARENTS[v]
        combos = list(product([0, 1], repeat=len(pars)))       # сүүлийн эцэг хамгийн хурдан өөрчлөгдөнө
        ones = [P1[v][c] for c in combos]
        cpds.append(TabularCPD(v, 2, [[1 - x for x in ones], ones],
                               evidence=pars or None, evidence_card=[2] * len(pars) or None))
    model.add_cpds(*cpds)
    return model


# ---------------------------------------------------------------- гараар enumeration
def joint(state):
    prob = 1.0
    for v in ORDER:
        p = P1[v][tuple(state[q] for q in PARENTS[v])]
        prob *= p if state[v] == 1 else 1 - p
    return prob


def enum_query(var, evidence):
    totals = [0.0, 0.0]
    for vals in product([0, 1], repeat=len(ORDER)):
        s = dict(zip(ORDER, vals))
        if all(s[k] == v for k, v in evidence.items()):
            totals[s[var]] += joint(s)
    return totals[1] / sum(totals)


QUESTIONS = [
    ("Prior", "Grade", {}, "Ямар ч мэдээлэлгүй үед сайн дүн авах магадлал"),
    ("Predictive", "Grade", {"Stress": 1}, "Стресстэй байсан бол сайн дүн авах магадлал"),
    ("Diagnostic", "Study", {"Grade": 1}, "Сайн дүн авсныг мэдвэл хичээллэсэн байх магадлал"),
    ("Explaining away", "Study", {"Grade": 1, "Sleep": 1}, "... дээр нь сайн унтсан гэдгийг мэдвэл"),
    ("Explaining away", "Study", {"Grade": 1, "Sleep": 0}, "... харин унтаагүй гэдгийг мэдвэл"),
    ("Diagnostic", "Stress", {"Happy": 0}, "Шалгалтын дараа баяргүй байвал стресстэй байсан байх магадлал"),
]


def draw(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    pos = {"Stress": (0, 2), "Sleep": (0, 1), "Study": (2, 1), "Grade": (1, 0), "Happy": (1, -1)}
    label = {"Stress": "Stress\n(Стресс)", "Sleep": "Sleep\n(Нойр)", "Study": "Study\n(Хичээллэсэн)",
             "Grade": "Grade\n(Сайн дүн)", "Happy": "Happy\n(Баяртай)"}
    fig, ax = plt.subplots(figsize=(5.2, 5.2))
    for v in ORDER:
        for p in PARENTS[v]:
            ax.annotate("", xy=pos[v], xytext=pos[p],
                        arrowprops=dict(arrowstyle="-|>", lw=1.8, color="#3b4a5e",
                                        shrinkA=34, shrinkB=34, mutation_scale=18))
    for v, (x, y) in pos.items():
        fc = "#f6c89f" if v == "Grade" else "#cfe0f3"
        ax.add_patch(plt.Circle((x, y), 0.38, fc=fc, ec="#3b4a5e", lw=1.5))
        ax.text(x, y, label[v], ha="center", va="center", fontsize=8)
    ax.text(1.0, 0.52, "collider", ha="center", fontsize=8, color="#a0522d", style="italic")
    ax.set_xlim(-0.6, 2.6)
    ax.set_ylim(-1.6, 2.6)
    ax.set_aspect("equal")
    ax.axis("off")
    plt.tight_layout()
    fig.savefig(path, dpi=150)


def main():
    model = build()
    print("check_model:", model.check_model())
    print("edges:", list(model.edges()))
    for cpd in model.get_cpds():
        print(cpd)
    infer = VariableElimination(model)
    print(f"\n{'Төрөл':16s} {'Асуулт':34s} {'pgmpy':>8s} {'enum':>8s}")
    for kind, var, ev, _ in QUESTIONS:
        p = float(infer.query([var], evidence=ev, show_progress=False).values[1])
        e = enum_query(var, ev)
        assert abs(p - e) < 1e-9
        lab = f"P({var}=1 | {', '.join(f'{k}={v}' for k, v in ev.items()) or '-'})"
        print(f"{kind:16s} {lab:34s} {p:8.4f} {e:8.4f}")
    print("\nStudy – Sleep хамааралтай юу?")
    print("  нотолгоогүй:   ", "Sleep" in model.active_trail_nodes("Study")["Study"])
    print("  Grade мэдэгдвэл:", "Sleep" in model.active_trail_nodes("Study", observed=["Grade"])["Study"])
    draw(os.path.join(_HERE, "mynet.png"))
    print("\nЗураг: mynet.png")


if __name__ == "__main__":
    main()
