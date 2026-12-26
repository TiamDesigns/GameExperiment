"""Sample spells, not tied to a class. The target stands at the origin and the caster at x = -9."""

from parts import *

CAST = (-9, 1.2, 0)
FIRE = ("#fff0a0", "#ff7a20")


def fire_burst(r, d, smoke=True):
    return [
        flash((0, 1, 0), r * 3.2, "#ffd080", 10, 1.6, d),
        star((0, 1.2, 0), r * 2.6, "#fff0c0", 12, d),
        puffs(
            (0, 0.9, 0),
            int(9 * r),
            "puff_fire",
            (r * 0.7, r * 1.35),
            0.055 * r,
            (24, 44),
            (0.0, 0.06),
            3,
            d,
            edge=(0.07, "#5a1230"),
            prio=7,
            fade=18,
        ),
        (
            puffs((0, 1, 0), int(7 * r), "puff_smoke", (r * 0.8, r * 1.5), 0.045 * r, (45, 80), (0.015, 0.05), 6, d + 7, prio=5, fade=50)
            if smoke
            else None
        ),
    ]


def cinder_1():
    ball = node(
        "Ball",
        node(
            "Fire",
            life=INF,
            die_with_parent=True,
            rot=(0, 0, (-35, 35)),
            spin=(0, 0, 14),
            size=(0.9, 0.9),
            tex="puff_fire",
            uv=S4,
            blend="solid",
            cut=0.25,
            edge=(0.07, "#5a1230"),
            sprite="face",
            prio=6,
        ),
        node("Glow", life=INF, die_with_parent=True, size=(2.6, 2.6), tex="glow", blend="add", sprite="face", color="#ff8a30b0", prio=5),
        node(
            "Trail",
            life=(12, 20),
            count=INF,
            every=1,
            bind=STAY,
            die_with_parent=True,
            rot=(0, 0, (-35, 35)),
            grow=((0.5, 0.8), (0.1, 0.2), "linear"),
            tex="puff_fire",
            uv=S4,
            blend="solid",
            cut=0.25,
            edge=(0.07, "#5a1230"),
            sprite="face",
            fade=(0, 8),
            prio=4,
        ),
        life=26,
        move=(CAST, (0, 1.2, 0), "inq"),
    )
    save(
        "cinder_1_quick",
        ball,
        *fire_burst(1.6, 26),
        ring((0, 0.15, 0), 4, "#ffb050", 18, 0.3, 26),
        sparks((0, 1, 0), 26, 0.13, FIRE, up=(0.03, 0.2), delay=26),
        decal((0, 0, 0), 2, "scorch", "#1a1220c0", 90, 27, "blend"),
        frames=120
    )


def meteor(frm, to, life, delay, size, trail_n=1.0):
    return node(
        "Meteor",
        node(
            "Rock",
            node("RockLine", life=INF, die_with_parent=True, model=("meteor_line", 0), blend="solid", zwrite=True, prio=6),
            life=INF,
            die_with_parent=True,
            spin=(5, 7, 3),
            size=(size, size),
            model="meteor",
            blend="solid",
            zwrite=True,
            prio=5,
        ),
        node("Halo", life=INF, die_with_parent=True, size=(size * 5, size * 5), tex="glow", blend="add", sprite="face", color="#ff8a30a0", prio=4),
        node(
            "Flame",
            life=(16, 30),
            count=INF,
            every=0.5 / trail_n,
            bind=STAY,
            die_with_parent=True,
            pos=((-0.25 * size, 0.25 * size),) * 3,
            rot=(0, 0, (-35, 35)),
            spin=(0, 0, (-5, 5)),
            grow=((size * 1.2, size * 1.9), (0.1, 0.3), "linear"),
            tex="puff_fire",
            uv=S4,
            blend="solid",
            cut=0.25,
            edge=(0.07, "#5a1230"),
            fade=(0, 10),
            sprite="face",
            prio=3,
        ),
        node(
            "Soot",
            life=(40, 70),
            count=INF,
            every=1.4 / trail_n,
            bind=STAY,
            die_with_parent=True,
            delay=5,
            rot=(0, 0, (-35, 35)),
            vel=(0, (0.004, 0.02), 0),
            grow=((size * 0.7, size), (size * 1.2, size * 1.8), "outq"),
            tex="puff_smoke",
            uv=S4,
            blend="solid",
            cut=0.3,
            edge=(0.07, INK),
            fade=(0, 45),
            sprite="face",
            prio=1,
        ),
        life=life,
        delay=delay,
        move=(frm, to, "inq"),
    )


