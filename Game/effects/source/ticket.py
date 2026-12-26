"""Last Ticket, three ways. The ghost train runs along +X through enemies near the origin."""

from parts import *
import math

HITS = (-4.5, 0, 4.5)
CARS = (("engine", 0), ("tender", -7.95), ("coach", -16.6), ("coach", -28.1))


def car(kind, pal, path, turn, life, delay=0, blend="blend", steam=None, extra=(), solid=True, lamp=1.6, steam_every=1.0):
    base = dict(life=INF, die_with_parent=True)
    k = [
        node(
            "Body",
            **base,
            model="%s_%s" % (kind, pal),
            blend=blend,
            zwrite=True,
            color="#ffffffc8" if pal == "ghost" else "#ffffff",
            prio=2,
            glow=1.0
        ),
        node("Outline", **base, model="%s_%s_line" % (kind, pal), blend=blend, zwrite=True, prio=4),
    ]
    if kind != "tender":
        k.append(node("Lamps", **base, model=("%s_%s_lamp" % (kind, pal), 2), blend="solid", glow=lamp, prio=5))
    if kind == "engine":
        k += [
            node("Drivers", **base, pos=(x, 1.0, 0), spin=(0, 0, -14), size=(1, 1), model="axle_" + pal, blend=blend, zwrite=True, prio=2)
            for x in (-2.3, -0.35, 1.6)
        ]
        k.append(
            node("Headlight", **base, pos=(4.9, 3.75, 0), size=(4.5, 4.5), tex="glow", blend="add", glow=1.5, sprite="face", color="#fff3b0", prio=20)
        )
        k.append(
            node(
                "Beam",
                **base,
                pos=(4.9, 3.75, 0),
                rot=(0, 0, -96),
                grow3=((6, 13, 1), (6, 13, 1), "linear"),
                tex="shaft",
                blend="add",
                glow=0.9,
                sprite=(("face"), -0.5, 0, 0.5, 1),
                color="#fff3b070",
                prio=19
            )
        )
        if steam:
            t, e = steam
            k += [
                node(
                    "Chimney",
                    life=(40, 80),
                    count=INF,
                    every=steam_every,
                    bind=STAY,
                    pos=(3.4, 4.7, 0),
                    vel=((-0.03, 0.03), (0.05, 0.11), (-0.03, 0.03)),
                    rot=(0, 0, (-35, 35)),
                    spin=(0, 0, (-1.5, 1.5)),
                    grow=((0.6, 1.0), (2.4, 4.2), "outq"),
                    tex=t,
                    uv=S4,
                    blend="solid",
                    cut=0.3,
                    edge=(0.07, e),
                    fade=(0, 46),
                    sprite="face",
                    force=(drag(0.02),),
                    prio=8,
                )
            ]
            k += [
                node(
                    "Cylinder",
                    life=(20, 40),
                    count=INF,
                    every=1.6,
                    bind=STAY,
                    pos=(4.2, 0.7, s * 1.5),
                    vel=((0.0, 0.04), (0, 0.02), (s * 0.05, s * 0.11) if s > 0 else (s * 0.11, s * 0.05)),
                    rot=(0, 0, (-35, 35)),
                    grow=((0.3, 0.5), (0.9, 1.6), "outq"),
                    tex=t,
                    uv=S4,
                    blend="solid",
                    cut=0.3,
                    edge=(0.07, e),
                    fade=(0, 24),
                    sprite="face",
                    prio=7,
                )
                for s in (-1, 1)
            ]
    k += list(extra)
    return node(kind.title(), *k, life=life, delay=delay, path=path, turnpath=turn)


def straight(off, x0, speed, t0, t1, acc=0.0, y=0):
    "Location keys for a car that is `off` behind the engine."
    f = lambda t: x0 + speed * t + 0.5 * acc * t * t + off
    return [(t, round(f(t), 3), y, 0) for t in range(t0, t1 + 1, 6)]


def when(x, x0, speed, acc=0.0, nose=5.2):
    d = x - nose - x0
    return round(d / speed if acc == 0 else (-speed + math.sqrt(speed**2 + 2 * acc * d)) / acc)


