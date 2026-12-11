
BOT_NAME = "Anti-Strategy"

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


def bot_s22c143b(my_history, opp_history, rnd):
    my, opp = my_history, opp_history
    n = len(opp)
    if n == 0:
        return "C" 

    if n >= PROBE and _is_unresponsive(my, opp):
        
        if n >= PROBE + 10 and opp[-10:].count("C") == 10:
            return "C"
        return "D"

    unprovoked = sum(1 for t in range(n)
                     if opp[t] == "D" and (t == 0 or my[t - 1] == "C"))
    if unprovoked >= 2 and not (n >= 10 and opp[-10:].count("C") == 10):
        return "D"

    forgiven = sum(1 for t in range(1, n) if my[t] == "C" and opp[t - 1] == "D")
    if (n >= 2 and my[-2] == "D" and opp[-2] == "C"
            and my[-1] == "C" and opp[-1] == "D"
            and forgiven < 1 + n // 50):
        return "C"

    return opp[-1]
