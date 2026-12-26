"""Black fog that chases the train. The front edge is at x = 0 and it moves toward +X. It loops until stopped."""

from parts import *

W = 14


def bank(size=(3.2, 5.2), h=1.6, tex="puff_fog", rate=1.1, back=True):
    line = lambda x0, x1, y0, y1: dict(pos=((x0, x1), (y0, y1), (-W, W)))
    out = [
        node(
            "Front",
            life=(90, 130),
            count=INF,
            every=rate,
            **line(-3.2, -1.2, -0.2, 0.5),
            vel=((-0.012, 0.012), (0.006, 0.02 * h), (-0.004, 0.004)),
            acc=((-0.0004, -0.0001), 0, 0),
            rot=(0, 0, (-35, 35)),
            spin=(0, 0, (-0.12, 0.3)),
            grow=((0.4, 0.9), size, "outq"),
            tex=tex,
            uv=S4,
            blend="solid",
            cut=0.26,
            edge=(0.05, "#0a0710"),
            fade=(0, 55),
            sprite="face",
            zsort=0,
            prio=2
        )
    ]
    if back:
        out += [
            node(
                "Back",
                life=(150, 210),
                count=INF,
                every=1.7,
                **line(-19, -3.4, 0.2, h * 1.1),
                vel=((-0.004, 0.008), (0.002, 0.008), 0),
                rot=(0, 0, (-35, 35)),
                spin=(0, 0, (-0.25, 0.25)),
                grow=((3, 4), (6, 8.5), "outq"),
                tex="puff_ink",
                uv=S4,
                blend="solid",
                cut=0.26,
                edge=(0.05, "#0a0710"),
                fade=(0, 80),
                sprite="face",
                prio=1
            ),
            node(
                "Dark",
                life=INF,
                pos=(-15.5, 0.6, 0),
                grow3=((25, 1, W * 2.6), (25, 1, W * 2.6), "linear"),
                model=("sheet_wavy", 2),
                blend="blend",
                color="#0b0712f4",
                prio=0,
            ),
        ]
    return out


def rim(size, rate=1.5, color="#dcb6d8"):
    "Bigger violet shapes behind the dark ones, so only the outer edge of the fog lights up."
    return node(
        "Rim",
        life=(80, 110),
        count=INF,
        every=rate,
        pos=((-2.6, -0.9), (-0.2, 0.4), (-W, W)),
        vel=((-0.01, 0.01), (0.006, 0.03), 0),
        rot=(0, 0, (-35, 35)),
        spin=(0, 0, (-0.12, 0.3)),
        grow=((0.5, 1), size, "outq"),
        tex=("puff_soul"),
        uv=S4,
        blend="solid",
        cut=0.3,
        fade=(0, 55),
        sprite="face",
        color=color,
        prio=0,
    )


def floor_ink(y=0.05, color="#ffffff", x=0.0, speed=-0.0035, cut=0.42, sx=11, prio=0, edge="#6d44a8"):
    return node(
        "Creep",
        life=INF,
        pos=(x, y, 0),
        grow3=((sx, 1, W * 2.3), (sx, 1, W * 2.3), "linear"),
        model=("sheet_wavy", 2),
        tex="ink_sheet",
        uv=("scroll", (0, 0), (1.0, 2.4), (speed, 0.0008)),
        warp=("noise_warp", 0.05, ("scroll", (0, 0), (1, 2), (-0.0015, 0.002))),
        blend="solid",
        cut=cut,
        edge=(0.05, edge, 1.0),
        color=color,
        prio=prio,
    )


def bolts_inside(every=34):
    return node(
        "GlowInside",
        life=(10, 22),
        count=INF,
        every=(every * 0.5, every * 1.5),
        pos=((-9, -2.5), (1, 2.2), (-W, W)),
        grow=((3, 5), (4, 7), "outq"),
        tex="glow",
        blend="add",
        glow=1.2,
        fade=(3, 12),
        sprite="face",
        color=("#7a3df0a0", "#c04cff90"),
        prio=4,
    )