def slam(x, d, c, c2, tex, e, z=0, r=1.0):
    return [
        flash((x, 1.8, z), 6.5 * r, c, 9, 1.4, d),
        star((x, 1.8, z), 6 * r, "#ffffff", 13, d),
        ring((x, 1.6, z), 5 * r, c, 20, 0.25, d, (0, 90, 0)),
        ring((x, 0.15, z), 6 * r, c, 24, 0.22, d),
        puffs((x, 1.2, z), 9, tex, (1.2, 2.4), 0.13 * r, (24, 46), (0.0, 0.08), 2, d, edge=(0.07, e), fade=28, prio=9),
        sparks((x, 1.5, z), 46, 0.2 * r, (c, c2), (20, 50), up=(0.04, 0.32), delay=d),
    ]


def face_tickets(d, life, to=(-9, 4.5, 0)):
    out = []
    for i, x in enumerate(HITS):
        for j in range(3):
            a = (x + (j - 1) * 0.5, 1.4 + (j == 1) * 0.55, 0.75)
            out.append(
                node(
                    "FaceTicket",
                    node(
                        "Paper",
                        life=life,
                        rot=(0, 0, (j - 1) * 9),
                        size=None,
                        grow3=((0.42, 0.84, 1), (0.42, 0.84, 1), "linear"),
                        tex="ticket",
                        blend="blend",
                        sprite="face",
                        prio=16,
                    ),
                    node("PaperGlow", life=life, size=(1.6, 1.6), tex="glow", blend="add", sprite="face", color="#ffc84070", prio=15),
                    life=life,
                    delay=d + j * 5 + i * 2,
                    move=(a, to, "inback"),
                )
            )
    return out


def big_ticket(at, d, life, size=(2.1, 4.2), rot=8, glowc="#ffc840"):
    return [
        node(
            "BigTicket",
            node(
                "BigGlow",
                life=INF,
                die_with_parent=True,
                size=(1, 1),
                grow3=((3.6, 2.4, 1), (3.6, 2.4, 1), "linear"),
                tex="glow",
                blend="add",
                glow=1.2,
                sprite="face",
                color=glowc + "a0",
                prio=15,
            ),
            life=life,
            delay=d,
            pos=at,
            turn=((0, 0, -200), (0, 0, rot), "outback"),
            grow3=((0.1, 0.1, 1), (size[0], size[1], 1), "outback"),
            tex="ticket",
            blend="blend",
            glow=1.1,
            sprite="face",
            prio=17,
        ),
        star(at, 6, "#fff3c0", 16, d + life - 4),
        flash(at, 9, glowc, 12, 1.5, d + life - 2),
    ]


def snow_tickets(at, n, area, d, over, vel=((-0.02, 0.02), (-0.03, -0.01), (-0.02, 0.02)), life=(80, 150), size=(0.22, 0.36), turb=1.4):
    a, b = size
    return node(
        "LooseTickets",
        life=life,
        count=n,
        every=over / n,
        delay=d,
        pos=((at[0] - area[0], at[0] + area[0]), (at[1] - area[1], at[1] + area[1]), (at[2] - area[2], at[2] + area[2])),
        vel=vel,
        rot=((0, 360),) * 3,
        spin=((-5, 5), (-5, 5), (-3, 3)),
        grow3=(((a, b), (a * 2, b * 2), 1), ((a, b), (a * 2, b * 2), 1), "linear"),
        tex="ticket",
        blend="blend",
        fade=(4, 24),
        sprite="flat",
        force=(turbulence(turb, 4), drag(0.015)),
        prio=14,
    )


def rails(d, life, color, x0=-17, n=17, step=2, glow=1.3):
    return [
        node(
            "Rail",
            life=life,
            delay=d + i * 1.5,
            pos=(x0 + step * i + step / 2, 0.05, 0),
            rot=(90, 0, 0),
            grow3=((step, 0.3, 1), (step, 2.5, 1), "outback"),
            tex="rails",
            uv=("fixed", 0, 0, 0.75, 1),
            blend="add",
            glow=glow,
            fade=(5, 40),
            sprite="flat",
            color=color,
            prio=1,
        )
        for i in range(n)
    ]


