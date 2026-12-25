"""Лаб 10, нэмэлт даалгавар: 10.7 Sprinkler сүлжээ, 10.8 Naive Bayes-ийг Байесийн сүлжээгээр.

Ажиллуулах:  python extras.py
"""
import os
import sys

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


def cpd(var, ones, evidence=None):
    """ones = P(var=1 | эцгийн хослол) жагсаалт (сүүлийн эцэг хамгийн хурдан өөрчлөгдөнө)"""
    return TabularCPD(var, 2, [[1 - p for p in ones], list(ones)],
                      evidence=evidence, evidence_card=[2] * len(evidence) if evidence else None)


def p1(infer, var, ev):
    return float(infer.query([var], evidence=ev, show_progress=False).values[1])


# ---------------------------------------------------------------- 10.7 Sprinkler
def sprinkler():
    print("=== 10.7 Sprinkler сүлжээ ===")
    m = BN([("Cloudy", "Sprinkler"), ("Cloudy", "Rain"),
            ("Sprinkler", "WetGrass"), ("Rain", "WetGrass")])
    m.add_cpds(cpd("Cloudy", [0.5]),
               cpd("Sprinkler", [0.5, 0.1], ["Cloudy"]),          # Cloudy=0, Cloudy=1
               cpd("Rain", [0.2, 0.8], ["Cloudy"]),
               cpd("WetGrass", [0.0, 0.9, 0.9, 0.99], ["Sprinkler", "Rain"]))  # (S,R)=00,01,10,11
    print("check_model:", m.check_model())
    inf = VariableElimination(m)
    a = p1(inf, "Rain", {"WetGrass": 1})
    b = p1(inf, "Rain", {"WetGrass": 1, "Sprinkler": 1})
    print(f"P(Rain=1 | WetGrass=1)              = {a:.4f}")
    print(f"P(Rain=1 | WetGrass=1, Sprinkler=1) = {b:.4f}   <- explaining away: усалгаа нойтныг тайлбарласан")
    print("Sprinkler – Rain, нотолгоогүй:   ",
          "хамааралтай" if "Rain" in m.active_trail_nodes("Sprinkler")["Sprinkler"] else "хамааралгүй")
    print("Sprinkler – Rain, Cloudy мэдэгдвэл:",
          "хамааралтай" if "Rain" in m.active_trail_nodes("Sprinkler", observed=["Cloudy"])["Sprinkler"]
          else "хамааралгүй")
    print("Sprinkler – Rain, Cloudy+WetGrass:",
          "хамааралтай" if "Rain" in m.active_trail_nodes("Sprinkler", observed=["Cloudy", "WetGrass"])["Sprinkler"]
          else "хамааралгүй")
    return a, b


# ---------------------------------------------------------------- 10.8 Naive Bayes
def naive_bayes():
    print("\n=== 10.8 Naive Bayes (Spam -> Free, Link, Meeting) ===")
    m = BN([("Spam", "Free"), ("Spam", "Link"), ("Spam", "Meeting")])
    m.add_cpds(cpd("Spam", [0.3]),
               cpd("Free", [0.1, 0.7], ["Spam"]),                 # Spam=0, Spam=1
               cpd("Link", [0.2, 0.6], ["Spam"]),
               cpd("Meeting", [0.4, 0.05], ["Spam"]))
    print("check_model:", m.check_model())
    pg = p1(VariableElimination(m), "Spam", {"Free": 1, "Link": 1, "Meeting": 0})
    # гараар: P(S) * Π P(feature | S), дараа нь нормчилно
    spam = 0.3 * 0.7 * 0.6 * (1 - 0.05)
    ham = 0.7 * 0.1 * 0.2 * (1 - 0.4)
    hand = spam / (spam + ham)
    print(f"P(Spam=1 | Free=1, Link=1, Meeting=0): pgmpy = {pg:.4f}, гараар = {spam:.5f} / "
          f"({spam:.5f} + {ham:.5f}) = {hand:.4f}")
    return pg, hand


if __name__ == "__main__":
    sprinkler()
    naive_bayes()
