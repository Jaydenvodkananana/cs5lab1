
BOT_NAME = "Anti-Strategy"

PAY = {("C", "C"): (3, 3), ("C", "D"): (0, 5),
       ("D", "C"): (5, 0), ("D", "D"): (1, 1)}

PROBE = 12


def _is_unresponsive(my, opp):
    n = len(opp)
    after_c = [opp[t] for t in range(1, n) if my[t - 1] == "C"]
    after_d = [opp[t] for t in range(1, n) if my[t - 1] == "D"]
    coop_rate = opp.count("C") / n
    if not 0.2 <= coop_rate <= 0.8 or len(after_c) < 3 or len(after_d) < 3:
        return False
    p_c = after_c.count("C") / len(after_c)
    p_d = after_d.count("C") / len(after_d)
    return abs(p_c - p_d) < 0.3


# Ашгийн хүснэгтээс ботын бүх шийдвэрийг гаргана.
def make_bot(pay):
    R = pay[("C", "C")][0]   # хоёулаа хамтрах
    S = pay[("C", "D")][0]   # би хамтарч, тэр урвах
    T = pay[("D", "C")][0]   # би урвах, тэр хамтрах (уруу татах)
    P = pay[("D", "D")][0]   # хоёулаа урвах

    # Өрсөлдөгч p магадлалтай C хийх үед хүлээгдэж буй ашиг хамгийн их нүүдэл
    def best_reply(p):
        ev_c = R * p + S * (1 - p)
        ev_d = T * p + P * (1 - p)
        return "C" if ev_c >= ev_d else "D"

    # Хамтын ажиллагаа хадгалах нь ашигтай юу: (C,C) нь (D,D)-ээс ба C/D ээлжлэхээс илүү
    coop_pays = R > P and 2 * R > T + S
    # Уруу таталт байгаа юу: урвавал илүү оноо авах боломжтой бол л өшөө хэрэгтэй
    temptation = T > R

    def bot(my_history, opp_history, rnd):
        my, opp = my_history, opp_history
        n = len(opp)

        if not coop_pays:
            # Хамтрах нь үнэ цэнэгүй: сүүлийн 5 нүүдлээр таамаглаад шууд хамгийн ашигтайг сонгоно
            recent = opp[-5:]
            p = (recent.count("C") + 1) / (len(recent) + 2)
            return best_reply(p)

        if n == 0:
            return "C"

        if n >= PROBE and _is_unresponsive(my, opp):
            if n >= PROBE + 10 and opp[-10:].count("C") == 10:
                return "C"
            return best_reply(opp.count("C") / n)

        if temptation:
            unprovoked = sum(1 for t in range(n)
                             if opp[t] == "D" and (t == 0 or my[t - 1] == "C"))
            if unprovoked >= 2 and not (n >= 10 and opp[-10:].count("C") == 10):
                return best_reply(0.0)

        forgiven = sum(1 for t in range(1, n) if my[t] == "C" and opp[t - 1] == "D")
        if (n >= 2 and my[-2] == "D" and opp[-2] == "C"
                and my[-1] == "C" and opp[-1] == "D"
                and forgiven < 1 + n // 50):
            return "C"

        return opp[-1]

    return bot


bot_s22c143b = make_bot(PAY)
