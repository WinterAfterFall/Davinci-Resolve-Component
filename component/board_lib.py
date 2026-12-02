"""Shared explainer-board building blocks (resolve-explainer-board look) for comp generators.

Usage:
    B = Board(adj_start=..., prefix="C6P1", comp_len=N)
    c = B.chain("C6P1_P1"); c.text(...); ...
    B.page(a, z, c)            # page gate window (SRT seconds)
    B.finish(base_comp, out_comp, t_in, t_out, slide_in=True, slide_out=True)
Times are SRT seconds (timeline time from 01:00:00:00); F() converts to comp frames.
"""
import math
import os
import re

FONT = "Open Sans Sukhumvit"
NAVY = (0.031, 0.157, 0.318)
FRAME_GOLD = (0.988, 0.8, 0.216)
WHITE = (1, 1, 1)
GOLD = (0.898039215686275, 0.694117647058824, 0.290196078431373)
ORANGE = (1.0, 0.62, 0.1)
GREY = (0.62, 0.67, 0.75)
CARD = (0.06, 0.22, 0.42)
BLUE = (0.12, 0.58, 1.0)
SLIDE, REVEAL, BOARD_ALPHA = 50, 15, 0.9
IMG_ROOT = "E:/Youtube/Image/hsr"


def clamp(e):
    return f"min(max({e},0),1)"


def smooth(p):
    return f"({p}*{p}*(3-2*{p}))"


def inp(name, value=None, expr=None, src=None, out="Output"):
    if src:
        return f'{name} = Input {{ SourceOp = "{src}", Source = "{out}", }},'
    parts = []
    if value is not None:
        parts.append(f"Value = {value},")
    if expr is not None:
        parts.append(f'Expression = "{expr}",')
    return f"{name} = Input {{ {' '.join(parts)} }},"


FRAME = [inp("Width", 1920), inp("Height", 1080), inp("UseFrameFormatSettings", 1)]
MASK = [inp("Filter", 'FuID { "Fast Gaussian" }'), inp("MaskWidth", 1920), inp("MaskHeight", 1080),
        inp("PixelAspect", "{ 1, 1 }"), inp("UseFrameFormatSettings", 1), inp("ClippingMode", 'FuID { "None" }')]


def match_brace(t, i):
    d = 0
    while True:
        c = t[i]
        if c == "{":
            d += 1
        elif c == "}":
            d -= 1
            if d == 0:
                return i
        elif c == '"':
            i += 1
            while t[i] != '"':
                if t[i] == "\\":
                    i += 1
                i += 1
        i += 1


