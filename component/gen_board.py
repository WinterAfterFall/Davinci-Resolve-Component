"""Generate macros/TextBox/Board v1.0.setting: the full screen board with an underlined title (reference/board/blank-red.png). Names BD_*.
Changed from the picture (user, 2026-12-27): flat ground like Popup Text Box v2.0, one gold line round the board; no title plate: a white title over one gold line that fades out at both ends (draft A; a white line split by a snowflake was tried and dropped).
One Visibility key (50 frames): the whole board slides in from the right with motion blur, nothing else moves; closing slides it back out (user, 2026-12-27).
The content is plugged into the group and lies on the board, so it slides along.
  python -X utf8 component/gen_board.py [test DIR]
"""
import math
import os
import sys

from group_lib import E, L, PT, THEMES, V, combo, cost, evaluate, fuid, header, ok, over, point, raw, render, slider, textbox
from gen_graph_panels import H, HERE, RGB, W, Group
from gen_ability_page import MID, poly
from popup_frame import COLOURS, accent, calm, gate, grad, smooth

NAME = "../macros/TextBox/Board v1.0"
C = "BD_Ctrl."
FL, FT, FR, FB = 70, 104, 1850, 1012          # the gold frame; its raised part is 14 px from the top
PX, PW = 420, 1080                           # the raised part of the frame
TY, UY, LONG = 92, 158.5, 880                 # centre of the title, of the underline; length of the underline
SOFT = 14


def bez(p, n=14):
    """points of a Bezier curve (3 or 4 control points), without the last one"""
    out = []
    for i in range(n):
        t, q = i / n, p
        while len(q) > 1:
            q = [tuple(a + (b - a) * t for a, b in zip(u, v)) for u, v in zip(q, q[1:])]
        out.append(q[0])
    return out


def outline():
    """same path as the approved picture: round corners, raised in the middle for the title"""
    l, t, r, b, k, a, top = FL, FT, FR, FB, 92, 40, 14
    p0, p1, m = PX + 4, PX + PW - 4, k * .52
    return (bez([(p0 - k, t), (p0 - k + m, t), (p0 - m, top), (p0, top)], 24) + bez([(p1, top), (p1 + m, top), (p1 + k - m, t), (p1 + k, t)], 24)
            + bez([(r - a, t), (r, t), (r, t + a)]) + bez([(r, b - a), (r, b), (r - a, b)]) + bez([(l + a, b), (l, b), (l, b - a)]) + bez([(l, t + a), (l, t), (l + a, t)]) + [(l + a, t)])


