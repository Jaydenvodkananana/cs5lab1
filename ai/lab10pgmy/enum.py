"""Лаб 10, Алхам 7: pgmpy-гүй, гараар enumeration.

Ажиллуулах:  python enum.py

Тайлбар: заавар файлын нэрийг enum.py гэж шаардсан ч Python-д ижил нэртэй стандарт
модуль бий. Тиймээс эхлээд энэ хавтсыг sys.path-аас хасаж, стандарт enum-ыг ачаална.
"""
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
try:  # Windows дээр Монгол бичвэрийг хэвлэхэд алдаа гаргахгүй
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
sys.path[:] = [p for p in sys.path if os.path.abspath(p or os.curdir) != _HERE]
sys.modules.pop("enum", None) if getattr(sys.modules.get("enum"), "__file__", "") == __file__ else None
import enum as _stdlib_enum  # noqa: E402,F401  (стандарт enum)
sys.path.append(_HERE)        # alarm.py-г импортлох боломжтой болгоно (стандарт enum аль хэдийн ачаалагдсан)

from itertools import product  # noqa: E402

# P(хувьсагч = 1 | эцэг) — Alarm сүлжээний CPT
P_B = 0.001
P_E = 0.002
P_A = {(0, 0): 0.001, (0, 1): 0.29, (1, 0): 0.94, (1, 1): 0.95}   # (B, E)
P_J = {0: 0.05, 1: 0.90}                                          # A
P_M = {0: 0.01, 1: 0.70}                                          # A

VARS = ["B", "E", "A", "J", "M"]


# p нь "1" төлөвийн магадлал үед x төлөвийн магадлал
def bern(p, x):
    return p if x == 1 else 1 - p


# Нэг бүтэн хослолын хамтарсан магадлал = таван CPT-ийн үржвэр
def joint(b, e, a, j, m):
    return (bern(P_B, b) * bern(P_E, e) * bern(P_A[(b, e)], a)
            * bern(P_J[a], j) * bern(P_M[a], m))


# P(var = 1 | evidence): 32 хослолыг гүйлгэж, нотолгоотой таарахыг нийлбэрлээд нормчилно
def query(var, evidence):
    totals = [0.0, 0.0]
    for values in product([0, 1], repeat=5):
        state = dict(zip(VARS, values))
        if any(state[k] != v for k, v in evidence.items()):
            continue                                  # нотолгоотой зөрчилдсөн хослолыг алгасна
        totals[state[var]] += joint(*values)
    return totals[1] / (totals[0] + totals[1])        # нормчлол


# pgmpy-ийн (alarm.py) гаргасан утгууд — 4 орон биш, бүтэн нарийвчлалаар харьцуулна
NAME = {"B": "Burglary", "E": "Earthquake", "A": "Alarm", "J": "JohnCalls", "M": "MaryCalls"}
CHECKS = [("J", {}), ("M", {}), ("A", {}),
          ("B", {"J": 1}), ("B", {"J": 1, "M": 1}), ("E", {"J": 1, "M": 1}),
          ("A", {"J": 1, "M": 1}), ("B", {"J": 1, "M": 0}), ("J", {"B": 1}),
          ("B", {"A": 1}), ("B", {"A": 1, "E": 1}), ("B", {"A": 1, "E": 0})]


def main():
    print("query('B', {'J': 1, 'M': 1}) =", round(query("B", {"J": 1, "M": 1}), 4), "(хүлээгдэх 0.2842)")
    print("query('J', {})               =", round(query("J", {}), 4), "(хүлээгдэх 0.0521)")

    try:
        from pgmpy.inference import VariableElimination
        import warnings
        warnings.filterwarnings("ignore")
        from alarm import alarm_model
        infer = VariableElimination(alarm_model())
    except ImportError:
        infer = None

    print(f"\n{'Асуулт':38s} {'enumeration':>12s} {'pgmpy':>12s} {'зөрүү':>10s}")
    worst = 0.0
    for var, ev in CHECKS:
        e = query(var, ev)
        label = f"P({var}=1 | {', '.join(f'{k}={v}' for k, v in ev.items()) or '-'})"
        if infer:
            q = infer.query([NAME[var]], evidence={NAME[k]: v for k, v in ev.items()},
                            show_progress=False)
            p = float(q.values[1])
            worst = max(worst, abs(e - p))
            print(f"{label:38s} {e:12.6f} {p:12.6f} {abs(e - p):10.1e}")
        else:
            print(f"{label:38s} {e:12.6f}")
    if infer:
        print(f"\nХамгийн их зөрүү: {worst:.1e}  ->  {'< 1e-6 OK' if worst < 1e-6 else 'ИХ!'}")


if __name__ == "__main__":
    main()