class Board:
    def __init__(self, adj_start, prefix, comp_len, fps=60):
        self.adj, self.P, self.len, self.fps = adj_start, prefix, comp_len, fps
        self.tools, self.loaders, self.pages = [], {}, []

    def F(self, t):
        return int(round(t * self.fps)) - self.adj

    def add(self, name, ttype, inputs):
        # "time--5" would start a Lua comment and silently kill the expression (whole comp renders black)
        inputs = [i.replace("--", "+") if "Expression" in i else i for i in inputs]
        self.tools.append((name, ttype, inputs))

    def chain(self, prefix, canvas_color=None, alpha=1.0):
        return Chain(self, prefix, canvas_color, alpha)

    def win(self, a, z=None, fin=REVEAL, fout=15):
        """blend expression: fade in at a, fade out at z (SRT seconds)."""
        e = clamp(f"(time-{self.F(a)})/{fin}")
        if z is not None:
            e += "*" + clamp(f"({self.F(z)}-time)/{fout}")
        return e

    def page(self, a, z, chain):
        self.pages.append((a, z, chain.out))

    def finish(self, base_path, out_path, t_in, t_out, slide_in=True, slide_out=True):
        P, F = self.P, self.F
        board = Chain(self, P + "_Board", NAVY, alpha=BOARD_ALPHA)
        board.rect("Frame", 0.5, 0.5, 1 - 2 * 0.01316, 1 - 2 * 0.0229, FRAME_GOLD, None, radius=0.02,
                   solid=False, border=0.0025)
        last = board.out
        for k, (a, z, out) in enumerate(self.pages):
            gi = clamp(f"(time-{F(a)})/15") if a is not None else "1"
            go = clamp(f"({F(z)}-time)/20") if z is not None else "1"
            name = f"{P}_Page{k + 1}"
            self.add(name, "Merge", [inp("Background", src=last), inp("Foreground", src=out),
                                     inp("PerformDepthMerge", 0), inp("Blend", 0, f"{gi}*{go}")])
            last = name
        sin = smooth(clamp(f"(time-{F(t_in)})/{SLIDE}")) if slide_in else "1"
        sout = smooth(clamp(f"(time-{F(t_out)})/{SLIDE}")) if slide_out else "0"
        ws = f"({sin}-{sout})"
        self.add(P + "_BoardMove", "Transform", [inp("Input", src=last),
                                                 inp("Center", "{ 0.5, 0.5 }", f"Point(0.5+(1-({ws}))*1.02, 0.5)")])
        sp = []
        if slide_in:
            q = clamp(f"(time-{F(t_in)})/{SLIDE}")
            sp.append(f"{q}*(1-{q})")
        if slide_out:
            q = clamp(f"(time-{F(t_out)})/{SLIDE}")
            sp.append(f"{q}*(1-{q})")
        speed = "+".join(sp) or "0"
        self.add(P + "_MoBlur", "DirectionalBlur", [inp("Input", src=P + "_BoardMove"), inp("Type", 0), inp("Angle", 0),
                                                    inp("Length", 0, f"1.02*6*({speed})/{SLIDE}"),
                                                    inp("Blend", 0, f"({speed}) > 0.001 and 1 or 0")])
        lo = F(t_in) if slide_in else -10
        hi = F(t_out) + SLIDE + 2 if slide_out else self.len + 10
        self.add(P + "_BoardOver", "Merge", [inp("Background", src="MediaIn1"), inp("Foreground", src=P + "_MoBlur"),
                                             inp("PerformDepthMerge", 0),
                                             inp("Blend", 0, f"(time >= {lo} and time <= {hi}) and 1 or 0")])
        self._write(base_path, out_path)

    def _tool_text(self, name, ttype, inputs, x, y):
        body = "\n".join("\t\t\t\t" + i for i in inputs)
        clips = ""
        if ttype == "Loader":
            clips = ("\t\t\tClips = {\n\t\t\t\tClip {\n\t\t\t\t\tID = \"Clip1\",\n"
                     f"\t\t\t\t\tFilename = \"{self.loaders[name]}\",\n\t\t\t\t\tFormatID = \"PNGFormat\",\n"
                     "\t\t\t\t\tStartFrame = -1,\n\t\t\t\t\tLengthSetManually = true,\n\t\t\t\t\tTrimIn = 0,\n"
                     "\t\t\t\t\tTrimOut = 0,\n\t\t\t\t\tExtendFirst = 0,\n\t\t\t\t\tExtendLast = 0,\n"
                     "\t\t\t\t\tLoop = 1,\n\t\t\t\t\tAspectMode = 0,\n\t\t\t\t\tDepth = 0,\n\t\t\t\t\tTimeCode = 0,\n"
                     f"\t\t\t\t\tGlobalStart = 0,\n\t\t\t\t\tGlobalEnd = {self.len}\n\t\t\t\t}}\n\t\t\t}},\n")
        return (f"\t\t{name} = {ttype} {{\n\t\t\tNameSet = true,\n{clips}\t\t\tInputs = {{\n{body}\n\t\t\t}},\n"
                f"\t\t\tViewInfo = OperatorInfo {{ Pos = {{ {x}, {y} }} }},\n\t\t}},\n")

    def _write(self, base_path, out_path):
        COL, ROW = 110, 33
        pos, col, x = {}, {}, 0
        for nme, t, _ in self.tools:
            pre = nme.rsplit("_", 1)[0] if nme.count("_") >= 2 else nme
            if pre not in col:
                col[pre] = [x, 0]
                x += 3 * COL
            cx, cy = col[pre]
            pos[nme] = (cx + (COL if t == "Merge" else 0), cy)
            col[pre][1] += ROW
        comp = open(base_path, encoding="utf-8").read()
        ti = comp.index("\tTools = {")
        te = match_brace(comp, comp.index("{", ti))
        body = comp[ti + len("\tTools = {"):te]
        keep = ""
        for nm in ("MediaIn1", "Left", "Right", "MediaOut1"):
            if f"\t\t{nm} = " in body:
                i = body.index(f"\t\t{nm} = ")
                e = match_brace(body, body.index("{", i))
                keep += body[i:e + 1] + ",\n"
        keep = re.sub(r'(MediaOut1 = Saver \{.*?Input = Input \{\s*SourceOp = ")\w+(")',
                      r"\g<1>" + self.P + r"_BoardOver\2", keep, count=1, flags=re.S)
        assert self.P + "_BoardOver" in keep
        new = "\n" + keep + "".join(self._tool_text(n, t, i, *pos[n]) for n, t, i in self.tools) + "\t"
        comp = comp[:ti + len("\tTools = {")] + new + comp[te:]
        open(out_path, "w", encoding="utf-8", newline="\n").write(comp)
        print(out_path, "tools", len(self.tools))


