"""Coal fire for the fuel hatch, about 2 meters wide. It loops until stopped."""

from parts import *


def coal_bed(n=26, r=0.95):
    return [
        node(
            "Coal",
            node("CoalLine", life=INF, die_with_parent=True, model=("coal_line", 0), blend="solid", zwrite=True, prio=1),
            life=INF,
            count=n,
            every=0.01,
            pos=((-r, r), (-0.12, 0.1), (-r, r)),
            rot=((0, 360),) * 3,
            size=(0.17, 0.3),
            model="coal",
            blend="solid",
            zwrite=True,
            prio=0,
        ),
        node(
            "Embers",
            life=(40, 90),
            count=INF,
            every=1.3,
            pos=((-r, r), (0.05, 0.2), (-r, r)),
            rot=(90, 0, (0, 360)),
            size=(0.3, 0.7),
            tex="glow",
            blend="add",
            glow=1.6,
            fade=(15, 30),
            sprite="flat",
            color=("#ff5a10d0", "#ffb030e0"),
            prio=2,
        ),
    ]


def light(r=5.5, a="#ff8a2a70", b="#ffa84090", y=0.06):
    return node(
        "FloorGlow",
        life=(14, 26),
        count=INF,
        every=8,
        pos=(0, y, 0),
        rot=(90, 0, 0),
        size=(r * 0.9, r * 1.12),
        tex="glow",
        blend="add",
        glow=1.0,
        fade=(7, 7),
        sprite="flat",
        color=(a, b),
        prio=1,
    )


def smoke(every=9, size=(0.8, 1.7), tex="puff_smoke", y=2.0, up=(0.03, 0.05)):
    return node(
        "Smoke",
        life=(70, 110),
        count=INF,
        every=every,
        pos=((-0.4, 0.4), y, (-0.4, 0.4)),
        vel=((-0.018, -0.004), up, (-0.006, 0.006)),
        rot=(0, 0, (-35, 35)),
        spin=(0, 0, (-0.8, 0.8)),
        grow=((0.3, 0.5), size, "outq"),
        tex=tex,
        uv=S4,
        blend="solid",
        cut=0.3,
        edge=(0.07, INK),
        fade=(0, 60),
        sprite="face",
        prio=3,
    )


def painted():
    save(
        "fire_painted",
        *coal_bed(),
        light(),
        flames((0, 0.05, -0.4), INF, (1.7, 3.4), every=5, spread=0.55, life=(26, 40), prio=4),
        flames((0, 0.05, 0.1), INF, (1.2, 2.3), every=4, spread=0.8, life=(20, 34), prio=5),
        flames((0, 0.05, 0.7), INF, (0.7, 1.3), every=4, spread=0.7, life=(16, 28), prio=6),
        node(
            "Licks",
            life=(16, 28),
            count=INF,
            every=6,
            pos=((-0.7, 0.7), (1.7, 2.5), (-0.4, 0.4)),
            vel=((-0.01, 0.01), (0.04, 0.07), 0),
            grow3=(((0.35, 0.6), (0.5, 0.9), 1), ((0.1, 0.2), (0.3, 0.6), 1), "linear"),
            tex="flame",
            uv=("sheet", 4, 4, 2, 1, (0, 15)),
            blend="solid",
            cut=0.12,
            edge=(0.06, "#5a1230"),
            fade=(0, 10),
            sprite=UP,
            prio=5,
        ),
        node(
            "Sparks",
            life=(30, 60),
            count=INF,
            every=4,
            pos=((-0.8, 0.8), (0.6, 1.4), (-0.8, 0.8)),
            vel=((-0.012, 0.012), (0.04, 0.09), (-0.012, 0.012)),
            size=(0.05, 0.11),
            tex="dot",
            blend="add",
            glow=2,
            fade=(0, 18),
            sprite="face",
            color=("#ffd060", "#ff7a20"),
            force=(turbulence(2, 2),),
            prio=8,
        ),
        smoke(10),
        frames=240,
        loop=True
    )


