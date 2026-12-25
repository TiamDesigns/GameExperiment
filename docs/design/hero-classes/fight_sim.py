"""Paper test of the proposed hero kits, version 3: a main resource per class and a second one per path.
Finds the best line of play for each kit against test enemies at three levels of defense.
Run: python fight_sim.py [results.json]      Every number is a starting guess, not a decision."""
import json, sys
MAXHP, LIMIT = 100, 10
ENEMIES = {
  "Bruiser": dict(hp=(90,),      hit=lambda t: 36 if t % 3 == 0 else 0, guard=0),
  "Pack":    dict(hp=(32,32,32), hit=lambda t: 5,  guard=0),
  "Big Pack": dict(hp=(70,70,70), hit=lambda t: 5, guard=0),   # a tougher group, only for Last Ticket
  "Shell":   dict(hp=(80,),      hit=lambda t: 10, guard=3),   # halves the first 3 hits
  "Guide":   dict(hp=(90,),      hit=lambda t: 12, guard=0),   # the design guide's enemy
}
SKILL = {"none": lambda t: False, "half": lambda t: t % 2 == 0, "all": lambda t: True}
cap = lambda v: max(0, min(100, v))
heal = lambda me, n: min(MAXHP, me + n)
front = lambda hp: next((i for i, h in enumerate(hp) if h > 0), 0)

def strike(hp, g, i, d):
    hp = list(hp)
    if hp[i] <= 0: return tuple(hp), g
    if g > 0: d, g = d // 2, g - 1
    hp[i] = max(0, hp[i] - d); return tuple(hp), g
def splash(hp, g, d):
    for i in range(len(hp)):
        if hp[i] > 0: hp, g = strike(hp, g, i, d)
    return hp, g

# A kit yields (action, state, my health, enemy health, guard, share of the next enemy turn that lands).
# State is (main resource, path state).
def warrior(s, me, hp, g):
    r, x = s; f = front(hp)
    yield "Shovel Swing", (cap(r + 20), x), me, *strike(hp, g, f, 10), 1
    if r >= 40: yield "Hammer Down", (r - 40, x), me, *strike(hp, g, f, 36), 1
    if r >= 30: yield "Wide Swing", (r - 30, x), me, *splash(hp, g, 15), 1
    if r >= 20: yield "Bank the Fire", (r - 20, x), heal(me, 14), hp, g, .5
def steel(s, me, hp, g):                       # x = Spikes in the front enemy, up to 3
    r, x = s; f = front(hp)
    keep = lambda h: min(3, x + 1) if h[f] > 0 else 0
    h, k = strike(hp, g, f, 10 + 4 * x); yield "Shovel Swing", (cap(r + 20), keep(h)), me, h, k, 1
    if r >= 40:
        h, k = strike(hp, g, f, 36); yield "Hammer Down", (r - 40 + (20 if x else 0), keep(h)), me, h, k, 1
    if r >= 30: yield "Wide Swing", (r - 30, 0), me, *splash(hp, g, 15), 1
    if r >= 20: yield "Bank the Fire", (r - 20, 0), heal(me, 14), hp, g, .5
    if r >= 80 and x == 3:
        h, k = hp, g
        for _ in range(3): h, k = strike(h, k, f, 36)
        yield "Race the Machine", (r - 80, 0), me - 18, h, k, 1
def oath(s, me, hp, g):                        # x = Steam, 0 to 6. Each adds 2 damage, or 1 to a group hit
    r, x = s; f = front(hp)
    yield "Shovel Swing", (cap(r + 20), x), me, *strike(hp, g, f, 10 + 2 * x), 1
    if r >= 40: yield "Hammer Down", (r - 40, x), me, *strike(hp, g, f, 36 + 2 * x), 1
    if r >= 30: yield "Wide Swing", (r - 30, x), me, *splash(hp, g, 15 + x), 1
    if r >= 20: yield "Bank the Fire", (r - 20, max(0, x - 3)), heal(me, 14 + 3 * min(3, x)), hp, g, .5
    if r >= 30 and x: yield "Clear the Road", (r - 30, 0), me, *splash(hp, g, 8 * x), 1