def flecks(tex="dot"):
    return node(
        "Flecks",
        life=(35, 70),
        count=INF,
        every=1.6,
        pos=((-2, 0.6), (0, 1.8), (-W, W)),
        vel=((0.02, 0.07), (0.0, 0.03), (-0.01, 0.01)),
        size=(0.05, 0.16),
        tex=tex,
        blend="blend",
        fade=(5, 25),
        sprite="face",
        color=("#120b1c", "#6b43a6"),
        force=(turbulence(1.2, 3),),
        prio=6,
    )


def rolling_bank():
    save(
        "fog_rolling_bank",
        floor_ink(),
        rim((3.4, 5.4)),
        *bank(),
        bolts_inside(),
        node(
            "Curl",
            life=(45, 70),
            count=INF,
            every=5,
            pos=((-1, 0.2), (0.1, 1.6), (-W, W)),
            vel=((0.025, 0.055), (0.004, 0.02), (-0.006, 0.006)),
            acc=(-0.0006, 0, 0),
            rot=(0, 0, (-35, 35)),
            spin=(0, 0, (1, 2.4)),
            grow=((0.5, 0.8), (1.2, 2.1), "outq"),
            tex="puff_fog",
            uv=S4,
            blend="solid",
            cut=0.28,
            edge=(0.09, "#8d5fd0"),
            fade=(0, 40),
            sprite="face",
            prio=5,
        ),
        flecks(),
        frames=360,
        loop=True
    )


def reaching_hands():
    hand = lambda every, size, prio, tint: node(
        "Hand",
        life=(72, 104),
        count=INF,
        every=every,
        pos=((-2.6, -1.4), (0.3, 1.6), (-W + 1, W - 1)),
        vel=((0.004, 0.016), 0, 0),
        rot=(0, 0, (-116, -58)),
        spin=(0, 0, (-0.16, 0.16)),
        grow3=(((1.6, 2.2), 0.3, 1), (size, size, 1), "outc", ((3, 4.2), (size[0] * 0.8, size[1] * 0.8), 1)),
        tex="claw",
        blend="solid",
        cut=(0.02, 0.75, "inquart"),
        edge=(0.16, "#a873f0", 1.1),
        fade=(0, 0),
        sprite=("face", -0.5, 0, 0.5, 1),
        warp=("noise_warp", 0.025, ("scroll", (0, 0), (0.6, 0.6), (0.004, 0.009))),
        color=tint,
        prio=prio,
    )
    eyes = node(
        "Eyes",
        life=(46, 90),
        count=INF,
        every=(14, 30),
        pos=((-6, -2.2), (1.4, 3), (-W + 2, W - 2)),
        vel=((0.004, 0.012), 0, 0),
        grow3=((1.8, 0.05, 1), ((1.5, 2.4), 0.05, 1), "ioq", ((1.5, 2.4), (1.4, 2.3), 1)),
        tex="eyes",
        blend="add",
        glow=1.6,
        fade=(4, 10),
        sprite="face",
        prio=9,
        offset=1.5,
    )
    # tentacles: a hidden head swims forward and drags a thick dark ribbon behind it
    tent = node(
        "Tentacle",
        node(
            "Tail",
            life=34,
            count=INF,
            every=1,
            bind=("create", "none", "none"),
            track=(0.62, 0.42, 0.02, 2, "#2a1a40"),
            color="#0c0812",
            blend="blend",
            prio=5,
        ),
        node(
            "TailLight",
            life=34,
            count=INF,
            every=1,
            bind=("create", "none", "none"),
            pos=(0, 0.1, 0),
            track=(0.05, 0.1, 0.0, 2),
            color="#a873f0",
            blend="blend",
            prio=6,
        ),
        life=(80, 110),
        count=INF,
        every=(18, 30),
        pos=((-3, -2), (0.2, 0.8), (-W, W)),
        vel=((0.07, 0.1), (0.02, 0.04), (-0.02, 0.02)),
        acc=((-0.0014, -0.001), (-0.0006, -0.0003), 0),
        force=(turbulence(5, 5),),
    )
    save(
        "fog_reaching_hands",
        floor_ink(),
        rim((2.6, 4.4)),
        *bank((2.6, 4.4), 1.1),
        hand(9, (4.6, 6.6), 1, "#ffffff"),
        hand(17, (3.6, 4.8), 1, "#e8dcff"),
        eyes,
        tent,
        flecks(),
        frames=360,
        loop=True
    )