def gather(at, color, n=40, r=2.4, life=(16, 26), over=34, delay=0, tex="dot"):
    return node(
        "Gather",
        *[node("Mote", life=life, count=n, every=over / n, rot=((0, 360),) * 3, bind=("always",) * 3) for _ in ()],
        (
            node(
                "Speck",
                life=life,
                count=n,
                every=over / n,
                gen=("sphere", (r * 0.7, r)),
                vel=(0, 0, 0),
                size=(0.08, 0.2),
                tex=tex,
                blend="add",
                glow=2,
                fade=(6, 4),
                sprite="face",
                color=color,
                force=(pull(0.02, 0.6),),
                prio=8,
            )
        ),
        life=over + 30,
        delay=delay,
        pos=at
    )


def cinder_2():
    I = 70
    save(
        "cinder_2_rich",
        decal((CAST[0], 0, 0), 1.6, "wheel_mark", "#ffae40", 62, 0, spin=2.5, fade=(8, 20)),
        gather(CAST, FIRE),
        node("Core", life=40, pos=CAST, grow=(0.2, 2.2, "inq"), tex="glow", blend="add", glow=1.6, sprite="face", color="#ffa040", fade=(4, 0)),
        meteor(CAST, (0, 0.8, 0), 30, 40, 0.75),
        *fire_burst(2.4, I),
        ring((0, 0.15, 0), 7, "#ffb050", 26, 0.25, I),
        dome((0, 0, 0), 4.4, "#ff9a40", 18, I),
        flames((0, 0, 0), 16, (1.6, 3.2), life=(36, 62), spread=0, gen=("circle", (1.6, 3), 0, 32), delay=I + 3, over=8),
        chunks((0, 0.4, 0), 14, "rock", (0.14, 0.34), 0.11, (0.12, 0.26), delay=I),
        sparks((0, 1, 0), 60, 0.19, FIRE, (24, 56), up=(0.03, 0.3), delay=I),
        decal((0, 0, 0), 3.2, "scorch", "#1a1220d0", 150, I, "blend", fade=(2, 60)),
        decal((0, 0, 0), 3.6, "crack", "#ff8a30", 110, I, fade=(1, 80), glow=1.8, y=0.05),
        motes((0, 0.3, 0), 30, (3, 1.5, 3), FIRE, over=30, delay=I + 10),
        frames=230
    )


def cinder_3():
    I = 112
    save(
        "cinder_3_showpiece",
        decal((CAST[0], 0, 0), 1.8, "wheel_mark", "#ffae40", 100, 0, spin=2.5, fade=(8, 20)),
        gather((CAST[0], 2.4, 0), FIRE, 60, 3, over=60),
        decal((0, 0, 0), 5, "wheel_mark", "#ff5a30b0", I, 14, spin=-1.1, fade=(20, 6), start=0.7, glow=1.4),
        decal((0, 0, 0), 4.4, "scorch", "#ff401850", I - 10, 20, fade=(60, 6), start=0.9),
        node(
            "SkyWheel",
            node(
                "SkyWheelIn",
                life=INF,
                die_with_parent=True,
                spin=(0, 0, -5),
                bind=("always", "always", "always"),
                size=(0.62, 0.62),
                tex="wheel_mark",
                blend="add",
                glow=1.6,
                sprite="flat",
                color="#fff0b0",
                prio=14,
            ),
            node(
                "SkyGlow",
                life=INF,
                die_with_parent=True,
                size=(1.5, 1.5),
                tex="glow",
                blend="add",
                glow=1.2,
                sprite="flat",
                color="#ff6a2090",
                prio=12,
            ),
            life=96,
            delay=20,
            pos=(-7, 9.5, -3.5),
            rot=(52, 0, 24),
            spin=(0, 0, 2.2),
            grow=(0.5, 7.5, "outback"),
            tex="wheel_mark",
            blend="add",
            glow=1.6,
            fade=(10, 26),
            sprite="flat",
            color="#ffb048",
            prio=13,
        ),
        meteor((-7, 9.5, -3.5), (0, 0.3, 0), 34, I - 34, 1.7, 1.6),
        *fire_burst(3.6, I),
        flash((0, 2, 0), 26, "#ffb060a0", 12, 1.2, I),
        ring((0, 0.2, 0), 12, "#ffc070", 34, 0.18, I),
        ring((0, 0.3, 0), 8, "#fff0c0", 22, 0.2, I + 5),
        dome((0, 0, 0), 7, "#ff9040", 24, I, glow=1.5),
        column((0, 0, 0), 1.6, 9, "rush", "#ffb040d0", 46, I + 1, (0.01, 0.06), 1.7, (2, 26), "cone_up", (2, 1)),
        column((0, 0, 0), 2.6, 7, "rush", "#ff5a20a0", 54, I + 2, (-0.008, 0.05), 1.4, (2, 30), "cone_up", (2, 1)),
        flames((0, 0, 0), 20, (2.4, 4.8), life=(44, 76), spread=0, gen=("circle", (2.4, 3.2), 1, 22), delay=I + 2, over=9),
        flames((0, 0, 0), 26, (1.6, 3.2), life=(40, 72), spread=0, gen=("circle", (4.6, 5.8), 1, 34), delay=I + 9, over=9),
        chunks((0, 0.6, 0), 24, "rock", (0.2, 0.55), 0.17, (0.16, 0.36), (50, 80), I, trail="puff_fire"),
        sparks((0, 1, 0), 130, 0.27, FIRE, (30, 80), up=(0.05, 0.45), delay=I, over=3),
        puffs((0, 0.4, 0), 26, "puff_smoke", (1.8, 3.2), 0.13, (60, 110), (0.01, 0.05), 6, I + 10, prio=2, fade=70),
        decal((0, 0, 0), 5, "scorch", "#1a1220ff", 190, I, "blend", fade=(2, 70)),
        decal((0, 0, 0), 6.2, "crack", "#ff8a30", 120, I, fade=(1, 90), glow=2.2, y=0.05),
        motes((0, 0.4, 0), 110, (6, 5, 6), FIRE, (70, 140), over=70, delay=I + 14, turb=1.2),
        frames=330
    )