def express():
    T0 = 96
    sp = 0.62
    x0 = -26.0
    hit = [T0 + when(x, x0, sp) for x in HITS]
    t1 = 126
    G = "#7ff0dc"
    cars = [car(k, "ghost", straight(off, x0, sp, 0, t1), None, t1, T0, steam=("puff_ghost", "#0e3b52")) for k, off in CARS]
    wind = node(
        "Wind",
        life=(14, 26),
        count=70,
        every=1.1,
        delay=T0 + 10,
        pos=((-14, 8), (0.3, 5), (-2.6, 2.6)),
        vel=((0.5, 0.8), 0, 0),
        grow3=(((3, 7), (0.05, 0.12), 1), ((5, 9), 0.02, 1), "linear"),
        tex="streak",
        blend="add",
        glow=1.4,
        fade=(4, 8),
        sprite="face",
        color=("#b9fbee", "#4fe0c8"),
        prio=12,
    )
    save(
        "ticket_express",
        *face_tickets(0, 44),
        *big_ticket((-9, 4.5, 0), 40, 42, glowc="#ffc840"),
        *rails(66, 150, G),
        node(
            "FarLight",
            life=40,
            delay=T0 - 34,
            pos=(-15, 3.4, 0),
            grow=(1, 13, "inq"),
            tex="glow",
            blend="add",
            glow=1.5,
            fade=(8, 6),
            sprite="face",
            color="#fff3b0c0",
            prio=20,
        ),
        *cars,
        wind,
        *[s for x, h in zip(HITS, hit) for s in slam(x, h, "#a8fff0", "#fff3b0", "puff_ghost", "#0e3b52", 0, 1.15)],
        puffs(
            (0, 0.2, 0),
            60,
            "puff_ghost",
            (1.0, 2.2),
            0.04,
            (50, 90),
            (0.0, 0.025),
            90,
            T0 + 24,
            edge=(0.07, "#0e3b52"),
            fade=50,
            prio=3,
            gen=("line", (-14, 0, -1.6), (14, 0, 1.6), 0, 64),
        ),
        decal((0, 0, 0), 15, "glow", "#2fb0a060", 170, 66, fade=(30, 60)),
        motes((0, 0.4, 0), 90, (13, 4, 3), ("#d8fff4", "#6fdcd2"), (60, 110), over=60, delay=T0 + 50),
        snow_tickets((0, 3.5, 0), 26, (9, 1, 2), T0 + 60, 40),
        frames=330
    )