def boil(s, me, hp, g):                        # one more Steam each turn. Past 6 it bursts for 25 health
    r, x = s
    return ((r, x + 1), me, hp, g) if x < 6 else ((r, 0), me - 25, hp, g)
def oath_hit(s, hits): return (s[0], min(6, s[1] + bool(hits))), sum(hits)
def warden(s, me, hp, g):                      # x = Ghosts, up to 3. Starts with one kept from an earlier fight
    r, x = s; n = sum(h > 0 for h in hp); f = front(hp)
    for name, st, m, h, k, sh in warrior(s, me, hp, g):
        if name == "Shovel Swing": h, k = strike(hp, g, f, 10 + 4 * x)      # each Ghost held adds 4
        yield name, (st[0], x), m, h, k, sh / n if name == "Bank the Fire" else sh
    if r >= 20 and x < 3:
        for i, v in enumerate(hp):
            if 0 < v <= FULL[0] / 3: yield "Name the Ghost", (r - 20, x + 1), me, hp[:i] + (0,) + hp[i+1:], g, 1
    if r >= 30 and x:
        h, k = hp, g
        for _ in range(x):
            if any(h): h, k = strike(h, k, front(h), 25)
        yield "Open the Gate", (r - 30, 0), me, h, k, 1
FULL = [0]                                     # full health of the current test enemy

def rogue(s, me, hp, g):
    e, x = s; f = front(hp)
    if e >= 20: yield "Quick Cut", (e - 20, x), me, *strike(hp, g, f, 10), 1
    if e >= 60: yield "Backstab", (e - 60, x), me, *strike(hp, g, f, 30), 1
    if e >= 45: yield "Toss Fuse", (e - 45, x), me, *splash(hp, g, 11), 1
    if e >= 35: yield "Smoke Slip", (e - 35, x), heal(me, 10), hp, g, 0
def fox(s, me, hp, g):                         # x = Lamps, up to 3
    e, x = s
    for name, st, m, h, k, sh in rogue(s, me, hp, g):
        yield name, (st[0], min(3, x + 1) if name == "Quick Cut" else x), m, h, k, sh
    if x >= 2: yield "Decoy", (e, x - 2), me, *strike(hp, g, front(hp), 12), 0
    if x >= 3 and e >= 50: yield "The Train That Wasn't", (e - 50, 0), me, *splash(hp, g, 30), 0