SK = ("#ffffff", "#9fd0ff")


def bolt(at, h, delay, w=2.2, color="#cfe6ff", life=10, tilt=(-7, 7), glow=1.7):
    return [
        node(
            "Bolt",
            life=life,
            count=2,
            every=5,
            delay=delay,
            pos=at,
            rot=(0, 0, tilt),
            size=None,
            grow3=((w, h, 1), (w * 0.7, h, 1), "linear"),
            tex="bolt",
            uv=("sheet", 4, 1, 3, 1, (0, 3)),
            blend="add",
            glow=glow,
            fade=(0, 5),
            sprite=UP,
            color=color,
            prio=22,
        ),
        node(
            "BoltGlow",
            life=life + 3,
            delay=delay,
            pos=at,
            grow3=((w * 1.5, h, 1), (w * 0.8, h, 1), "linear"),
            tex="beam",
            blend="add",
            glow=1,
            fade=(0, 9),
            sprite=UP,
            color="#5a8cff90",
            prio=21,
        ),
    ]


def strike(at, d, r=1.0, crack=True):
    x, y, z = at
    return [
        *bolt(at, 13, d, 2.4 * r),
        flash((x, 0.8, z), 5 * r, "#a8d0ff", 9, 1.6, d),
        star((x, 0.8, z), 3.4 * r, "#ffffff", 10, d),
        ring((x, 0.12, z), 3 * r, "#9fd0ff", 16, 0.3, d),
        sparks((x, 0.5, z), int(22 * r), 0.13 * r, SK, (12, 30), up=(0.03, 0.18), delay=d),
        decal(at, 1.5 * r, "scorch", "#1a1220c0", 90, d, "blend", fade=(1, 40)),
        decal(at, 1.7 * r, "crack", "#7ab8ff", 60, d, fade=(1, 44), glow=1.9, y=0.05) if crack else None,
    ]


def arcs(at, r, n, d, life=80):
    return node(
        "Arcs",
        life=(4, 8),
        count=n,
        every=life / n,
        delay=d,
        pos=((at[0] - r, at[0] + r), (0.05, 0.3), (at[2] - r, at[2] + r)),
        rot=((60, 120), 0, (0, 360)),
        grow3=(((0.3, 0.5), (1.2, 2.4), 1), ((0.2, 0.4), (1.2, 2.4), 1), "linear"),
        tex="bolt",
        uv=("sheet", 4, 1, INF, 1, (0, 3)),
        blend="add",
        glow=1.8,
        sprite=("flat", -0.5, 0, 0.5, 1),
        color="#a8d4ff",
        prio=9,
    )


def cloud(at, r, n, d, life, spin=0.5, size=(2, 3.4), y=0):
    return node(
        "CloudTurn",
        node(
            "Cloud",
            life=(life - 20, life),
            count=n,
            every=26 / n,
            gen=("circle", (r * 0.3, r), 0, 64),
            bind=("always", "none", "none"),
            rot=(0, 0, (-35, 35)),
            spin=(0, 0, (-0.6, 0.6)),
            grow=((0.3, 0.5), size, "outq"),
            tex="puff_fog",
            uv=S4,
            blend="solid",
            cut=0.27,
            edge=(0.07, "#6f8fe0"),
            fade=(0, 40),
            sprite="face",
            prio=14,
        ),
        life=life + 30,
        delay=d,
        pos=at,
        spin=(0, spin, 0),
    )