def furnace():
    body = lambda every, size, c, life, up, glow, r=0.75, y=0.1, prio=5: node(
        "Heat",
        life=life,
        count=INF,
        every=every,
        pos=((-r, r), (y, y + 0.2), (-r, r)),
        vel=((-0.004, 0.004), up, (-0.004, 0.004)),
        rot=(0, 0, (-35, 35)),
        spin=(0, 0, (-3, 3)),
        grow=(size, (0.12, 0.3), "inq"),
        tex="scorch",
        blend="add",
        glow=glow,
        fade=(5, 14),
        sprite="face",
        color=c,
        force=(turbulence(1.8, 1.6), pull(0.0004)),
        warp=("noise_warp", 0.12, ("scroll", (0, 0), (0.5, 0.5), (0.006, 0.012))),
        prio=prio,
    )
    trail = node(
        "FireThread",
        node(
            "Thread",
            life=16,
            count=INF,
            every=1,
            bind=("create", "none", "none"),
            track=(0.07, 0.04, 0, 2, "#ff5a1000"),
            color="#ffc860ff",
            blend="add",
            glow=2,
            prio=8,
        ),
        life=(40, 70),
        count=INF,
        every=7,
        pos=((-0.7, 0.7), 0.5, (-0.7, 0.7)),
        vel=((-0.02, 0.02), (0.05, 0.1), (-0.02, 0.02)),
        force=(turbulence(3, 1.6),),
    )
    save(
        "fire_furnace",
        *coal_bed(34),
        light(7.5, "#ff6a1480", "#ffa030a0"),
        body(0.8, (1.0, 1.7), [(0, "#ffd070a0"), (12, "#ff8a2090"), (34, "#d0301060"), (46, "#50081800")], (30, 48), (0.05, 0.085), 0.8),
        body(1.0, (0.6, 1.1), [(0, "#ffffe0c0"), (14, "#ffc040a0"), (30, "#ff501000")], (18, 30), (0.045, 0.08), 1.2, 0.5, 0.1, 6),
        node(
            "Sparks",
            life=(40, 90),
            count=INF,
            every=1.1,
            pos=((-0.8, 0.8), (0.3, 1), (-0.8, 0.8)),
            vel=((-0.02, 0.02), (0.05, 0.12), (-0.02, 0.02)),
            size=(0.03, 0.09),
            tex="dot",
            blend="add",
            glow=2.4,
            fade=(0, 25),
            sprite="face",
            color=("#ffe08a", "#ff6a18"),
            force=(turbulence(4, 1.8),),
            prio=9,
        ),
        trail,
        node(
            "DarkSmoke",
            life=(90, 140),
            count=INF,
            every=5,
            pos=((-0.5, 0.5), (2.4, 3), (-0.5, 0.5)),
            vel=((-0.02, -0.006), (0.03, 0.055), (-0.008, 0.008)),
            rot=(0, 0, (-35, 35)),
            spin=(0, 0, (-0.7, 0.7)),
            grow=((0.6, 0.9), (2, 3.4), "outq"),
            tex="scorch",
            blend="blend",
            fade=(20, 80),
            sprite="face",
            color=("#2a1c2690", "#4a344070"),
            prio=3,
        ),
        frames=240,
        loop=True
    )


def sacred():
    helix = lambda k: (
        node(
            "Helix",
            node(
                "Arm",
                node(
                    "Trail",
                    life=24,
                    count=INF,
                    every=1,
                    bind=("create", "none", "none"),
                    track=(0.2, 0.12, 0, 2, "#ff9a2000"),
                    color="#fff2c0ff",
                    blend="add",
                    glow=1.6,
                    prio=9,
                ),
                life=64,
                move=((1.0, 0, 0), (0.12, 3.6, 0), "linear"),
            ),
            life=64,
            count=INF,
            every=22,
            rot=(0, (0, 360), 0),
            spin=(0, 7, 0),
            pos=(0, 0.1, 0),
        )
    )
    save(
        "fire_sacred",
        *coal_bed(22),
        light(6.5, "#ffb04060", "#ffd07080"),
        column(
            (0, 0, 0),
            1.0,
            3.3,
            "rush",
            "#ff741880",
            INF,
            speed=(0.012, 0.022),
            model="twister",
            reps=(1.4, 0.8),
            grow=((1.0, 3.3, 1.0), (1.0, 3.3, 1.0), "linear"),
            warp=0.12,
            glow=1.2,
            fade=(0, 0),
        ),
        column(
            (0, 0, 0),
            0.62,
            2.7,
            "rush",
            "#ffc05088",
            INF,
            speed=(-0.018, 0.03),
            model="twister",
            reps=(1, 0.7),
            grow=((0.62, 2.7, 0.62), (0.62, 2.7, 0.62), "linear"),
            warp=0.1,
            glow=1.5,
            fade=(0, 0),
        ),
        flames((0, 0.05, 0), INF, (1.2, 2.5), every=6, spread=0.3, life=(22, 34), prio=5),
        *[
            flames((1.0 * x, 0.05, 1.0 * z), INF, (0.5, 0.95), every=9, spread=0.1, life=(20, 30), prio=6)
            for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1), (0.7, 0.7), (-0.7, 0.7), (0.7, -0.7), (-0.7, -0.7))
        ],
        helix(0),
        (
            node(
                "WheelHalo",
                life=INF,
                pos=(0, 3.3, 0),
                rot=(90, 0, 0),
                spin=(0, 0, 0.8),
                size=(2.5, 2.5),
                tex="wheel_mark",
                blend="add",
                glow=1.1,
                sprite="flat",
                color="#ffa03cd0",
                prio=10,
            )
        ),
        node(
            "Sparks",
            life=(50, 90),
            count=INF,
            every=3,
            gen=("circle", (0.6, 1.1), 0, 32),
            vel=(0, (0.03, 0.06), 0),
            size=(0.05, 0.1),
            tex="star",
            blend="add",
            glow=2.4,
            fade=(5, 25),
            sprite="face",
            color=("#fff0b0", "#ffb040"),
            force=(vortex(2.2), turbulence(1, 2)),
            prio=9,
        ),
        frames=240,
        loop=True
    )


ALL = [painted, furnace, sacred]