def from_below():
    # A jump: out of the ground at x = -11, over the enemies at 6 m, down through the last one at x = 11
    T0 = 92
    sp = 0.56
    R = 15.5
    yc = -10.0
    arc0 = math.pi / 2 + 0.98

    def at(s):  # s: meters along the path, 0 = top of the arc
        if s < -R * 1.5:
            s2 = s + R * 1.5
            a = math.pi / 2 + 1.5
            return (R * math.cos(a) + s2 * math.sin(a), (yc + R * math.sin(a) + s2 * -math.cos(a) * 1.0), math.degrees(a - math.pi / 2))
        if s > R * 1.5:
            s2 = s - R * 1.5
            a = math.pi / 2 - 1.5
            return (R * math.cos(a) + s2 * math.sin(a), yc + R * math.sin(a) - s2 * math.cos(a), math.degrees(a - math.pi / 2))
        a = math.pi / 2 - s / R
        return (R * math.cos(a), yc + R * math.sin(a), math.degrees(a - math.pi / 2))

    life = 146
    s0 = -R * 1.5 - 1

    def keys(off):
        p, r = [], []
        for t in range(0, life + 1, 4):
            x, y, d = at(s0 + sp * t + off)
            p.append((t, round(x, 3), round(y, 3), 0))
            r.append((t, 0, 0, round(d, 2)))
        return p, r

    cars = [car(k, "bone", *keys(off), life, T0, blend="solid", steam=("puff_soul", INK), lamp=1.8, steam_every=0.9) for k, off in CARS]
    out_t = T0 + 15
    in_t = T0 + 63
    ex = 11.4

    def hole(x, d, life):
        return [
            decal((x, 0, 0), 3.4, "scorch", "#0a0610ff", life, d, "blend", fade=(10, 40), y=0.04),
            decal((x, 0, 0), 4.6, "crack", "#c060ff", life, d, fade=(4, 50), glow=2, y=0.06),
            decal((x, 0, 0), 3.6, "wheel_mark", "#ff5ac0", life, d, spin=3, fade=(8, 40), glow=1.6, y=0.08),
            column((x, 0, 0), 2.6, 5.5, "rush", "#a040ffb0", life, d, (0.01, 0.035), 1.4, (12, 40), "cone_up"),
            motes((x, 0.2, 0), 40, (2.4, 1, 2.4), ("#ffb0ff", "#8a40ff"), (30, 60), rise=(0.03, 0.09), over=life, delay=d),
        ]

    def boom(x, d):
        return [
            flash((x, 1, 0), 15, "#c880ff", 12, 1.5, d),
            ring((x, 0.2, 0), 9, "#d8a0ff", 28, 0.2, d),
            dome((x, 0, 0), 5, "#b060ff", 20, d, glow=1.4),
            chunks((x, 0.5, 0), 20, "rock", (0.2, 0.6), 0.15, (0.16, 0.34), (46, 76), d, trail="puff_soul"),
            puffs((x, 0.4, 0), 22, "puff_soul", (1.6, 3), 0.15, (34, 66), (0.01, 0.08), 5, d, fade=40, prio=9),
            sparks((x, 1, 0), 80, 0.24, ("#ffd0ff", "#b060ff"), (24, 60), up=(0.08, 0.4), delay=d),
        ]

    save(
        "ticket_from_below",
        *face_tickets(0, 40, (-ex, 0.6, 0)),
        node(
            "Burn",
            life=30,
            delay=40,
            pos=(-ex, 0.1, 0),
            grow=(1, 9, "inq"),
            tex="glow",
            blend="add",
            glow=1.4,
            fade=(4, 6),
            sprite="face",
            color="#ff5ac0",
        ),
        *hole(-ex, 44, 160),
        *hole(ex, in_t - 26, 130),
        *cars,
        *boom(-ex, out_t),
        *boom(ex, in_t),
        *[s for x, h in zip(HITS, (T0 + 30, T0 + 38, T0 + 46)) for s in slam(x, h, "#e0a8ff", "#ff7ad8", "puff_soul", INK, 0, 1.0)],
        node(
            "Shade",
            life=150,
            delay=T0 + 10,
            pos=(0, 0.04, 0),
            rot=(90, 0, 0),
            grow3=((14, 2, 1), (26, 4.5, 1), "outc"),
            tex="glow",
            blend="blend",
            fade=(20, 50),
            sprite="flat",
            color="#0a0610c0",
            prio=0,
        ),
        motes((0, 0.5, 0), 90, (12, 6, 3), ("#ffd0ff", "#a050ff"), (60, 110), over=70, delay=T0 + 40),
        frames=340
    )


