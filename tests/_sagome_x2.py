"""La sagoma di Antonio com'era in X2, a blocchi: la negativa del maialino (tests/test_regia.py). Non
serve al gioco, solo a provare che la misura la distingue dalla nuova."""
import math  # noqa: F401

R_SAGOMA = 1
SUOLO = 100


def antonio_a_blocchi(s):
    """L'eremita curvo nel saio col cappuccio, la barba lunga, il bastone a tau, la fiamma accesa nella
    mano (il fuoco e' luce, non sagoma) e il maialino ai piedi."""
    cx = 146
    for y in range(36, SUOLO):
        largo = 20 + (y - 36) * 14 // 64
        s.rett(cx - largo // 2 + (100 - y) // 16, y, largo, 1, R_SAGOMA)
    s.ellisse(cx + 2, 30, 9, 9, R_SAGOMA)                    # il cappuccio
    s.trapezio(cx + 10, 26, 40, 2, 6, R_SAGOMA)
    s.trapezio(cx - 5, 34, 52, 8, 3, R_SAGOMA)               # la barba
    s.rett(cx - 24, 22, 3, SUOLO - 22, R_SAGOMA)             # il bastone a tau
    s.rett(cx - 29, 20, 13, 3, R_SAGOMA)
    s.linea(cx - 4, 50, cx - 16, 58, R_SAGOMA, 4)            # il braccio verso la fiamma
    s.ellisse(cx + 30, 92, 12, 7, R_SAGOMA)                  # il maialino
    s.rett(cx + 16, 90, 5, 4, R_SAGOMA)
    s.rett(cx + 22, 84, 3, 3, R_SAGOMA)
    for gx in (cx + 22, cx + 27, cx + 34, cx + 38):
        s.rett(gx, 97, 2, 3, R_SAGOMA)
    s.rett(cx + 42, 88, 2, 2, R_SAGOMA)
    t = s.t
    return t