def storm_1():
    save(
        "storm_1_quick",
        node("Tell", life=14, pos=(0, 0.1, 0), rot=(90, 0, 0), grow=(3, 0.4, "inq"), tex="glow", blend="add", sprite="flat", color="#6aa8ff"),
        *strike((0, 0, 0), 14, 1.2),
        arcs((0, 0, 0), 1, 10, 18, 30),
        frames=110
    )


def storm_2():
    hits = [((-3.4, 0, 0.8), 62), ((0, 0, -0.8), 72), ((3.4, 0, 0.8), 82)]
    save(
        "storm_2_rich",
        cloud((0, 7, -1.5), 5, 26, 0, 120),
        gather(CAST, SK, 40, 2.2),
        decal((CAST[0], 0, 0), 1.6, "wheel_mark", "#7ab8ff", 70, 0, spin=3, fade=(8, 20)),
        node(
            "CloudFlash",
            life=(6, 10),
            count=9,
            every=8,
            delay=26,
            pos=((-4, 4), (6.4, 7.4), (-3, 1)),
            size=(3, 6),
            tex="glow",
            blend="add",
            glow=1.3,
            fade=(1, 6),
            sprite="face",
            color="#7a9cff90",
            prio=16,
        ),
        *[s for at, d in hits for s in strike(at, d, 1.35)],
        arcs((0, 0.1, 0), 4.4, 46, 66, 70),
        motes((0, 0.2, 0), 34, (4.5, 1.5, 2), SK, over=30, delay=70),
        frames=200
    )


def storm_3():
    F = 128
    small = [((-4.6, 0, 2), 58), ((3.8, 0, -2.4), 66), ((-1.6, 0, -3), 73), ((4.8, 0, 1.8), 79), ((-3.2, 0, -0.4), 85), ((1.8, 0, 2.8), 90)]
    save(
        "storm_3_showpiece",
        cloud((0, 8, -2), 8, 60, 0, 190, 0.9, (2.4, 4.4)),
        cloud((0, 7.4, -2), 4, 18, 8, 176, 2, (1.4, 2.4)),
        gather((CAST[0], 1.8, 0), SK, 70, 3, over=70),
        decal((CAST[0], 0, 0), 1.8, "wheel_mark", "#7ab8ff", 120, 0, spin=3, fade=(8, 20)),
        node(
            "CloudFlash",
            life=(5, 10),
            count=26,
            every=4.6,
            delay=26,
            pos=((-7, 7), (7, 8.4), (-6, 2)),
            size=(4, 8),
            tex="glow",
            blend="add",
            glow=1.4,
            fade=(1, 6),
            sprite="face",
            color="#7a9cff90",
            prio=16,
        ),
        decal((0, 0, 0), 6, "wheel_mark", "#5a96ff", F + 40, 34, spin=1.4, fade=(24, 34), start=0.4, glow=1.5),
        *[s for at, d in small for s in strike(at, d, 1.0)],
        chunks((0, 0.1, 0), 22, "rock", (0.14, 0.42), 0.02, (0.012, 0.04), (60, 80), F - 62, 0, over=40),
        column((0, 0, 0), 0.5, 15, "rush", "#8ab8ffc0", 26, F - 24, (0.01, 0.05), 1.4, (18, 4)),
        column((0, 0, 0), 1.9, 16, "rush", "#d8ecffff", 30, F, (0.02, 0.11), 2.2, (1, 18)),
        column((0, 0, 0), 3.0, 16, "rush", "#4a84ffc0", 38, F, (-0.02, 0.08), 1.6, (1, 26)),
        node(
            "Core",
            life=26,
            delay=F,
            pos=(0, 0, 0),
            grow3=((3.4, 16, 1), (0.4, 16, 1), "inq"),
            tex="beam",
            blend="add",
            glow=2,
            sprite=UP,
            color="#ffffff",
            prio=24,
        ),
        *bolt((0, 0, 0), 15, F, 5, life=16, glow=2),
        *bolt((-0.6, 0, 0.3), 15, F + 8, 4.4, life=14),
        *bolt((0.6, 0, -0.2), 15, F + 16, 4, life=12),
        flash((0, 1.5, 0), 26, "#a8ccffb0", 14, 1.4, F),
        star((0, 1.4, 0), 12, "#ffffff", 18, F),
        ring((0, 0.2, 0), 13, "#9fd0ff", 34, 0.16, F),
        ring((0, 0.3, 0), 8, "#ffffff", 22, 0.2, F + 5),
        dome((0, 0, 0), 6.5, "#8ab8ff", 24, F, "dome", "wisps", 1.6),
        sparks((0, 0.8, 0), 130, 0.27, SK, (20, 56), up=(0.03, 0.35), delay=F, over=3),
        puffs((0, 0.2, 0), 24, "puff_steam", (1.4, 2.6), 0.15, (40, 76), (0, 0.03), 4, F + 3, prio=4, fade=46),
        decal((0, 0, 0), 4.6, "scorch", "#1a1220e0", 170, F, "blend", fade=(1, 70)),
        decal((0, 0, 0), 6.4, "crack", "#7ab8ff", 140, F, fade=(1, 100), glow=2.4, y=0.05),
        arcs((0, 0, 0), 5.5, 90, F, 90),
        motes((0, 0.3, 0), 70, (6, 4, 5), SK, over=50, delay=F + 10),
        frames=330
    )