def paper_train():
    T0 = 104
    x0 = -13.5
    sp = 0.03
    acc = 0.0072
    t1 = 78
    hit = [T0 + when(x, x0, sp, acc, 5.2) for x in HITS]
    end = T0 + t1
    G = "#ffd860"
    nx = x0 + sp * t1 + 0.5 * acc * t1 * t1
    fold = lambda k, i: [
        node(
            "Fold",
            life=(24, 34),
            count=34,
            every=0.8,
            delay=(0),
            gen=("sphere", (4, 6)),
            vel=(0, 0, 0),
            rot=((0, 360),) * 3,
            spin=((-9, 9),) * 3,
            grow3=((0.5, 1, 1), (0.35, 0.7, 1), "linear"),
            tex="ticket",
            blend="blend",
            sprite="flat",
            force=(pull(0.05, 0.8),),
            fade=(4, 3),
            prio=14,
        )
    ]
    tick = lambda k: (
        [node("TicketSides", life=INF, die_with_parent=True, model=(k + "_tickets", 0), tex="ticket", blend="blend", zwrite=True, prio=3)]
        if k != "engine"
        else []
    )
    shed = lambda L: node(
        "Shed",
        life=(40, 80),
        count=INF,
        every=2.2,
        bind=STAY,
        pos=((-L, L), (1, 4), (-1.5, 1.5)),
        vel=((-0.03, 0.06), (0.0, 0.05), (-0.04, 0.04)),
        rot=((0, 360),) * 3,
        spin=((-8, 8),) * 3,
        grow3=((0.3, 0.6, 1), (0.3, 0.6, 1), "linear"),
        tex="ticket",
        blend="blend",
        fade=(3, 20),
        sprite="flat",
        force=(turbulence(1.5, 3),),
        prio=13,
    )
    cars = []
    for i, (k, off) in enumerate(CARS[:3]):
        c = car(
            k,
            "paper",
            straight(off, x0, sp, 0, t1, acc),
            None,
            t1,
            T0,
            blend="solid",
            steam=("puff_gold", "#7a2a14"),
            extra=(*tick(k), shed(4 if k != "coach" else 5)),
            lamp=1.4,
            steam_every=1.2,
        )
        cars.append(c)
    swirl = node(
        "Swirl",
        node(
            "SwirlTicket",
            life=(60, 84),
            count=90,
            every=0.8,
            gen=("circle", (3, 6.5), 0, 64),
            bind=("always", "always", "always"),
            vel=(0, (0.01, 0.05), 0),
            rot=((0, 360),) * 3,
            spin=((-7, 7),) * 3,
            grow3=((0.1, 0.2, 1), ((0.32, 0.5), (0.64, 1.0), 1), "outq"),
            tex="ticket",
            blend="blend",
            fade=(6, 10),
            sprite="flat",
            force=(pull(0.0035, 0.3),),
            prio=13,
        ),
        life=120,
        delay=18,
        pos=(x0 + 2, 0.6, 0),
        spin=(0, 6.5, 0),
    )
    form = [
        node(
            "Form",
            life=(22, 30),
            count=70,
            every=0.45,
            delay=T0 - 30,
            pos=((x0 - 22, x0 + 5), (0.5, 4.5), (-5, 5)),
            vel=(0, 0, 0),
            rot=((0, 360),) * 3,
            spin=((-9, 9),) * 3,
            grow3=((0.7, 1.4, 1), (0.3, 0.6, 1), "inq"),
            tex="ticket",
            blend="blend",
            fade=(4, 3),
            sprite="flat",
            prio=14,
        ),
        flash((x0, 2.4, 0), 18, "#ffe08ad0", 14, 1.5, T0 - 3),
        ring((x0, 0.2, 0), 9, G, 26, 0.2, T0 - 2),
    ]
    burst = [
        n
        for i, (k, off) in enumerate(CARS[:3])
        for n in (
            flash((nx + off, 2.4, 0), 14, "#ffe08a", 14, 1.4, end - 2 + i * 2),
            node(
                "Scatter",
                life=(80, 150),
                count=70 if i else 110,
                every=0.03,
                delay=end - 2,
                pos=((nx + off - 5, nx + off + 5), (0.5, 4.4), (-1.5, 1.5)),
                vel=((0.05, 0.34), (0.02, 0.2), (-0.12, 0.12)),
                acc=(0, -0.0016, 0),
                rot=((0, 360),) * 3,
                spin=((-8, 8),) * 3,
                grow3=(((0.3, 0.5), (0.6, 1.0), 1), ((0.3, 0.5), (0.6, 1.0), 1), "linear"),
                tex="ticket",
                blend="blend",
                fade=(0, 30),
                sprite="flat",
                force=(drag(0.045), turbulence(1.6, 4)),
                prio=14,
            ),
        )
    ]
    stamp = [
        n
        for x, h in zip(HITS, hit)
        for n in (
            decal((x, 0, 0), 2.4, "wheel_mark", "#d83a1cff", 130, h, "blend", fade=(2, 40), start=2.2, y=0.06, ease="outquart", glow=1.2),
            *slam(x, h, "#ffd870", "#ff7a40", "puff_gold", "#7a2a14"),
            snow_tickets((x, 2.2, 0), 14, (0.5, 0.8, 0.5), h, 2, ((-0.12, 0.2), (0.05, 0.24), (-0.14, 0.14)), (60, 120)),
        )
    ]
    save(
        "ticket_paper_train",
        *face_tickets(0, 44, (x0 + 2, 3.5, 0)),
        swirl,
        *form,
        *rails(70, 120, "#ffb838", glow=1.2),
        *cars,
        *stamp,
        *burst,
        motes((0, 0.4, 0), 80, (12, 4, 3), GOLD_, (60, 110), over=60, delay=T0 + 40),
        frames=340
    )


GOLD_ = ("#fff6c8", "#ffc850")
ALL = [express, from_below, paper_train]
