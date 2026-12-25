"""Лаб 10: Байесийн сүлжээ (pgmpy) — Алхам 1, 3, 4, 5, 6, 8.

Ажиллуулах:  python alarm.py
"""
import os
import sys

# Энэ хавтсанд заавар шаардсан enum.py байгаа нь стандарт enum модулийг дарна.
# Стандарт enum-ыг эхэлж ачаалснаар pgmpy (re -> enum) зөв ажиллана.
_HERE = os.path.dirname(os.path.abspath(__file__))
try:  # Windows дээр Монгол бичвэрийг хэвлэхэд алдаа гаргахгүй
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
if "enum" not in sys.modules or getattr(sys.modules["enum"], "__file__", "").startswith(_HERE):
    sys.modules.pop("enum", None)
    _saved = sys.path[:]
    sys.path[:] = [p for p in sys.path if os.path.abspath(p or os.curdir) != _HERE]
    import enum  # noqa: F401  (стандарт enum)
    sys.path[:] = _saved

import warnings  # noqa: E402

from pgmpy.factors.discrete import TabularCPD
from pgmpy.inference import VariableElimination

try:  # шинэ pgmpy
    from pgmpy.models import DiscreteBayesianNetwork as BN
except ImportError:  # хуучин pgmpy
    from pgmpy.models import BayesianNetwork as BN

warnings.filterwarnings("ignore")


# ---------------------------------------------------------------- Алхам 1
# Хамгийн жижиг сүлжээ: Rain -> WetGrass.
def rain_model():
    model = BN([("Rain", "WetGrass")])
    cpd_rain = TabularCPD("Rain", 2, [[0.8], [0.2]])
    # мөр = WetGrass-ын төлөв, багана = Rain=0, Rain=1
    cpd_wet = TabularCPD("WetGrass", 2, [[0.9, 0.1],
                                         [0.1, 0.9]],
                         evidence=["Rain"], evidence_card=[2])
    model.add_cpds(cpd_rain, cpd_wet)
    return model


# ---------------------------------------------------------------- Алхам 3
# Alarm сүлжээ: B -> A <- E, A -> J, A -> M.
def alarm_model():
    model = BN([("Burglary", "Alarm"), ("Earthquake", "Alarm"),
                ("Alarm", "JohnCalls"), ("Alarm", "MaryCalls")])
    cpd_b = TabularCPD("Burglary", 2, [[0.999], [0.001]])
    cpd_e = TabularCPD("Earthquake", 2, [[0.998], [0.002]])
    # баганууд: (B,E) = (0,0), (0,1), (1,0), (1,1) — сүүлийн эцэг хамгийн хурдан өөрчлөгдөнө
    p_a = [0.001, 0.29, 0.94, 0.95]
    cpd_a = TabularCPD("Alarm", 2, [[1 - p for p in p_a], p_a],
                       evidence=["Burglary", "Earthquake"], evidence_card=[2, 2])
    cpd_j = TabularCPD("JohnCalls", 2, [[0.95, 0.10], [0.05, 0.90]],
                       evidence=["Alarm"], evidence_card=[2])
    cpd_m = TabularCPD("MaryCalls", 2, [[0.99, 0.30], [0.01, 0.70]],
                       evidence=["Alarm"], evidence_card=[2])
    model.add_cpds(cpd_b, cpd_e, cpd_a, cpd_j, cpd_m)
    return model


# P(var = 1 | evidence)-ийг 4 оронтой буцаана
def p1(infer, var, evidence=None):
    q = infer.query([var], evidence=evidence or {}, show_progress=False)
    return round(float(q.values[1]), 4)


# Хоёр хувьсагч нотолгоо өгөгдсөн үед d-холбогдсон (хамааралтай) эсэх
def dependent(model, x, y, observed=None):
    trail = model.active_trail_nodes(x, observed=observed or [])[x]
    return y in trail