def ink_tide():
    foam = lambda y, x, sx, sp, c, w: node(
        "Foam",
        life=INF,
        pos=(x, y, 0),
        grow3=((sx, 1.6, W * 2.3), (sx, 1.6, W * 2.3), "linear"),
        model=("sheet_wavy", 2),
        tex="wisps",
        uv=("scroll", (0, 0), (0.9, 2.6), (sp, 0.0006)),
        warp=("noise_warp", 0.07, ("scroll", (0, 0), (1, 2), (-0.002, 0.003))),
        blend="blend",
        cut=w,
        color=c,
        prio=3,
    )
    drip = node(
        "RisingInk",
        life=(50, 90),
        count=INF,
        every=1.5,
        pos=((-12, 0.6), 0, (-W, W)),
        vel=(0, (0.02, 0.07), 0),
        acc=(0, 0.0004, 0),
        grow3=(((0.08, 0.2), 0.1, 1), ((0.04, 0.1), (0.8, 2.4), 1), "outq"),
        tex="core",
        blend="blend",
        fade=(4, 26),
        sprite=("yfix", -0.5, 0, 0.5, 1),
        color=("#07050b", "#3b2658"),
        prio=5,
    )
    spike = node(
        "Wave",
        life=(60, 84),
        count=INF,
        every=4.5,
        pos=((-3.4, 0.4), -0.5, (-W, W)),
        vel=((0.018, 0.034), (0.012, 0.03), 0),
        acc=(0, (-0.0008, -0.0005), 0),
        rot=(0, 0, (-35, 35)),
        spin=(0, 0, (-2, -0.8)),
        grow=((0.8, 1.4), (1.8, 3.2), "outq"),
        tex="puff_ink",
        uv=S4,
        blend="solid",
        cut=0.3,
        edge=(0.09, "#7a4fc0"),
        fade=(0, 36),
        sprite="face",
        prio=4,
    )
    bub = node(
        "Bubble",
        life=(26, 44),
        count=INF,
        every=4,
        pos=((-9, 0.8), 0.12, (-W, W)),
        vel=((0.004, 0.02), 0, 0),
        blend="blend",
        fade=(3, 9),
        rot=(90, 0, 0),
        ring=dict(outer=((0.05, 0), (0.7, 0)), inner=((0.0, 0), (0.58, 0)), colors=("#a873f000", "#c9a6ffff", "#a873f000"), verts=20),
        prio=6,
    )
    glow = node(
        "DeepGlow",
        life=(60, 100),
        count=INF,
        every=13,
        pos=((-11, -1.5), 0.3, (-W, W)),
        vel=((0.01, 0.03), 0, 0),
        rot=(90, 0, 0),
        grow=((2, 3), (4, 6), "outq"),
        tex="glow",
        blend="add",
        glow=1.0,
        fade=(25, 45),
        sprite="flat",
        color=("#5a20c0a0", "#a030d090"),
        prio=2,
    )
    die = node(
        "DyingEmber",
        life=(24, 50),
        count=INF,
        every=3,
        pos=((0.2, 3), (0.1, 0.5), (-W, W)),
        vel=((-0.05, -0.02), (0.004, 0.03), 0),
        size=(0.05, 0.12),
        tex="dot",
        blend="add",
        glow=2,
        fade=(3, 16),
        sprite="face",
        color=[(0, "#ffb050ff"), (22, "#ff5a28ff"), (46, "#5a1f8000")],
        prio=7,
    )
    save(
        "fog_ink_tide",
        floor_ink(0.04, x=-6, sx=22, cut=0.12, prio=0, edge="#7a4fc0"),
        floor_ink(0.35, x=-8, sx=19, speed=-0.006, cut=0.30, prio=1, edge="#8d5fd0"),
        floor_ink(0.75, x=-10, sx=17, speed=-0.0085, cut=0.40, prio=2, edge="#a873f0"),
        foam(0.42, -3.6, 13, -0.006, "#7f58c0", 0.84),
        foam(0.86, -7, 14, -0.0085, "#b58af0", 0.93),
        glow,
        drip,
        spike,
        bub,
        die,
        frames=360,
        loop=True,
    )


ALL = [rolling_bank, reaching_hands, ink_tide]