class Chain:
    def __init__(self, B, prefix, canvas_color=None, alpha=1.0):
        self.B, self.p = B, prefix
        self.out = prefix + "Canvas"
        c = canvas_color or (0, 0, 0)
        B.add(self.out, "Background", FRAME + [inp("TopLeftRed", c[0]), inp("TopLeftGreen", c[1]),
                                               inp("TopLeftBlue", c[2]),
                                               inp("TopLeftAlpha", alpha if canvas_color else 0)])

    def merge(self, src, blend_expr, extra=()):
        m = f"{src}_M"
        self.B.add(m, "Merge", [inp("Background", src=self.out), inp("Foreground", src=src),
                                inp("Blend", 0, blend_expr), inp("PerformDepthMerge", 0)] + list(extra))
        self.out = m

    def _reveal(self, at, until, rise, x, y):
        F = self.B.F
        if at is None:
            return [inp("Center", f"{{ {x}, {y} }}")], ("1" if until is None else self.B.win(-1e6, until))
        e = smooth(clamp(f"(time-{F(at)})/{REVEAL}"))
        return [inp("Center", f"{{ {x}, {y} }}", f"Point({x}, {y}-{rise}*(1-{e}))")], self.B.win(at, until)

    def text(self, name, s, x, y, size, color, at, until=None, rise=0.025):
        name = self.p + name
        s = s.replace("\n", "\\n").replace('"', '\\"')
        cen, bl = self._reveal(at, until, rise, x, y)
        self.B.add(name, "TextPlus", FRAME + cen + [
            inp("StyledText", f'"{s}"'), inp("Font", f'"{FONT}"'), inp("Style", '"Bold"'), inp("Size", size),
            inp("Red1", color[0]), inp("Green1", color[1]), inp("Blue1", color[2])])
        self.merge(name, bl)

    def rect(self, name, x, y, w, h, color, at, until=None, radius=0.0, grow=0, solid=True, border=0.0,
             rise=0.025, alpha=1.0):
        name = self.p + name
        F = self.B.F
        if grow:
            g = smooth(clamp(f"(time-{F(at)})/{grow}"))
            size = [inp("Center", f"{{ {x - w / 2}, {y} }}", f"Point({x - w / 2}+{w}*{g}/2, {y})"),
                    inp("Width", w, f"{w}*{g}")]
            bl = "1" if until is None else self.B.win(-1e6, until)
        else:
            cen, bl = self._reveal(at, until, rise, x, y)
            size = cen + [inp("Width", w)]
        extra = [] if solid else [inp("Solid", 0), inp("BorderWidth", border)]
        self.B.add(name + "Mask", "RectangleMask", MASK + size + [inp("Height", h), inp("CornerRadius", radius)] + extra)
        self.B.add(name, "Background", FRAME + [inp("EffectMask", src=name + "Mask", out="Mask"),
                                                inp("TopLeftRed", color[0]), inp("TopLeftGreen", color[1]),
                                                inp("TopLeftBlue", color[2])])
        self.merge(name, bl if alpha >= 1 else f"({bl})*{alpha}")

    def hline(self, name, x0, x1, y, at, color=GOLD, until=None):
        self.rect(name, (x0 + x1) / 2, y, x1 - x0, 0.004, color, at, until=until, grow=20)

    def card(self, name, x, y, w, h, at, until=None, edge=GOLD):
        self.rect(name + "E", x, y, w + 0.004, h + 0.007, edge, at, until=until, radius=0.08)
        self.rect(name + "F", x, y, w, h, CARD, at, until=until, radius=0.08)

    def polyline(self, name, pts, color, thick_px, draw_at, draw_frames, blend_expr="1", x_draw=None):
        """Line through pts (frame coords) built from rotated RectangleMasks chained on one Background;
        revealed left->right by a growing rect (PaintMode Minimum)."""
        name = self.p + name
        prev = None
        for k in range(len(pts) - 1):
            (xa, ya), (xb, yb) = pts[k], pts[k + 1]
            dxp, dyp = (xb - xa) * 1920, (yb - ya) * 1080
            L = math.hypot(dxp, dyp)
            ang = math.degrees(math.atan2(dyp, dxp))
            m = f"{name}S{k}"
            ins = MASK + [inp("Center", f"{{ {(xa + xb) / 2}, {(ya + yb) / 2} }}"),
                          inp("Width", round((L + thick_px) / 1920, 5)), inp("Height", round(thick_px / 1080, 5)),
                          inp("Angle", round(ang, 3)), inp("CornerRadius", 1)]
            if prev:
                ins.append(inp("EffectMask", src=prev, out="Mask"))
            self.B.add(m, "RectangleMask", ins)
            prev = m
        x0 = min(p[0] for p in pts) - 0.01
        x1 = max(p[0] for p in pts) + 0.01
        F = self.B.F
        g = smooth(clamp(f"(time-{F(draw_at)})/{draw_frames}")) if draw_at is not None else "1"
        W = x1 - x0
        rv = f"{name}Rev"
        self.B.add(rv, "RectangleMask", MASK + [
            inp("PaintMode", 'FuID { "Minimum" }'), inp("EffectMask", src=prev, out="Mask"),
            inp("Center", f"{{ {x0 + W / 2}, 0.5 }}", f"Point({x0}+{W}*{g}/2, 0.5)"),
            inp("Width", W, f"{W}*{g}"), inp("Height", 1.2)])
        self.B.add(name, "Background", FRAME + [inp("EffectMask", src=rv, out="Mask"),
                                                inp("TopLeftRed", color[0]), inp("TopLeftGreen", color[1]),
                                                inp("TopLeftBlue", color[2])])
        self.merge(name, blend_expr)

    def dot(self, name, x, y, d, color, at, until=None):
        name = self.p + name
        F = self.B.F
        e = smooth(clamp(f"(time-{F(at)})/10"))
        self.B.add(name + "Mask", "EllipseMask", MASK + [inp("Center", f"{{ {x}, {y} }}"),
                                                         inp("Width", d, f"{d}*{e}"),
                                                         inp("Height", d, f"{d}*{e}")])
        self.B.add(name, "Background", FRAME + [inp("EffectMask", src=name + "Mask", out="Mask"),
                                                inp("TopLeftRed", color[0]), inp("TopLeftGreen", color[1]),
                                                inp("TopLeftBlue", color[2])])
        self.merge(name, "1" if until is None else self.B.win(-1e6, until))