def threads(s, me, hp, g):                     # x = (Threads on each enemy, enemies turned on themselves)
    e, (t, _) = s; f = front(hp); n = len(hp); no = (0,) * n
    for name, st, m, h, k, sh in rogue(s, me, hp, g):
        for i in range(n):                     # Pull One, Pull All: half the damage reaches the other tied enemies
            d = hp[i] - h[i]
            if t[i] and d and name != "Toss Fuse":
                for j in range(n):
                    if j != i and t[j] and h[j] > 0: h, k = strike(h, k, j, d // 2)
        yield name, (st[0], (tuple(a if h[i] > 0 else 0 for i, a in enumerate(t)), no)), m, h, k, sh
    if e >= 20:
        for p in {(3,) + (0,) * (n - 1), (1,) * n if n == 3 else (3,), (0, 2, 1)[:n] if n == 3 else (3,), (0, 0, 3)[:n] if n == 3 else (3,)}:
            if p != t and all(hp[i] > 0 or not a for i, a in enumerate(p)): yield "Tie-Down", (e - 20, (p, no)), me, hp, g, 1
    if e >= 70 and sum(t) == 3:
        h, k = hp, g
        for i, a in enumerate(t):
            for _i in range(a): h, k = strike(h, k, i, 15)
        yield "Every Story Is Mine", (e - 70, (no, tuple(int(a > 0) for a in t))), me, h, k, 1
def boxcar(s, me, hp, g):                      # x = (Momentum 0 to 5, last move, Pull the Pin used)
    e, (x, last, pin) = s; f = front(hp)
    base = [("Quick Cut", 20, lambda: strike(hp, g, f, 10 + 3 * x), 0, 1), ("Backstab", 60, lambda: strike(hp, g, f, 30 + 3 * x), 0, 1),
            ("Toss Fuse", 45, lambda: splash(hp, g, 11 + x), 0, 1), ("Smoke Slip", 35, lambda: (hp, g), 10, 0)]
    for name, cost, hit, hp_back, sh in base:
        if e < cost: continue
        yield name, (e - cost, (0 if name == last else min(5, x + 1), name, pin)), heal(me, hp_back), *hit(), sh
        if name == last and x and not pin: yield name + " (pin pulled)", (e - cost, (x, name, 1)), heal(me, hp_back), *hit(), sh
    if e >= 40 and x >= 3: yield "End of the Line", (e - 40, (0, "End of the Line", pin)), me, *strike(hp, g, f, 15 * x), 1

def mage(s, me, hp, g):
    m, x = s; f = front(hp)
    yield "Spark", (cap(m + 10), x), me, *strike(hp, g, f, 6), 1
    if m >= 40: yield "Firebox", (m - 40, x), me, *strike(hp, g, f, 28), 1
    if m >= 45: yield "Cinder Wave", (m - 45, x), me, *splash(hp, g, 12), 1
    yield "Take On Water", (cap(m + 45), x), heal(me, 8), hp, g, .5
def soul(s, me, hp, g):                        # x = (tickets on each enemy, enemies already frozen)
    m, (t, froz) = s; n = len(hp)
    for name, st, me2, h, k, sh in mage((m, 0), me, hp, g):
        if name == "Take On Water": yield name, (st[0], (t, froz)), me2, h, k, sh; continue
        t2 = [min(3, a + 1) if h[i] != hp[i] else a for i, a in enumerate(t)]
        for i in range(n):                     # Night Procession: tickets hop on to the next enemy
            if hp[i] > 0 and h[i] == 0 and any(h):
                j = front(h); t2[j] = min(3, t2[j] + t2[i]); t2[i] = 0
        fz, stopped = list(froz), 0
        for i in range(n):                     # Paper Seal: once per enemy per fight
            if t2[i] == 3 and h[i] > 0 and not fz[i]: fz[i] = 1; stopped += 1
        alive = sum(v > 0 for v in h) or 1
        yield name, (st[0], (tuple(t2), tuple(fz))), me2, h, k, sh * (1 - stopped / alive)
    if m >= 60 and any(a == 3 and hp[i] > 0 for i, a in enumerate(t)):
        yield "Last Ticket", (m - 60, ((0,) * n, froz)), me, *splash(hp, g, 60), 1

def signal(s, me, hp, g):                      # x = (Signals lit in order, bonus on the next spell, enemy turns to skip)
    m, (p, plus, skip) = s; f = front(hp); skip = max(0, skip - 1)
    spells = [("Spark", -10, lambda a: strike(hp, g, f, 6 + a)), ("Firebox", 40, lambda a: strike(hp, g, f, 28 + a)), ("Cinder Wave", 45, lambda a: splash(hp, g, 12 + a // 2))]
    for name, cost, hit in spells:
        if m >= cost and p < 3:                # red halves the next hit, amber adds 10, green gives 15 Mana
            yield name, (cap(m - cost + (15 if p == 2 else 0)), (p + 1, 10 if p == 1 else 0, skip)), me, *hit(plus), .5 if p == 0 else 1
        if p == 3: yield name + " (free)", (m, (0, 0, skip)), me, *hit(plus), 1
    if m >= 60 and p == 3: yield "Hold All Trains", (m - 60, (0, 0, 2)), me, hp, g, 1
    yield "Take On Water", (cap(m + 45), (p, plus, skip)), heal(me, 8), hp, g, .5
def signal_hit(s, hits): return s, 0 if s[1][2] else sum(hits)
def timekeeper(s, me, hp, g):                  # x = Departures: (turns left, damage, hits everyone), up to 3
    m, x = s; f = front(hp)
    for name, st, m2, h, k, sh in mage((m, 0), me, hp, g): yield name, (st[0], x), m2, h, k, sh
    if len(x) < 3:
        for name, cost, d, al in (("Spark", -10, 6, 0), ("Firebox", 40, 28, 0), ("Cinder Wave", 45, 12, 1)):
            if m >= cost:
                for w in (1, 2, 3): yield f"{name} in {w}", (cap(m - cost), tuple(sorted(x + ((w + 1, d + (3 if al else 5) * w, al),)))), me, hp, g, 1
    if m >= 80 and x:
        h, k = hp, g
        for _, d, al in x:
            if any(h): h, k = splash(h, k, d) if al else strike(h, k, front(h), d)
        yield "Grand Timetable", (m - 80, x), me, h, k, 1
def depart(s, me, hp, g):                      # Departures land at the end of the Mage's turn
    m, x = s; now = [c for c in x if c[0] == 1]
    for _, d, al in now:
        if any(hp): hp, g = splash(hp, g, d) if al else strike(hp, g, front(hp), d)
    return (cap(m + (15 * len(now) if len(now) > 1 else 0)), tuple((w - 1, d, al) for w, d, al in x if w > 1)), me, hp, g

def priest(s, me, hp, g):
    m, x = s; f = front(hp)
    if m >= 15: yield "Smite", (m - 15, x), heal(me, 3), *strike(hp, g, f, 9), 1
    if m >= 45: yield "Searchlight", (m - 45, x), me, *strike(hp, g, f, 27), 1
    if m >= 30: yield "Mend", (m - 30, x), heal(me, 24), hp, g, 1
    if m >= 40: yield "Vigil", (m - 40, x), heal(me, 6), *splash(hp, g, 10), 1
def marigold(s, me, hp, g):                    # x = turns left on each candle
    m, x = s
    for name, st, me2, h, k, sh in priest(s, me, hp, g):
        yield name, (st[0], tuple(sorted(x + (3,))[-3:]) if name == "Smite" else x), me2, h, k, sh
    if m >= 50 and x: yield "They All Came", (m - 50, ()), heal(me, 6 * len(x)), *strike(hp, g, front(hp), 18 * len(x)), 1
def burn(s, me, hp, g):                        # candles burn at the end of the Priest's turn
    m, x = s
    for _ in x:
        if any(hp): hp, _g = strike(hp, 0, front(hp), 3)
        me = heal(me, 2)
    return (cap(m + 5 * sum(c == 1 for c in x)), tuple(c - 1 for c in x if c > 1)), me, hp, g

def toll(s, me, hp, g):                        # x = (Coins, health paid this fight up to 60)
    m, (c, paid) = s
    for buy in (0, 1):                         # once a turn, pay 10 health for a Coin
        if buy and (me <= 10 or c == 3): continue
        me1, c1, p1 = me - 10 * buy, c + buy, min(60, paid + 10 * buy)
        for use in (0, 1):                     # a Coin covers 30 Mana of a spell
            if use > c1: continue
            for name, st, me2, h, k, sh in priest((m + 30 * use, 0), me1, hp, g):
                if use and m + 30 - st[0] < 30: continue
                dead = sum(a > 0 and b == 0 for a, b in zip(hp, h))
                yield ("Pay, " if buy else "") + name + (" with a Coin" if use else ""), (st[0], (min(3, c1 - use + dead), p1)), heal(me2, 10 * dead), h, k, sh
        if m >= 40 and c1 == 3: yield ("Pay, " if buy else "") + "Far Shore", (m - 40, (0, p1)), me1, *strike(hp, g, front(hp), 2 * p1), 1
def stove(s, me, hp, g):                       # x = (Warmth up to 5, cold turns, turns the spirit still blocks)
    m, (w, cold, block) = s
    for name, st, me2, h, k, sh in priest((m, 0), me, hp, g):
        full = {"Smite": 3, "Vigil": 6, "Mend": 24}.get(name, 0)
        w2 = w + (3 if name == "Mend" else 0) + (1 if full and me + full > MAXHP else 0)
        yield name, (st[0], (min(5, w2), cold, block)), me2, h, k, sh
    if m >= 40 and w >= 3: yield "Carry the Coals", (m - 40, (w - 3, cold, 2)), me, hp, g, 1
def spirit(s, me, hp, g):
    m, (w, cold, block) = s
    if block: hp, g = splash(hp, g, 12)
    if w: w, cold = w - 1, 0; hp, g = strike(hp, g, front(hp), 8) if any(hp) else (hp, g)
    else: cold += 1
    if cold == 2: m, cold = max(0, m - 10), 0
    return (m, (w, cold, block)), me, hp, g
def stove_hit(s, hits):
    m, (w, cold, block) = s
    return (m, (w, cold, max(0, block - 1))), 0 if block else sum(hits)

same = lambda s, me, hp, g: (s, me, hp, g)
# kit: start state, actions, end of my turn, gain each round, gain when attacked, gain on a clean parry or dodge
KITS = {
  "Warrior": (lambda n: (0, 0),   warrior, same, 0, 10, 10),
  "Rogue":   (lambda n: (100, 0), rogue,   same, 25, 0, 10),
  "Mage":    (lambda n: (100, 0), mage,    same, 0, 0, 10),
  "Priest":  (lambda n: (100, 0), priest,  same, 10, 0, 10),
  "Steel Driver":    (lambda n: (0, 0),   steel, same, 0, 10, 10),
  "Fox Engineer":    (lambda n: (100, 0), fox,   same, 25, 0, 10),
  "Soul Conductor":  (lambda n: (100, ((0,) * n, (0,) * n)), soul, same, 0, 0, 10),
  "Marigold Keeper": (lambda n: (100, ()), marigold, burn, 10, 0, 10),
  "Oath Smith":      (lambda n: (0, 0), oath, boil, 0, 10, 10),
  "Door Warden":     (lambda n: (0, 1), warden, same, 0, 10, 10),
  "Threadpuller":    (lambda n: (100, ((0,) * n, (0,) * n)), threads, same, 25, 0, 10),
  "Boxcar Rider":    (lambda n: (100, (0, "", 0)), boxcar, same, 25, 0, 10),
  "Signal Caller":   (lambda n: (100, (0, 0, 0)), signal, same, 0, 0, 10),
  "Star Timekeeper": (lambda n: (100, ()), timekeeper, depart, 0, 0, 10),
  "Toll Keeper":     (lambda n: (100, (0, 0)), toll, same, 10, 0, 10),
  "Stove Keeper":    (lambda n: (100, (2, 0, 0)), stove, spirit, 10, 0, 10),
}
ON_HIT = {"Oath Smith": oath_hit, "Signal Caller": signal_hit, "Stove Keeper": stove_hit}
BASE = ("Warrior", "Rogue", "Mage", "Priest")

def round_end(kit, s, attacked, clean):
    """Resource gained between turns. Attacks and parries count once a round, however many enemies there are."""
    _, _, _, regen, hurt, parry = KITS[kit]
    return (cap(s[0] + regen + (parry if attacked and clean else hurt if attacked else 0)), s[1])

def best(kit, enemy, skill, only=None, limit=LIMIT):
    """Fewest turns to win, then most health left. Keeps the best line for each state."""
    start, act, end = KITS[kit][:3]; e = ENEMIES[enemy]; FULL[0] = e["hp"][0]
    layer = {(start(len(e["hp"])), e["hp"], e["guard"]): (MAXHP, [])}
    for t in range(1, limit + 1):
        nxt, wins = {}, []
        for (s, hp, g), (me, log) in layer.items():
            for name, s2, me2, h2, g2, share in act(s, me, hp, g):
                if only and name not in only: continue
                s3, me3, h3, g3 = end(s2, me2, h2, g2)
                if me3 <= 0: continue
                row = dict(turn=t, action=name, damage=sum(hp) - sum(h3), before=s, after=s3, foe=list(h3))
                if not any(h3): wins.append((me3, log + [dict(row, health=me3)])); continue
                hit, clean = e["hit"](t), SKILL[skill](t)
                hits = [hit * share] * sum(h > 0 for h in h3) if hit and not clean else []
                if kit == "Threadpuller":      # each Thread takes 3 off that enemy's hit, and a turned enemy hits itself
                    tied, turned = s3[1]
                    hits = [max(0, hit - 3 * tied[i]) * share for i, h in enumerate(h3) if h > 0 and not turned[i]] if hits else []
                    if hit and any(turned): h3 = tuple(max(0, h - hit) if turned[i] else h for i, h in enumerate(h3))
                    s3 = (s3[0], (tied, (0,) * len(h3)))
                    if not any(h3): wins.append((me3, log + [dict(row, foe=list(h3), health=me3)])); continue
                if kit in ON_HIT: s3, dmg = ON_HIT[kit](s3, hits)
                else: dmg = sum(hits)
                me3 -= int(dmg)
                if me3 <= 0: continue
                s3 = round_end(kit, s3, bool(hit and share), clean)
                key = (s3, h3, g3)
                if key not in nxt or nxt[key][0] < me3: nxt[key] = (me3, log + [dict(row, health=me3)])
        if wins:
            # Between equal results, show the line that hits hardest early.
            me, log = max(wins, key=lambda w: (w[0], sum(r["damage"] * (t - r["turn"]) for r in w[1]))); return t, me, log
        layer = nxt
        if not layer: return None
    return None

ROUTINE = {"Warrior": ["Shovel Swing", "Shovel Swing", "Hammer Down"] * 2,
           "Rogue":   ["Backstab", "Backstab", "Quick Cut", "Quick Cut", "Quick Cut", "Quick Cut"],
           "Mage":    ["Firebox", "Firebox", "Take On Water", "Firebox", "Take On Water", "Firebox"],
           "Priest":  ["Smite", "Searchlight", "Smite", "Smite", "Searchlight", "Smite"]}
def rhythm(kit):
    """(action, resource at the start of the turn, damage) for six typical turns: hit for 12 each turn, no parries."""
    s, out = KITS[kit][0](1), []
    for want in ROUTINE[kit]:
        opts = {a[0]: a for a in KITS[kit][1](s, 100, (9999,), 0)}
        a = opts[want]; out.append((want, s[0], 9999 - a[3][0])); s = round_end(kit, a[1], True, False)
    return out

if __name__ == "__main__":
    res = {}
    for k in KITS:
        for en in ENEMIES:
            r = [best(k, en, q) for q in SKILL]; res[f"{k}/{en}"] = [x and [x[0], x[1], [y["action"] for y in x[2]]] for x in r]
            print(f"{k:16}{en:8}", "  ".join(f"{q}: {x[0]}t {x[1]:3}hp" if x else f"{q}: LOSES" for q, x in zip(SKILL, r)), res[f"{k}/{en}"][0] and res[f"{k}/{en}"][0][2])
    print("\nOne button only, no parries, guide enemy:")
    for k, b in zip(BASE, ("Shovel Swing", "Quick Cut", "Spark", "Smite")):
        x = best(k, "Guide", "none", [b], 14); print(k, b, x[:2] if x else "loses")
    dump = dict(results=res, fights={k: best(k, "Guide", "none")[2] for k in KITS}, rhythm={k: rhythm(k) for k in BASE},
                last_ticket=best("Soul Conductor", "Big Pack", "none")[2])
    for k in KITS: print(k, [(r["action"], r["before"], r["damage"], r["health"]) for r in dump["fights"][k]])
    print(dump["rhythm"]); [print(r) for r in dump["last_ticket"]]
    if len(sys.argv) > 1: json.dump(dump, open(sys.argv[1], "w"), indent=1)