def main():
    # ---- Алхам 1
    print("=== Алхам 1: Rain -> WetGrass ===")
    rm = rain_model()
    print("check_model:", rm.check_model())
    print("P(Rain=1 | WetGrass=1) =", p1(VariableElimination(rm), "Rain", {"WetGrass": 1}),
          " (гараар 0.18/0.26 = 0.6923)")

    # ---- Алхам 3
    print("\n=== Алхам 3: Alarm сүлжээ ===")
    model = alarm_model()
    print("check_model:", model.check_model())
    print("nodes:", list(model.nodes()))
    print("edges:", list(model.edges()))
    print(model.get_cpds("Alarm"))
    infer = VariableElimination(model)

    # ---- Алхам 4
    print("\n=== Алхам 4: Prior ===")
    for var, exp in [("JohnCalls", 0.0521), ("MaryCalls", 0.0117), ("Alarm", 0.0025)]:
        print(f"P({var}=1) = {p1(infer, var)}   хүлээгдэх {exp}")

    # ---- Алхам 5
    print("\n=== Алхам 5: Posterior ===")
    rows = [("Burglary", {"JohnCalls": 1}, 0.0163, "Diagnostic"),
            ("Burglary", {"JohnCalls": 1, "MaryCalls": 1}, 0.2842, "Diagnostic"),
            ("Earthquake", {"JohnCalls": 1, "MaryCalls": 1}, 0.1761, "Diagnostic"),
            ("Alarm", {"JohnCalls": 1, "MaryCalls": 1}, 0.7607, "Diagnostic"),
            ("Burglary", {"JohnCalls": 1, "MaryCalls": 0}, 0.0051, "Diagnostic"),
            ("JohnCalls", {"Burglary": 1}, 0.8490, "Predictive")]
    for var, ev, exp, kind in rows:
        print(f"P({var}=1 | {ev}) = {p1(infer, var, ev)}   хүлээгдэх {exp}  [{kind}]")

    # ---- Алхам 6
    print("\n=== Алхам 6: Explaining away ===")
    for ev, exp in [({"Alarm": 1}, 0.3736), ({"Alarm": 1, "Earthquake": 1}, 0.0033),
                    ({"Alarm": 1, "Earthquake": 0}, 0.4848)]:
        print(f"P(Burglary=1 | {ev}) = {p1(infer, 'Burglary', ev)}   хүлээгдэх {exp}")
    print("\nactive_trail_nodes('Burglary'):", model.active_trail_nodes("Burglary"))
    print("active_trail_nodes('Burglary', observed=['Alarm']):",
          model.active_trail_nodes("Burglary", observed=["Alarm"]))
    print("local_independencies('JohnCalls'):", model.local_independencies("JohnCalls"))
    print("\nХос / нотолгоо / pgmpy-ийн дүгнэлт:")
    for x, y, obs in [("Burglary", "Earthquake", []), ("Burglary", "Earthquake", ["Alarm"]),
                      ("JohnCalls", "MaryCalls", []), ("JohnCalls", "MaryCalls", ["Alarm"]),
                      ("Burglary", "JohnCalls", ["Alarm"])]:
        print(f"  {x} – {y}, нотолгоо {obs or 'байхгүй'}: "
              f"{'хамааралтай' if dependent(model, x, y, obs) else 'хамааралгүй'}")

    # ---- Алхам 8
    print("\n=== Алхам 8: Sampling ===")
    from pgmpy.sampling import BayesianModelSampling
    from pgmpy.factors.discrete import State
    sampler = BayesianModelSampling(model)
    ev = [State("JohnCalls", 1), State("MaryCalls", 1)]
    print(f"{'N':>8} {'P(J=1) forward':>15} {'хүлээн авсан':>13} {'P(B=1|J,M) rejection':>21}")
    for n in [1000, 10000, 100000]:
        data = sampler.forward_sample(size=n, seed=1, show_progress=False)
        pj = data["JohnCalls"].mean()
        acc = sampler.rejection_sample(evidence=ev, size=n, seed=1, show_progress=False)
        # pgmpy-ийн rejection_sample нь size ширхэг ХҮЛЭЭН АВСАН түүвэр буцаадаг тул
        # заавар дахь "N оролдлогоос хэд үлдсэн бэ" гэдгийг forward түүврээс тоолно.
        kept = data[(data["JohnCalls"] == 1) & (data["MaryCalls"] == 1)]
        pb_kept = kept["Burglary"].mean() if len(kept) else float("nan")
        print(f"{n:>8} {pj:>15.4f} {len(kept):>13} {pb_kept:>21.4f}"
              f"   (pgmpy rejection_sample, {len(acc)} түүвэр: {acc['Burglary'].mean():.4f})")


if __name__ == "__main__":
    main()