ICE = ("#ffffff", "#8fd4ff")


def crystals(at, n, r, size, d, life, order=0, over=8, prio=5):
    k = lambda i: node(
        "Crystal",
        node("CrystalLine", life=INF, die_with_parent=True, model=("crystal%d_line" % i, 0), blend="solid", zwrite=True, prio=prio + 1),
        life=(life - 14, life),
        count=n // 2,
        every=over / max(n / 2, 1),
        delay=d + (i - 1) * 0.5,
        pos=at,
        gen=("circle", r, order, max(n // 2, 3), 1, (i * 23), i * 23 + 360) if r else None,
        rot=(0, (0, 360), 0),
        sizepath=None,
        grow=((0.05, 0.1), size, "outback"),
        model="crystal%d" % i,
        blend="solid",
        zwrite=True,
        rim=None,
        prio=prio,
    )
    return [k(1), k(2)]


def shatter(at, d, n, r):
    return [
        chunks(at, n, "crystal1", (0.12, 0.3), 0.1 * r, (0.06, 0.2), (26, 46), d),
        puffs(at, int(6 * r), "puff_frost", (0.8 * r, 1.4 * r), 0.06 * r, (22, 44), (0, 0.04), 2, d, edge=(0.06, "#2f4f9a"), prio=6, fade=26),
        flash(at, 5 * r, "#a8e4ff", 9, 1.3, d),
        sparks(at, int(24 * r), 0.12 * r, ICE, (18, 44), delay=d),
    ]


def flakes(at, n, area, d, over=50):
    return node(
        "Flakes",
        life=(60, 110),
        count=n,
        every=over / n,
        delay=d,
        pos=((at[0] - area[0], at[0] + area[0]), (at[1], at[1] + area[1]), (at[2] - area[2], at[2] + area[2])),
        vel=((-0.01, 0.01), (-0.02, -0.006), (-0.01, 0.01)),
        rot=(0, 0, (-35, 35)),
        spin=(0, 0, (-2, 2)),
        size=(0.12, 0.3),
        tex="flake",
        blend="add",
        glow=1.6,
        fade=(12, 25),
        sprite="face",
        color="#d8f4ff",
        prio=18,
        force=(turbulence(0.8, 3),),
    )


def frost_1():
    save(
        "frost_1_quick",
        decal((0, 0, 0), 2, "flake", "#9fe0ff", 80, 0, fade=(8, 24), glow=1.6),
        *crystals((0, 0, 0), 6, (0.7, 1.1), (0.8, 1.2), 12, 54, over=4),
        puffs((0, 0.2, 0), 8, "puff_frost", (0.9, 1.5), 0.05, (24, 44), (0, 0.03), 2, 12, edge=(0.06, "#2f4f9a"), fade=24),
        ring((0, 0.1, 0), 3.4, "#a8e4ff", 20, 0.3, 12),
        *shatter((0, 0.8, 0), 62, 10, 0.8),
        frames=120
    )


def lance(frm, to, life, d):
    return node(
        "Lance",
        node("LanceLine", life=INF, die_with_parent=True, model=("crystal1_line", 0), blend="solid", zwrite=True, prio=7),
        node(
            "LanceGlow",
            life=INF,
            die_with_parent=True,
            bind=("always", "none", "none"),
            size=(2, 2),
            tex="glow",
            blend="add",
            sprite="face",
            color="#8fd4ff90",
            prio=5,
        ),
        node(
            "Mist",
            life=(18, 34),
            count=INF,
            every=1,
            bind=STAY,
            die_with_parent=True,
            rot=(0, 0, (-35, 35)),
            grow=((0.3, 0.5), (0.5, 1), "outq"),
            tex="puff_frost",
            uv=S4,
            blend="solid",
            cut=0.3,
            edge=(0.06, "#2f4f9a"),
            fade=(0, 20),
            sprite="face",
            prio=4,
        ),
        life=life,
        delay=d,
        move=(frm, to, "inq"),
        rot=(0, 0, -96),
        size=(0.9, 2.1, 0.9),
        model="crystal1",
        blend="solid",
        zwrite=True,
        prio=6,
    )


def frost_2():
    save(
        "frost_2_rich",
        decal((CAST[0], 0, 0), 1.6, "wheel_mark", "#8fd4ff", 70, 0, spin=2.5, fade=(8, 20)),
        gather(CAST, ICE),
        *[lance((CAST[0] + 1, 1.2 + (i == 1) * 1.0, (i - 1) * 1.7), ((i - 1) * 3, 0.9, (i % 2) * -1.2), 20, 38 + i * 6) for i in range(3)],
        *[
            s
            for i in range(3)
            for s in (
                *crystals(((i - 1) * 3.2, 0, (i % 2) * -1.2 + 0.4), 8, (0.6, 1.3), (0.9, 1.6), 58 + i * 6, 74, over=5),
                ring(((i - 1) * 3.2, 0.1, 0), 3.6, "#a8e4ff", 20, 0.3, 58 + i * 6),
            )
        ],
        decal((0, 0, 0), 5, "flake", "#9fe0ff", 100, 60, fade=(8, 30), glow=1.5),
        puffs((0, 0.2, 0), 20, "puff_frost", (1.2, 2.2), 0.11, (30, 60), (0, 0.03), 14, 58, edge=(0.06, "#2f4f9a"), fade=34),
        *[s for i in range(3) for s in shatter(((i - 1) * 3.2, 0.9, 0), 138 + i * 4, 12, 1.1)],
        flakes((0, 1, 0), 40, (5, 3, 3), 60, 60),
        frames=230
    )


def frost_3():
    F = 150
    save(
        "frost_3_showpiece",
        decal((CAST[0], 0, 0), 1.8, "wheel_mark", "#8fd4ff", 110, 0, spin=2.5, fade=(8, 20)),
        gather((CAST[0], 2, 0), ICE, 70, 3, over=64),
        decal((0, 0, 0), 6.5, "flake", "#9fe0ff", F + 20, 20, fade=(30, 30), glow=1.6, spin=0.35, start=0.15),
        decal((0, 0, 0), 7, "wheel_mark", "#6ab8ffb0", F, 34, fade=(20, 20), spin=-0.8, start=0.6),
        decal((0, 0, 0), 7, "scorch", "#c8ecff70", F + 30, 34, "blend", fade=(40, 60), start=0.2, ease="ioq"),
        *[
            s
            for k in range(5)
            for s in crystals(
                (0, 0, 0), 8 + k * 5, (1.0 + k * 1.15, 1.3 + k * 1.15), (0.7 + 0.12 * k, 1.1 + 0.22 * k), 54 + k * 7, F - 54 - k * 5, 1, 5
            )
        ],
        *[s for k in range(5) for s in (ring((0, 0.1, 0), 2.2 + k * 1.3, "#d8f4ff", 18, 0.3, 54 + k * 7),)],
        node(
            "Tower",
            node("TowerLine", life=INF, die_with_parent=True, model=("crystal2_line", 0), blend="solid", zwrite=True, prio=6),
            life=F - 92,
            delay=92,
            pos=(0, -0.3, 0),
            rot=(0, 20, 0),
            grow3=((0.8, 0.1, 0.8), (3.0, 4.8, 3.0), "outback"),
            model="crystal2",
            blend="solid",
            zwrite=True,
            rim=None,
            prio=5,
        ),
        flash((0, 2, 0), 14, "#a8e4ff90", 12, 1.2, 92),
        column((0, 0, 0), 6.2, 3.6, "rush", "#b8e8ff90", F - 60, 58, (0.014, 0.004), 1.0, (20, 26), reps=(3, 0.6)),
        puffs((0, 0.2, 0), 34, "puff_frost", (1.6, 3), 0.14, (44, 80), (0, 0.02), 34, 54, edge=(0.06, "#2f4f9a"), fade=44, prio=3),
        flakes((0, 2, 0), 130, (7, 5, 5), 40, 110),
        *shatter((0, 2, 0), F, 40, 3.0),
        *[s for t in ((-4, -1), (4, -1), (-2.6, 2.6), (2.6, 2.6), (0, -3.4)) for s in shatter((t[0], 0.8, t[1]), F + 3, 9, 1.2)],
        flash((0, 2, 0), 26, "#c8f0ffb0", 14, 1.3, F),
        star((0, 2.4, 0), 12, "#ffffff", 18, F),
        ring((0, 0.2, 0), 13, "#d8f4ff", 32, 0.16, F),
        dome((0, 0, 0), 7, "#a8e4ff", 22, F, glow=1.4),
        motes((0, 0.4, 0), 90, (7, 5, 5), ICE, (60, 120), over=40, delay=F + 6, tex="star", size=(0.15, 0.4)),
        frames=330
    )


GOLD = ("#fff6c8", "#ffc850")


def ribbons(at, n, r, h, d, life=70, spin=6, color="#ffe9a0ff", w=0.14, every=8):
    return node(
        "RibbonTurn",
        node(
            "RibbonHead",
            node(
                "RibbonTrail",
                life=22,
                count=INF,
                every=1,
                bind=("create", "none", "none"),
                die_with_parent=False,
                track=(w, w * 0.7, 0, 2, "#ffb03000"),
                color=color,
                blend="add",
                glow=1.6,
                prio=12,
            ),
            life=life,
            move=((r, 0, 0), (r * 0.35, h, 0), "outq"),
        ),
        life=life,
        count=n,
        every=every,
        delay=d,
        pos=at,
        rot=(0, (0, 360), 0),
        spin=(0, spin, 0),
    )


def feathers(at, n, area, d, over=40):
    return node(
        "Feather",
        life=(80, 130),
        count=n,
        every=over / n,
        delay=d,
        pos=((at[0] - area[0], at[0] + area[0]), (at[1], at[1] + area[1]), (at[2] - area[2], at[2] + area[2])),
        vel=((-0.012, 0.012), (-0.03, -0.014), (-0.012, 0.012)),
        rot=(0, 0, (-70, 70)),
        spin=(0, 0, (-1.4, 1.4)),
        grow3=((0.05, 0.1, 1), ((0.4, 0.6), (0.7, 1.0), 1), "outq"),
        tex="feather",
        blend="blend",
        glow=1.25,
        fade=(8, 30),
        sprite="face",
        force=(turbulence(1.0, 3),),
        prio=17,
    )


def bless_1():
    save(
        "blessing_1_quick",
        decal((0, 0, 0), 1.6, "wheel_mark", "#ffd060", 74, 0, spin=1.5, fade=(8, 26)),
        column((0, 0, 0), 1.1, 4.4, "rush", "#ffe08ab0", 54, 8, (0.004, 0.02), 1.2, (10, 26)),
        motes((0, 0.1, 0), 26, (1, 1.2, 1), GOLD, (40, 70), rise=(0.02, 0.05), delay=8, over=26, tex="star", size=(0.2, 0.45)),
        ring((0, 0.1, 0), 2.6, "#ffe08a", 24, 0.3, 8),
        frames=110,
    )


def bless_2():
    T = [(-3, 0.8), (0, -0.8), (3, 0.8)]
    save(
        "blessing_2_rich",
        decal((0, 0, 0), 4.6, "wheel_mark", "#ffd060", 150, 0, spin=1.0, fade=(14, 40), glow=1.4),
        decal((0, 0, 0), 5, "glow", "#ffb84090", 150, 0, fade=(20, 50)),
        *[
            s
            for i, (x, z) in enumerate(T)
            for s in (
                column((x, 0, z), 1.0, 7, "rush", "#ffe08ab0", 92, 34 + i * 7, (0.004, 0.018), 1.3, (12, 40)),
                node(
                    "Shaft",
                    life=90,
                    delay=34 + i * 7,
                    pos=(x, 0, z),
                    grow3=((0.4, 8, 1), (2.6, 8, 1), "outc"),
                    tex="beam",
                    blend="add",
                    glow=1,
                    fade=(8, 46),
                    sprite=UP,
                    color="#ffd87080",
                    prio=7,
                ),
                ribbons((x, 0.1, z), 3, 1.1, 3.4, 40 + i * 7),
                ring((x, 0.1, z), 2.4, "#fff0b0", 24, 0.3, 34 + i * 7),
                star((x, 1.4, z), 2.4, "#fff6d0", 20, 42 + i * 7),
                motes((x, 0.1, z), 22, (0.9, 1.2, 0.9), GOLD, (40, 80), rise=(0.02, 0.05), delay=36 + i * 7, over=40, tex="star", size=(0.2, 0.45)),
            )
        ],
        feathers((0, 5, 0), 22, (4.5, 2, 2), 44, 50),
        frames=220
    )


def bless_3():
    F = 84
    T = [(-3.6, 1), (0, -1.2), (3.6, 1), (0, 2.8)]
    wing = lambda s: node(
        "Wing",
        *[
            node(
                "Quill",
                life=INF,
                die_with_parent=True,
                rot=(0, 0, s * (22 + i * 13)),
                grow3=((0.05, 0.1, 1), (1.9 - i * 0.08, 6.4 - i * 0.5, 1), "outback"),
                tex="feather",
                blend="blend",
                glow=1.15,
                sprite=("flat", -0.5, 0, 0.5, 1),
                color="#fff0c8%02x" % (235 - i * 8),
                prio=11,
            )
            for i in range(8)
        ],
        life=128,
        delay=F,
        pos=(s * 0.5, 5.0, -2.2),
        rot=(-26, 0, 0),
        turn=((-26, s * -34, 0), (-26, s * 6, 0), "outback"),
        fade=(0, 30)
    )
    save(
        "blessing_3_showpiece",
        decal((0, 0, 0), 7.5, "wheel_mark", "#ffd060", 230, 0, spin=0.7, fade=(20, 50), glow=1.5, start=0.2),
        decal((0, 0, 0), 4, "wheel_mark", "#fff0b0", 210, 16, spin=-1.6, fade=(20, 50), glow=1.5, start=0.2, y=0.06),
        decal((0, 0, 0), 9, "glow", "#ffb840a0", 230, 0, fade=(30, 60)),
        node(
            "Lantern",
            node(
                "LanternStar",
                life=INF,
                die_with_parent=True,
                size=(3.6, 3.6),
                rot=(0, 0, 45),
                tex="star",
                blend="add",
                glow=1.6,
                sprite="face",
                color="#fff6d0",
                prio=15,
            ),
            node(
                "LanternHalo",
                life=INF,
                die_with_parent=True,
                spin=(0, 0, 1.2),
                size=(3.4, 3.4),
                tex="wheel_mark",
                blend="add",
                glow=1.1,
                sprite="face",
                color="#ffe08a",
                prio=14,
            ),
            node(
                "LanternSpill",
                life=(40, 70),
                count=INF,
                every=1.4,
                bind=STAY,
                vel=((-0.02, 0.02), (-0.04, -0.01), (-0.02, 0.02)),
                size=(0.1, 0.24),
                tex="star",
                blend="add",
                glow=2,
                fade=(4, 26),
                sprite="face",
                color=GOLD,
                prio=13,
            ),
            life=170,
            delay=24,
            move=((0, 0.8, -1.5), (0, 5.4, -2.2), "ioc"),
            size=(1, 1),
            tex="glow",
            blend="add",
            glow=1.5,
            fade=(10, 30),
            sprite="face",
            color="#ffffff",
        ),
        wing(1),
        wing(-1),
        flash((0, 5, -2), 24, "#ffe0a0b0", 16, 1.3, F),
        node(
            "GodRays",
            life=140,
            count=9,
            every=3,
            delay=F,
            pos=((-5, 5), 0, (-3, 2.6)),
            rot=(0, 0, (-14, 14)),
            grow3=((0.3, 11, 1), ((1.2, 2.6), 11, 1), "outc"),
            tex="shaft",
            blend="add",
            glow=0.9,
            fade=(20, 60),
            sprite=UP,
            color=("#ffd87050", "#fff0c070"),
            prio=6,
        ),
        *[
            s
            for i, (x, z) in enumerate(T)
            for s in (
                column((x, 0, z), 1.0, 7, "rush", "#ffe49ac0", 110, F + 8 + i * 5, (0.004, 0.02), 1.4, (12, 50)),
                ribbons((x, 0.1, z), 5, 1.2, 4, F + 10 + i * 5, 80, 7, every=9),
                ring((x, 0.1, z), 2.8, "#fff0b0", 26, 0.3, F + 8 + i * 5),
                star((x, 1.4, z), 3, "#fff6d0", 24, F + 14 + i * 5),
                motes((x, 0.1, z), 30, (0.9, 1.2, 0.9), GOLD, (50, 90), rise=(0.02, 0.06), delay=F + 10, over=60, tex="star", size=(0.2, 0.5)),
            )
        ],
        ribbons((0, 0.1, 0), 10, 6.5, 5.5, 20, 90, 3.4, "#fff0b0ff", 0.2, 9),
        ring((0, 0.2, 0), 13, "#fff0b0", 44, 0.14, F),
        dome((0, 0, 0), 7.5, "#ffdc80", 40, F, glow=1.0),
        feathers((0, 5.5, -1), 70, (7, 3, 4), F + 6, 90),
        motes((0, 0.1, 0), 120, (7.5, 5, 5), GOLD, (70, 140), over=150, delay=20),
        frames=330
    )


ALL = [cinder_1, cinder_2, cinder_3, storm_1, storm_2, storm_3, frost_1, frost_2, frost_3, bless_1, bless_2, bless_3]
