"""Check the claims in the "Verify the F-16 engine" project with the Z3 theorem prover.

    pip install z3-solver
    python verify/f110.py

The equations come from the F110 simulator (farikonsec/f110-simulator). They are an
educational model in exact arithmetic. A proof here says nothing about a real engine.
"""
import sys
from z3 import *

Q = RealVal
unexpected = 0


def check(name, claim, *given, holds=True):
    """Ask Z3 for a case that satisfies `given` and breaks `claim`."""
    global unexpected
    s = Solver()
    s.set(timeout=60000)
    s.add(*given, Not(claim))
    r = s.check()
    word = "proved" if r == unsat else "BROKEN" if r == sat else "UNKNOWN"
    ok = r == (unsat if holds else sat)
    unexpected += not ok
    print(f"{word:8} {name}{'' if ok else '   <-- unexpected'}")


def unit(*xs):
    return [And(0 <= x, x <= 1) for x in xs]


# --- Steady running. N1 is the fan shaft speed and N2 the core shaft speed, from 0 to 1.
N1, N2, boost = Reals("N1 N2 boost")
speeds = unit(N1, N2, boost)
ROOM = Q("292.15")                # 19 C in kelvin
FAN_RISE = Q(130)
CP_AIR, CP_GAS = Q("1.005"), Q("1.148")   # textbook heat capacities, kJ per kg per degree
BYPASS = Q("0.76")                # kg of bypass air per kg of core air
OLD = dict(core=Q(365), hp=Q(325), lp=Q(179))
NEW = dict(core=Q(420), hp=Q(370), lp=Q(205))


def root(name, ratio):
    """x = ratio ** (1 / 3.5), written without fractional powers as x**7 = ratio**2."""
    x = Real(name)
    return x, [x > 0, x * x * x * x * x * x * x == ratio * ratio]


fan_root, F = root("fan_root", Q("3.4"))
core_root, C = root("core_root", Q("30.7") / Q("3.4"))
check("Fan heats the air by at least the minimum", FAN_RISE * N1 * N1 >= ROOM * (fan_root - 1) * N1 * N1, *speeds, *F)

inlet = ROOM + FAN_RISE * N1 * N1
least = inlet * (core_root - 1) * N2 * N2
check("Compressor, original 365", OLD["core"] * N2 * N2 >= least, *speeds, *C, holds=False)
check("Compressor, repaired 420", NEW["core"] * N2 * N2 >= least, *speeds, *C)
check("Compressor, repaired, at most 90% efficient", Q("0.9") * NEW["core"] * N2 * N2 >= least, *speeds, *C)

p = Real("p")
check("Combustor never raises pressure", p * (1 - Q("0.05") * N2 * N2) <= p, *speeds, p > 0)
check("Afterburner never raises pressure", p * (1 - Q("0.035") * N1 * N1 - Q("0.05") * boost * N1) <= p, *speeds, p > 0)


def shafts(gas, comp):
    core = gas["hp"] * N2 * N2 * CP_GAS >= comp["core"] * N2 * N2 * CP_AIR
    fan = gas["lp"] * N1 * N1 * CP_GAS >= (1 + BYPASS) * FAN_RISE * N1 * N1 * CP_AIR
    return core, fan


check("Core shaft, original numbers", shafts(OLD, OLD)[0], *speeds)
check("Fan shaft, original numbers", shafts(OLD, OLD)[1], *speeds, holds=False)
check("Core shaft, only the compressor repaired", shafts(OLD, NEW)[0], *speeds, holds=False)
check("Core shaft, all repaired", shafts(NEW, NEW)[0], *speeds)
check("Fan shaft, all repaired", shafts(NEW, NEW)[1], *speeds)

# --- Control loop. One frame from any allowed state. e = 1 - exp(-rate * dt) lies in [0, 1).
low, high, opening = Reals("low high opening")
demand, wet, warm, spin, e1, e2, e3, move, elapsed = Reals("demand wet warm spin e1 e2 e3 move elapsed")
lit = Bool("lit")


def ease(a, b, e):
    gap = If(a - b < 0, b - a, a - b)
    return If(gap < Q("0.0008"), b, a + (b - a) * e)


low2 = ease(low, If(lit, warm * (Q("0.31") + Q("0.69") * demand), 0), e1)
high2 = ease(high, If(lit, Q("0.21") * spin + warm * (Q("0.375") + Q("0.415") * demand), 0), e2)
burn = And(lit, wet > 0, high2 > Q("0.96"), low2 > Q("0.92"), elapsed >= Q("4.7"))
boost2 = ease(boost, If(burn, Q("0.17") + Q("0.83") * wet, 0), e3)
frame = unit(low, high, boost, demand, wet, warm, spin, e1, e2, e3)
check("Speeds and flame stay from 0 to 1", And(*unit(low2, high2, boost2)), *frame)
check("Flame grows only when lit, past MIL, both shafts fast", And(lit, wet > 0, low2 > Q("0.92"), high2 > Q("0.96")), *frame, boost2 > boost)

# With the afterburner off, the flame fades at rate 7 and the fan slows at 1.94 or less.
# For any frame of at least a millisecond that keeps e3 - e1 above 0.005. The gap has to
# cover ease(), which jumps the last 0.0008 to its target.
faster = e3 - e1 >= Q("0.005")
link = lambda b, l: Or(b <= l / Q("0.92") + Q("0.001"), b <= Q("0.3"))
goal = lambda b, l: 52 - 37 * l + 67 * b
check("Invariant starts true with the engine off", link(Q(0), Q(0)))
check("Invariant survives every frame", link(boost2, low2), *frame, faster, link(boost, low))
check("Invariant keeps the nozzle target from 0 to 100", And(goal(boost, low) >= 0, goal(boost, low) <= 100), *frame, link(boost, low))
nxt = opening + move
check("Nozzle opening stays from 0 to 100", And(nxt >= 0, nxt <= 100), *frame, link(boost, low), opening >= 0, opening <= 100,
      Or(And(move >= 0, nxt <= goal(boost, low)), And(move <= 0, nxt >= goal(boost, low))))
check("Without the invariant the nozzle claim is not safe", goal(boost, low) <= 100, *frame, holds=False)

print("\nEvery result matches the project." if not unexpected else f"\n{unexpected} unexpected result(s).")
sys.exit(bool(unexpected))
