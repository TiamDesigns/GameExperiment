"""Building blocks that several effects share."""

from eff import *

INK = "#1a1220"
S4 = ("sheet", 2, 2, INF, 1, (0, 3))  # one of the four painted puffs, picked at random
STAY = ("create", "none", "none")  # born at the parent, then left behind in the world
UP = ("yfix", -0.5, 0, 0.5, 1)  # stands on its bottom edge


def flash(at, r, color="#ffffff", life=9, glow=1.6, delay=0):
    return node(
        "Flash",
        life=life,
        delay=delay,
        pos=at,
        grow=(r * 0.5, r),
        tex="glow",
        blend="add",
        glow=glow,
        fade=(0, life - 2),
        ztest=False,
        sprite="face",
        color=color,
        prio=30,
    )


def star(at, r, color, life=12, delay=0):
    return node(
        "Star",
        life=life,
        delay=delay,
        pos=at,
        rot=(0, 0, (0, 90)),
        grow=(r, r * 0.2, "inq"),
        tex="star",
        blend="add",
        glow=1.8,
        sprite="face",
        color=color,
        prio=31,
    )


def ring(at, r, color, life=22, width=0.35, delay=0, tilt=(0, 0, 0), h=0.0, start=0.1):
    c0 = color + "00"
    c1 = color + "ff"
    return node(
        "Ring",
        life=life,
        delay=delay,
        pos=at,
        rot=(90 + tilt[0], tilt[1], tilt[2]),
        blend="add",
        glow=1.4,
        fade=(0, life - 4),
        ring=dict(outer=((r * start, 0), (r, h)), inner=((0, 0), (r * (1 - width), 0)), colors=(c0, c1, c0), center=0.75, verts=64),
        prio=12,
    )


def sparks(at, n, speed, color, life=(18, 40), size=(0.05, 0.13), up=(0.02, 0.2), g=-0.006, delay=0, over=1, long=5, tex="spark", spread=None):
    s = speed
    return node(
        "Sparks",
        life=life,
        count=n,
        every=max(over / n, 0.01),
        delay=delay,
        pos=at,
        vel=((-s, s), up, (-s, s)) if not spread else spread,
        acc=(0, g, 0),
        size=size,
        tex="dot",
        blend="add",
        glow=2.0,
        fade=(0, 10),
        sprite="face",
        color=color,
        prio=20,
    )


def puffs(
    at,
    n,
    tex,
    size,
    speed,
    life=(30, 55),
    up=(0.01, 0.06),
    over=2,
    delay=0,
    cut=0.3,
    edge=(0.1, INK),
    blend="solid",
    gen=None,
    prio=5,
    fade=30,
    grow="outq",
    **kw
):
    s = speed
    return node(
        "Puffs",
        life=life,
        count=n,
        every=max(over / n, 0.01) if n != INF else over,
        delay=delay,
        pos=at,
        vel=((-s, s), up, (-s, s)),
        acc=(0, 0, 0),
        rot=(0, 0, (-35, 35)),
        spin=(0, 0, (-1.4, 1.4)),
        grow=((size[0] * 0.25, size[1] * 0.25), size, grow),
        tex=tex,
        uv=S4,
        blend=blend,
        fade=(0, fade),
        cut=cut,
        edge=edge,
        sprite="face",
        gen=gen,
        prio=prio,
        force=(drag(0.06),),
        **kw
    )


def chunks(at, n, model, size, speed, up, life=(35, 60), delay=0, g=-0.012, trail=None, over=2):
    s = speed
    b = ("always", "always", "always")
    kids = [node("ChunkLine", life=INF, die_with_parent=True, model=(model + "_line", 0), blend="solid", zwrite=True, prio=3)]
    if trail:
        kids.append(
            node(
                "ChunkTrail",
                life=(14, 26),
                count=INF,
                every=2,
                bind=STAY,
                die_with_parent=False,
                rot=(0, 0, (-35, 35)),
                grow=((0.5, 0.9), (0.1, 0.3), "linear"),
                tex=trail,
                uv=S4,
                blend="solid",
                cut=0.3,
                edge=(0.08, INK),
                fade=(0, 14),
                sprite="face",
                prio=4,
            )
        )
    return node(
        "Chunks",
        *kids,
        life=life,
        count=n,
        every=max(over / n, 0.01),
        delay=delay,
        pos=at,
        vel=((-s, s), up, (-s, s)),
        acc=(0, g, 0),
        rot=((0, 360),) * 3,
        spin=((-9, 9),) * 3,
        size=size,
        model=model,
        blend="solid",
        zwrite=True,
        prio=3
    )


