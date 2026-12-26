"""Small text language for writing Effekseer effects.

Each effect is a tree of node() calls. save() writes the .efkproj text file, then the
free Effekseer editor (command line) turns it into the .efkefc file that Godot plays.
Every .efkefc can also be opened and changed by hand in the Effekseer editor.
Times are in frames at 60 a second. Distances are meters. +Y is up.
"""

import os, signal, struct, subprocess, xml.sax.saxutils as su

TOOL = os.environ.get("EFFEKSEER", "Effekseer")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "fx")
INF = "inf"


def xml(name, v):
    if v is None:
        return ""
    if isinstance(v, dict):
        return "<%s>%s</%s>" % (name, "".join(xml(k, x) for k, x in v.items()), name)
    if isinstance(v, bool):
        v = "True" if v else "False"
    return "<%s>%s</%s>" % (name, su.escape(str(v)), name)


def num(v):
    "A number, or (low, high) for a random value."
    lo, hi = v if isinstance(v, tuple) else (v, v)
    return {"Center": (lo + hi) / 2 if not (isinstance(lo, int) and isinstance(hi, int)) else (lo + hi) // 2, "Max": hi, "Min": lo}


def vec(v):
    return dict(zip("XYZ", (num(a) for a in v)))


def fixed(v):
    return dict(zip("XYZ", v))


def vec2(v):
    return dict(zip("XY", (num(a) for a in v)))


def rgba(c):
    "'#rrggbb', '#rrggbbaa' or (r, g, b, a)."
    if isinstance(c, str):
        h = c.lstrip("#")
        c = tuple(int(h[i : i + 2], 16) for i in range(0, len(h), 2))
    c = tuple(c) + (255,) * (4 - len(c))
    return dict(zip("RGBA", c))


def rand_rgba(a, b=None):
    a = rgba(a)
    b = rgba(b) if b else a
    return {k: num((min(a[k], b[k]), max(a[k], b[k]))) for k in "RGBA"}


def curve(keys):
    d = {}
    for i, (f, v) in enumerate(keys):
        d["Key%d" % i] = {"Frame": int(f), "Value": v, "LeftX": f, "LeftY": v, "RightX": f, "RightY": v, "InterpolationType": 1}
    d["Sampling"] = 2
    return d


def color_param(prefix, c):
    """Fixed '#hex', random ('#a','#b'), fade {'from':, 'to':}, or keys [(frame,'#hex'), ...]."""
    if isinstance(c, list):
        ks = [(f, rgba(x)) for f, x in c]
        return {prefix: 3, prefix + "_FCurve": {"FCurve": {"Keys": {ch: curve([(f, k[ch]) for f, k in ks]) for ch in "RGBA"}}}}
    if isinstance(c, dict):
        t = lambda x: rand_rgba(*x) if isinstance(x, tuple) else rand_rgba(x)
        return {prefix: 2, prefix + "_Easing": {"Start": t(c["from"]), "End": t(c["to"]), "StartSpeed": c.get("s", 0), "EndSpeed": c.get("e", 0)}}
    if isinstance(c, tuple) and isinstance(c[0], str):
        return {prefix: 1, prefix + "_Random": rand_rgba(*c)}
    return {prefix: 0, prefix + "_Fixed": rgba(c)}


def standard_color(c):
    "The same colors for sprites, models and trails, which Effekseer 1.80 stores in their own block."
    p = color_param("C", c)
    names = {"C": "Type", "C_Fixed": "Fixed", "C_Random": "Random", "C_Easing": "Easing", "C_FCurve": "FCurve"}
    return {names[k]: v for k, v in p.items()}


EASE = dict(linear=1, inq=10, outq=11, ioq=12, inc=20, outc=21, ioc=22, inquart=30, outquart=31, outquint=41, inback=50, outback=51, outbounce=61)


def ease3(a, b, t="outc", mid=None):
    d = {"Type": EASE[t], "Start": vec(a), "End": vec(b)}
    if mid:
        d.update(IsMiddleEnabled=True, Middle=vec(mid))
    return d


def ease1(a, b, t="outc", mid=None):
    d = {"Type": EASE[t], "Start": num(a), "End": num(b)}
    if mid is not None:
        d.update(IsMiddleEnabled=True, Middle=num(mid))
    return d


def pixels(tex):
    "Effekseer measures texture coordinates in pixels, so every uv spec is multiplied by the picture size."
    if not tex:
        return 128, 128
    with open(os.path.join(os.path.dirname(HERE), "textures", tex + ".png"), "rb") as f:
        return struct.unpack(">II", f.read(24)[16:])


def uvset(u, tex):
    """uv spec -> elements. ('fixed',x,y,w,h) ('scroll',(x,y),(w,h),(sx,sy)) ('sheet',cols,rows,frames_each,loop,start)"""
    if not u:
        return {}
    k = u[0]
    w, h = pixels(tex)
    px = lambda v: tuple(tuple(n * s for n in a) if isinstance(a, tuple) else a * s for a, s in zip(v, (w, h)))
    if k == "fixed":
        return {"UV": 1, "UVFixed": {"Start": {"X": u[1] * w, "Y": u[2] * h}, "Size": {"X": u[3] * w, "Y": u[4] * h}}}
    if k == "scroll":
        return {"UV": 3, "UVScroll": {"Start": vec2(px(u[1])), "Size": vec2(px(u[2])), "Speed": vec2(px(u[3]))}}
    if k == "sheet":
        cols, rows, each, loop, start = u[1:6]
        size = u[6] if len(u) > 6 else 1.0
        p = {
            "Size": {"X": size * w / cols, "Y": size * h / rows},
            "FrameLength": {"Infinite": True} if each == INF else {"Value": each},
            "FrameCountX": cols,
            "FrameCountY": rows,
            "LoopType": loop,
            "StartSheet": num(start),
        }
        return {"UV": 2, "UVAnimation": {"AnimationParams": p, "FlipbookInterpolationType": 0, **p}}
    raise ValueError(k)


BLEND = dict(solid=0, blend=1, add=2, sub=3, mul=4)
BIND = dict(none=0, create=1, always=2, root=3)
BB = dict(face=3, plainface=0, dir=4, yfix=1, flat=2)


def node(
    name,
    *children,
    life=100,
    count=1,
    every=1,
    delay=0,
    bind=("always", "always", "always"),
    die_with_parent=False,
    pos=None,
    vel=None,
    acc=None,
    move=None,
    path=None,
    rot=None,
    spin=None,
    turn=None,
    turnpath=None,
    face_vel=False,
    size=None,
    grow=None,
    sizepath=None,
    grow3=None,
    gen=None,
    gen_rot=False,
    force=(),
    target=None,
    tex=None,
    blend="blend",
    glow=1.0,
    fade=(0, 0),
    uv=None,
    wrap=0,
    zwrite=False,
    ztest=True,
    inherit=0,
    normal=None,
    lit=False,
    distort=None,
    cut=None,
    edge=None,
    rim=None,
    alpha_tex=None,
    warp=None,
    soft=0,
    prio=0,
    offset=0,
    zsort=0,
    sprite=None,
    ring=None,
    ribbon=None,
    track=None,
    model=None,
    color="#ffffff",
    trail_uv=None
):
    n = {}
    pb, rb, sb = (BIND[b] for b in bind)
    n["CommonValues"] = {
        "MaxGeneration": {"Infinite": True} if count == INF else {"Value": count},
        "LocationEffectType": pb,
        "RotationEffectType": rb,
        "ScaleEffectType": sb,
        "Life": num(life if life != INF else 100),
        "Generation": {"GenerationTime": num(every), "GenerationTimeOffset": num(delay)},
        "Removal": {"WhenLifeIsExtinct": life != INF, "WhenParentIsRemoved": die_with_parent},
    }
    # place
    if path:
        n["LocationValues"] = {
            "Type": 3,
            "LocationFCurve": {"FCurve": {"Keys": {a: curve([(k[0], k[i + 1]) for k in path]) for i, a in enumerate("XYZ")}}},
        }
    elif move:
        n["LocationValues"] = {"Type": 2, "Easing": ease3(*move)}
    elif vel or acc or (pos and any(isinstance(p, tuple) for p in pos)):
        n["LocationValues"] = {
            "Type": 1,
            "PVA": {"Location": vec(pos or (0, 0, 0)), "Velocity": vec(vel or (0, 0, 0)), "Acceleration": vec(acc or (0, 0, 0))},
        }
    elif pos:
        n["LocationValues"] = {"Fixed": {"Location": fixed(pos)}}
    if face_vel:
        n["RotationValues"] = {"Type": 7}
    elif turnpath:
        n["RotationValues"] = {
            "Type": 5,
            "RotationFCurve": {"FCurve": {"Keys": {a: curve([(k[0], k[i + 1]) for k in turnpath]) for i, a in enumerate("XYZ")}}},
        }
    elif turn:
        n["RotationValues"] = {"Type": 2, "Easing": ease3(*turn)}
    elif spin or (rot and any(isinstance(p, tuple) for p in rot)):
        n["RotationValues"] = {"Type": 1, "PVA": {"Rotation": vec(rot or (0, 0, 0)), "Velocity": vec(spin or (0, 0, 0))}}
    elif rot:
        n["RotationValues"] = {"Fixed": {"Rotation": fixed(rot)}}
    if sizepath:
        n["ScalingValues"] = {
            "Type": 5,
            "FCurve": {"FCurve": {"Keys": {a: curve([(k[0], k[i + 1]) for k in sizepath]) for i, a in enumerate("XYZ")}}},
        }
    elif grow3:
        n["ScalingValues"] = {"Type": 2, "Easing": ease3(*grow3)}
    elif grow:
        n["ScalingValues"] = {"Type": 4, "SingleEasing": ease1(*grow)}
    elif size is not None:
        if isinstance(size, (int, float)):
            n["ScalingValues"] = {"Fixed": {"Scale": fixed((size,) * 3)}}
        elif len(size) == 2:
            n["ScalingValues"] = {"Type": 3, "SinglePVA": {"Scale": num(size)}}
        else:
            n["ScalingValues"] = {"Type": 1, "PVA": {"Scale": vec(size)}}
    if gen:
        k = gen[0]
        g = {"EffectsRotation": gen_rot}
        if k == "sphere":
            g.update(
                Type=1,
                Sphere={
                    "Radius": num(gen[1]),
                    "RotationX": num(gen[2] if len(gen) > 2 else (0, 360)),
                    "RotationY": num(gen[3] if len(gen) > 3 else (0, 360)),
                },
            )
        if k == "circle":  # radius, order(0 random,1 in order), division, axis(0x 1y 2z), start, end
            r, order, div = gen[1:4]
            ax = gen[4] if len(gen) > 4 else 1
            a0, a1 = gen[5:7] if len(gen) > 6 else (0, 360)
            g.update(
                Type=3,
                Circle={
                    "AxisDirection": ax,
                    "Division": div,
                    "Radius": num(r),
                    "AngleStart": num(a0),
                    "AngleEnd": num(a1),
                    "AngleNoize": num(gen[7] if len(gen) > 7 else 0),
                    "Type": order,
                },
            )
        if k == "line":
            g.update(
                Type=4,
                Line={
                    "Division": gen[4] if len(gen) > 4 else 32,
                    "PositionStart": vec(gen[1]),
                    "PositionEnd": vec(gen[2]),
                    "PositionNoize": num(gen[3] if len(gen) > 3 else 0),
                    "Type": gen[5] if len(gen) > 5 else 0,
                },
            )
        n["GenerationLocationValues"] = g
    if force:
        n["LocationAbsValues"] = {"LocalForceField%d" % (i + 1): f for i, f in enumerate(force)}
    n["DepthValues"] = {"DrawingPriority": prio, "DepthOffset": offset, "ZSort": zsort, **(({}))}
    r = {
        "Material": 7 if lit else (6 if distort is not None else 0),
        "EmissiveScaling": glow,
        "ColorTexture": ("../textures/%s.png" % tex) if tex else None,
        "NormalTexture": ("../textures/%s.png" % normal) if normal else None,
        "DistortionIntensity": distort,
        "Wrap": wrap,
        "AlphaBlend": BLEND[blend],
        "ZWrite": zwrite,
        "ZTest": ztest,
        "ColorInheritType": inherit,
    }
    if fade[0]:
        r.update(FadeInType=1, FadeIn={"Frame": fade[0]})
    if fade[1]:
        r.update(FadeOutType=1 if len(fade) < 3 else 2, FadeOut={"Frame": fade[1]})
    r.update(uvset(uv, tex))
    n["RendererCommonValues"] = r
    a = {}
    if cut is not None:
        c = {"Enabled": True}
        if isinstance(cut, tuple):
            c.update(Type=2, Easing=ease1(cut[0], cut[1], cut[2] if len(cut) > 2 else "inq"))
        else:
            c.update(Type=0, Fixed={"Threshold": cut})
        if edge:
            c["EdgeParam"] = {"EdgeThreshold": edge[0], "EdgeColor": rgba(edge[1]), "EdgeColorScaling": edge[2] if len(edge) > 2 else 1}
        a["AlphaCutoffParam"] = c
    if rim:
        a["FalloffParam"] = {
            "Enabled": True,
            "ColorBlendType": rim[3] if len(rim) > 3 else 0,
            "BeginColor": rgba(rim[0]),
            "EndColor": rgba(rim[1]),
            "Pow": rim[2],
        }
    if alpha_tex:
        a["AlphaTextureParam"] = {
            "Enabled": True,
            "Texture": "../textures/%s.png" % alpha_tex[0],
            "Wrap": alpha_tex[2] if len(alpha_tex) > 2 else 0,
            **uvset(alpha_tex[1], alpha_tex[0]),
        }
    if warp:
        a["UVDistortionTextureParam"] = {
            "Enabled": True,
            "Texture": "../textures/%s.png" % warp[0],
            "UVDistortionIntensity": warp[1],
            **uvset(warp[2], warp[0]),
        }
    if soft:
        a["SoftParticleParams"] = {"Enabled": True, "Distance": soft}
    if a:
        n["AdvancedRendererCommonValuesValues"] = a
    # look
    if sprite is not None:
        s = {"Billboard": BB[sprite if isinstance(sprite, str) else sprite[0]]}
        if not isinstance(sprite, str) and len(sprite) > 1:  # (mode, x0, y0, x1, y1)
            x0, y0, x1, y1 = sprite[1:]
            s.update(
                Position=1,
                Position_Fixed_LL={"X": x0, "Y": y0},
                Position_Fixed_LR={"X": x1, "Y": y0},
                Position_Fixed_UL={"X": x0, "Y": y1},
                Position_Fixed_UR={"X": x1, "Y": y1},
            )
        n["DrawingValues"] = {"Type": 2, "ColorAll": standard_color(color), "Sprite": s}
    elif ring is not None:  # dict(outer=(r,h) or ((r,h),(r,h),ease), inner=..., colors=(outer,center,inner), verts, center, bb)

        def rad(k, v):
            if isinstance(v[0], tuple):
                return {
                    k: 2,
                    k
                    + "_Easing": {
                        "Start": vec2(v[0]),
                        "End": vec2(v[1]),
                        "StartSpeed": v[2] if len(v) > 2 else 20,
                        "EndSpeed": v[3] if len(v) > 3 else -20,
                    },
                }
            return {k: 0, k + "_Fixed": {"Location": {"X": v[0], "Y": v[1]}}}

        o, c, i = ring["colors"]
        d = {
            "Billboard": BB[ring.get("bb", "flat")],
            "VertexCount": ring.get("verts", 48),
            "CenterRatio_Fixed": ring.get("center", 0.5),
            **rad("Outer", ring["outer"]),
            **rad("Inner", ring["inner"]),
        }
        for k, v in (("OuterColor", o), ("CenterColor", c), ("InnerColor", i)):
            d.update(color_param(k, v))
        n["DrawingValues"] = {"Type": 4, "Ring": d}
    elif model is not None:  # name or (name, culling 0 front 1 back 2 both, billboard)
        m = (model, 0) if isinstance(model, str) else model
        n["DrawingValues"] = {
            "Type": 5,
            "Model": {"Model": "../models/%s.efkmodel" % m[0], "Culling": m[1], "Billboard": BB[m[2]] if len(m) > 2 else 2},
            "ColorAll": standard_color(color),
        }
    elif track is not None:  # (front, middle, back) widths, color center/edge
        d = {
            "TrackSizeFor_Fixed": track[0],
            "TrackSizeMiddle_Fixed": track[1],
            "TrackSizeBack_Fixed": track[2],
            "SplineDivision": track[3] if len(track) > 3 else 3,
        }
        side = track[4] if len(track) > 4 else color
        shades = {
            "TrailColor" + k: standard_color(v)
            for k, v in (("Left", side), ("LeftMiddle", side), ("Center", color), ("CenterMiddle", color), ("Right", side), ("RightMiddle", side))
        }
        n["DrawingValues"] = {"Type": 6, "Track": d, **shades, **({"TextureUVType": trail_uv} if trail_uv else {})}
    elif ribbon is not None:
        w = ribbon if isinstance(ribbon, (int, float)) else ribbon[0]
        n["DrawingValues"] = {
            "Type": 3,
            "Ribbon": {
                "ViewpointDependent": True,
                "Position": 1,
                "Position_Fixed_L": -w / 2,
                "Position_Fixed_R": w / 2,
                "SplineDivision": 3,
                **color_param("ColorAll", color),
            },
            **({"TextureUVType": trail_uv} if trail_uv else {}),
        }
    else:
        n["DrawingValues"] = {"Type": 0}
    n["Name"] = name
    n["_kids"] = [c for c in children if c]
    return n


def turbulence(power, scale=4.0, seed=1):
    return {"Type": 1, "Power": power, "Turbulence": {"TurbulenceType": 1, "Seed": seed, "FieldScale": scale, "Octave": 1}}


def drag(p):
    return {"Type": 7, "Power": p}


def gravity(y, x=0, z=0):
    return {"Type": 8, "Gravity": {"X": x, "Y": y, "Z": z}}


def vortex(p, pos=(0, 0, 0)):
    return {"Type": 4, "Power": p, "Position": fixed(pos)}


def pull(p, control=1.0, lo=0, hi=0):
    return {"Type": 9, "Power": p, "AttractiveForce": {"Control": control, "MinRange": lo, "MaxRange": hi}}


def node_xml(n):
    kids = n["_kids"]
    body = "".join(xml(k, v) for k, v in n.items() if k != "_kids")
    return "<Node>%s<Children>%s</Children></Node>" % (body, "".join(node_xml(k) for k in kids))


def save(name, *nodes, frames=240, loop=False):
    os.makedirs(OUT, exist_ok=True)
    doc = (
        '<?xml version="1.0" encoding="utf-8"?><EffekseerProject><Root><Name>Root</Name><Children>%s</Children></Root><ToolVersion>1.80.5</ToolVersion><Version>3</Version><StartFrame>0</StartFrame><EndFrame>%d</EndFrame><IsLoop>%s</IsLoop></EffekseerProject>'
        % ("".join(node_xml(n) for n in nodes if n), frames, loop)
    )
    p = os.path.join(OUT, name + ".efkproj")
    open(p, "w", encoding="utf-8").write(doc)
    e = os.path.join(OUT, name + ".efkefc")
    if os.path.exists(e):
        os.remove(e)
    for _ in range(3):  # the editor sometimes hangs while it starts, so give up after 20 seconds and try again
        command = subprocess.Popen(
            ["xvfb-run", "-a", TOOL, "-cui", "-in", p, "-o", e], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True
        )
        try:
            command.wait(20)
            break
        except subprocess.TimeoutExpired:
            os.killpg(command.pid, signal.SIGKILL)
    ok = os.path.exists(e) and os.path.getsize(e) > 500
    os.remove(p)
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        open(name + ".efkproj", "w").write(doc)
    return ok