def flake(R, w, rot, tol):
    """outline of the approved snowflake (centre 0, 0) as one polygon; the six openings round the middle are joined to it by a cut without width"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from PIL import Image, ImageDraw
    S = 24; n = int((R + 6) * 2 * S); im = Image.new("L", (n, n)); d = ImageDraw.Draw(im)
    def line(pts, a):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        q = [((x * c - y * s) * S + n / 2, (x * s + y * c) * S + n / 2) for x, y in pts]
        d.line(q, fill=255, width=round(w * S))
        for x, y in q:
            d.ellipse((x - w * S / 2, y - w * S / 2, x + w * S / 2, y + w * S / 2), fill=255)
    hexa = lambda q: [(R * q * math.sin(math.radians(i * 60)), -R * q * math.cos(math.radians(i * 60))) for i in range(7)]
    for k in range(6):
        a = rot + 60 * k
        line([(0, 0), (0, -R)], a)
        for p, l in ((.30, .16), (.46, .26), (.62, .22), (.76, .14), (.88, .07)):
            for s in (-1, 1):
                line([(0, -R * p), (s * R * l * .87, -R * p - R * l * .5)], a)
        for p, l in ((.46, .17), (.62, .14)):
            for s in (-1, 1):
                x, y = s * R * l * .87, -R * p - R * l * .5
                line([(x, y), (x, y - R * .07)], a); line([(x, y), (x + s * R * .06, y + R * .035)], a)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); x, y, r = R * s * S + n / 2, -R * c * S + n / 2, max(1.6, R * .022) * S + w * S / 2
        d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    line(hexa(.24), rot)
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    d.polygon([((x * c - y * s) * S + n / 2, (x * s + y * c) * S + n / 2) for x, y in hexa(.13)], fill=255)
    a = np.asarray(im.resize((n // 4, n // 4), Image.BOX), float); q = S / 4
    segs = [(np.asarray(s) + .5) / q - (R + 6) for s in plt.contour(a, [127]).allsegs[0]]
    area = lambda p: float(np.sum(p[:-1, 0] * p[1:, 1] - p[1:, 0] * p[:-1, 1]) / 2)
    def thin(p):          # Douglas-Peucker
        if len(p) < 3:
            return p
        u, v = p[0], p[-1]; e = v - u; ln = np.hypot(*e)
        dist = np.hypot(*(p - u).T) if ln < 1e-9 else abs(e[0] * (p[:, 1] - u[1]) - e[1] * (p[:, 0] - u[0])) / ln
        k = int(dist.argmax())
        return np.vstack([thin(p[:k + 1])[:-1], thin(p[k:])]) if dist[k] > tol else np.array([u, v])
    segs = sorted((s for s in segs if abs(area(s)) > .6), key=lambda s: -abs(area(s)))
    body = thin(segs[0])[:-1]; sign = area(segs[0]) > 0
    for hole in segs[1:]:
        if (area(hole) > 0) == sign:
            hole = hole[::-1]
        hole = thin(hole)[:-1]
        i, j = np.unravel_index(np.hypot(*(body[:, None] - hole[None]).transpose(2, 0, 1)).argmin(), (len(body), len(hole)))
        body = np.vstack([body[:i + 1], hole[j:], hole[:j + 1], body[i:]])
    return [tuple(p) for p in body]


def build():
    g = Group("BD_")
    g.control("HdrMain", header("Board", 4), "Controls")
    g.control("Theme", combo("Theme", [t[0] for t in THEMES]), "Controls")
    g.control("Visibility", slider("Visibility (key 0 > 1)", 1, 0, 1), "Controls")
    g.control("Content", slider("Content Blend (key 1 > 0 > 1 to change it)", 1, 0, 1), "Controls")
    g.control("Back", slider("Background Blend", .9, 0, 1), "Controls")
    g.control("HdrTitle", header("Title", 5), "Title")
    g.control("Title", textbox("Title", "Title", 1), "Title")
    g.pub.extend(("BD_Title", k, "Title", k, None) for k in ("Font", "Style"))
    g.control("TitlePx", slider("Size", 84, 20, 110, amin=1, amax=500), "Title")
    g.control("TitleIn", slider("Title Blend (key 1 > 0 > 1 to change it)", 1, 0, 1), "Title")
    g.theme(Gr=COLOURS["Gr"], Ln=accent(.866, .082), Rm=RIM)
    g.calc("In", smooth("Visibility"))
    shape = lambda n, c, r, pts, **kw: g.mask(n, "Polyline", c, r, W, H, Polyline=poly(pts, W, H), **kw)
    white = lambda n, c, r, m: g.bg(n, c, r, W, H, EffectMask=L(m, "Mask"), TopLeftRed=V(1), TopLeftGreen=V(1), TopLeftBlue=V(1))
    grow = lambda n, c, r, src, m: g.tool(n, "ErodeDilate", c, r, Input=L(src), Filter=V(3), XAmount=V(round(m / W, 7)))
    M = 8
    o = g.empty("Canvas", M, 0)
    # ---------------- ground: one see-through layer, the margin outside the frame a little brighter
    inside = white("Inside", M - 5, 1, shape("Outline", M - 6, 1, outline()))
    fill = g.merge("GroundM", M - 1, 2, g.bg("Margin", M - 1, 1, W, H, "Rm"), g.bg("Ground", M - 2, 2, W, H, "Gr"), EffectMask=L(inside))
    o = g.merge("BackM", M, 2, o, fill, Blend=E(f"{C}Back", .9))
    # ---------------- gold line on the frame; Silver has its own metal
    met = [(0, .95, .05), (.14, .76, .105), (.3, .94, .055), (.46, .73, .105), (.62, .91, .075), (.78, .74, .105), (.92, .95, .05), (1, .8, .1)]
    def colour(name, c, r, stops):
        n = g.bg(name, c, r, W, H, Type=fuid("Gradient"), Start=V("{ 0, 1 }"), End=V("{ 1, 0 }"), Gradient=grad(stops)); g.tools[n]["Colour"] = True; return n
    metal = g.tool("Metal", "Dissolve", M - 2, 6, Background=L(colour("GoldMetal", M - 4, 6, [(p, ok(l, c, 86) + [1]) for p, l, c in met])),
                   Foreground=L(colour("SilverMetal", M - 3, 6, [(p, ok(l, .004, 275) + [1]) for p, l, c in met])), Mix=E(f"({C}Theme > 7.5) and 1 or 0"))
    k = g.merge("Ring", M - 1, 5, grow("RingIn", M - 1, 4, inside, -2.25), grow("RingOut", M - 2, 5, inside, 2.25), Operator=fuid("Held Out"))
    o = g.merge("LineM", M, 7, o, metal, EffectMask=L(k))
    # ---------------- white snowflakes: one polygon each, no picture file
    big, small = flake(62, 2.2, 10, .2), flake(24, 1.8, 0, .15)
    m = None
    for i, (p, x, y) in enumerate(FLAKES):
        m = shape(f"Flake{i + 1}", M - 7 + i, 9, [(X + W / 2, Y + H / 2) for X, Y in (big if p else small)], Center=V(f"{{ {x / W:.6f}, {1 - y / H:.6f} }}"), **(dict(EffectMask=L(m, "Mask")) if m else {}))
    o = g.merge("SnowM", M, 9, o, white("Snow", M - 1, 9, m))
    # ---------------- underline: one gold line, faded at both ends
    u = g.mask("UnderMask", "Rectangle", M - 3, 12, W, H, Center=V(f"{{ 0.5, {1 - UY / H:.6f} }}"), Width=V(1), Height=V(5 / H))
    u = g.bg("UnderFade", M - 2, 12, W, H, Type=fuid("Gradient"), Start=V(f"{{ {.5 - LONG / 2 / W:.6f}, 0.5 }}"), End=V(f"{{ {.5 + LONG / 2 / W:.6f}, 0.5 }}"), Gradient=grad([(0, (0,) * 4), (.22, (1,) * 4), (.78, (1,) * 4), (1, (0,) * 4)]), EffectMask=L(u, "Mask"))
    g.tools[u]["Colour"] = True
    o = g.merge("UnderM", M, 12, o, g.bg("Under", M - 1, 12, W, H, "Ln", EffectMask=L(u)))
    t = g.text("Title", M - 1, 16, W, H, "", f"{C}TitlePx", str(W // 2), f"{TY} + {MID}*{C}TitlePx", left=False)
    g.tools[t]["inputs"]["StyledText"] = E(f"{C}Title.Value", "")
    cut = g.mask("TitleClip", "Rectangle", M - 1, 15, W, H, Width=V(round((PW - 40) / W, 6)), Height=V(2))          # the size is the user's: never made smaller to fit, what does not fit is cut off (user, 2026-12-27)
    o = g.merge("TitleM", M, 16, o, t, Blend=E(f"{C}TitleIn", 1), EffectMask=L(cut, "Mask"))
    # ---------------- the user's content, faded where it meets the frame or the title
    x0, y0, x1, y1 = FL + 27, FT + 27, FR - 27, FB - 27
    soft = g.mask("Soft", "Rectangle", M - 2, 18, W, H, Center=V(f"{{ {(x0 + x1) / 2 / W:.6f}, {1 - (y0 + y1) / 2 / H:.6f} }}"), Width=V((x1 - x0) / W), Height=V((y1 - y0) / H), CornerRadius=V(.08), SoftEdge=V(SOFT / W))
    soft = g.mask("TitleCut", "Rectangle", M - 1, 18, W, H, Center=V(f"{{ 0.5, {1 - 100 / H:.6f} }}"), Width=V((PW + 8) / W), Height=V(190 / H), CornerRadius=V(.2), PaintMode=fuid("Subtract"), EffectMask=L(soft, "Mask"))
    o = g.merge("ContentM", M, 18, o, None, Blend=E(f"{C}Content", 1), EffectMask=L(soft, "Mask"))
    # ---------------- slides in from the right edge; the blur belongs to the move, so it is off when the board stands still
    page = g.empty("Page", M + 1, 19)
    moving = f"({C}In > 0 and {C}In < 1) and 1 or 0"
    o = g.merge("Place", M + 1, 20, page, o, E(f"Point(0.5 + (1 - {C}In)*1.02, 0.5)", PT()), MotionBlur=E(moving, 0), Quality=V(6), ShutterAngle=V(180))
    o = gate(g, "Show", 22, page, o, f"{C}Visibility > 0", M + 1)
    cost(g.tools, "BD_Ctrl")
    return g.done(NAME + ".setting", "Board_v1", [("BD_ContentM", "Foreground", "Content")], o)


# the margin outside the frame: a little brighter than the ground
RIM = lambda h, c, l, n: (.5, c * .95 * calm(n), h)
FLAKES = [(1, 104, 138), (1, 1816, 978), (0, 104, 262), (0, 1816, 854), (0, 1640, 978)]          # (large, x, y)


if __name__ == "__main__":
    g = build()
    if "test" in sys.argv:
        from concurrent.futures import ThreadPoolExecutor
        from PIL import Image, ImageDraw
        out = sys.argv[sys.argv.index("test") + 1]
        os.makedirs(out, exist_ok=True)
        ground = Image.open(r"E:\Youtube\Workspace\WAF\style-research\info-box\final-A\source\gf\g95.png").convert("RGB").resize((W, H))
        th = {"Title": "Astra เหมาะกับทีมไหน"}
        sets = [th] + [dict(th, Theme=k) for k in range(1, 9)] + [dict(th, Visibility=v) for v in (0, .25, .5, .8)] + [dict(th, Title="หัวข้อยาวมากๆ ที่ต้องย่อให้พอดีกับป้ายหัวข้อของกระดาน")]
        card = Image.new("RGBA", (W, H)); ImageDraw.Draw(card).rectangle((60, 300, 1500, 700), fill=(255, 255, 255, 90)); ImageDraw.Draw(card).rectangle((900, 60, 1300, 330), fill=(255, 255, 255, 90))      # runs over the frame and the title on purpose
        vals = evaluate(g.tools, "BD_Ctrl", sets, out)
        with ThreadPoolExecutor(3) as ex:
            ims = list(ex.map(lambda v: over(ground, render(g.tools, v, g.output, {("BD_ContentM", "Foreground"): card})), vals))
        ims[0].save(os.path.join(out, "board.png"))
        S = Image.new("RGB", (3 * 800, 5 * 450))
        for i, im in enumerate(ims):
            S.paste(im.resize((800, 450)), (i % 3 * 800, i // 3 * 450))
        S.save(os.path.join(out, "sheet.png"))
        assert vals[9]["BD_Show", "Mix"] == "0" and vals[0]["BD_Place", "MotionBlur"] == "0" and vals[10]["BD_Place", "MotionBlur"] == "1"