def decal(at, r, tex, color, life, delay=0, blend="add", glow=1.2, fade=(6, 40), spin=0, start=0.3, y=0.03, ease="outc", rot=0, prio=1, kids=()):
    return node(
        "Decal",
        *kids,
        life=life,
        delay=delay,
        pos=(at[0], at[1] + y, at[2]),
        rot=(90, 0, rot),
        spin=(0, 0, spin) if spin else None,
        grow=(r * 2 * start, r * 2, ease),
        tex=tex,
        blend=blend,
        glow=glow,
        fade=fade,
        sprite="flat",
        color=color,
        prio=prio
    )


def column(
    at,
    r,
    h,
    tex,
    color,
    life,
    delay=0,
    speed=(0.004, -0.03),
    glow=1.5,
    fade=(4, 20),
    model="pillar",
    reps=(2, 1),
    blend="add",
    grow=None,
    warp=0.06,
    prio=8,
):
    return node(
        "Column",
        life=life,
        delay=delay,
        pos=at,
        grow3=grow or ((r * 0.2, h * 0.5, r * 0.2), (r, h, r), "outc"),
        model=(model, 2),
        tex=tex,
        uv=("scroll", (0, 0), reps, speed),
        warp=("noise_warp", warp, ("scroll", (0, 0), (1, 1), (0.003, -0.008))),
        blend=blend,
        glow=glow,
        fade=fade,
        color=color,
        prio=prio,
    )


def dome(at, r, color, life=20, delay=0, model="dome", tex="wisps", glow=1.3):
    return node(
        "Dome",
        life=life,
        delay=delay,
        pos=at,
        grow=(r * 0.15, r, "outc"),
        model=(model, 2),
        tex=tex,
        uv=("scroll", (0, 0), (3, 1), (0.004, -0.012)),
        blend="add",
        glow=glow,
        fade=(0, life - 5),
        color=color,
        prio=11,
    )


def motes(
    at, n, area, color, life=(50, 110), size=(0.05, 0.14), rise=(0.008, 0.03), over=60, delay=0, tex="glow", gen=None, turb=0.6, blend="add", glow=2.0
):
    ax, ay, az = area
    return node(
        "Motes",
        life=life,
        count=n,
        every=over / n if n != INF else over,
        delay=delay,
        pos=((at[0] - ax, at[0] + ax), (at[1], at[1] + ay), (at[2] - az, at[2] + az)),
        vel=((-0.008, 0.008), rise, (-0.008, 0.008)),
        size=size,
        tex=tex,
        blend=blend,
        glow=glow,
        fade=(10, 25),
        sprite="face",
        color=color,
        gen=gen,
        force=(turbulence(turb, 3),),
        prio=21,
    )


def flames(
    at,
    n,
    size,
    tex="flame",
    life=(22, 36),
    every=None,
    spread=1.0,
    rise=(0.0, 0.02),
    delay=0,
    gen=None,
    wide=0.8,
    fade=12,
    prio=6,
    edge=(0.06, "#5a1230"),
    over=None,
    blend="solid",
):
    a, b = size
    return node(
        "Flames",
        life=life,
        count=n,
        every=every if every is not None else max((over or 2) / n, 0.01),
        delay=delay,
        pos=((at[0] - spread, at[0] + spread), at[1], (at[2] - spread, at[2] + spread)) if spread else at,
        vel=(0, rise, 0),
        grow3=(
            ((a * wide * 0.5, b * wide * 0.5), (a * 0.3, b * 0.3), 1),
            ((a * wide * 0.7, b * wide), (a, b), 1),
            "outc",
            ((a * wide, b * wide), (a * 0.9, b * 0.9), 1),
        ),
        tex=tex,
        uv=("sheet", 4, 4, 2, 1, (0, 15)),
        blend=blend,
        cut=0.12,
        edge=edge,
        fade=(3, fade),
        sprite=UP,
        gen=gen,
        prio=prio,
    )
