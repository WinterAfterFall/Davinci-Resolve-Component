"""Generate macros/TextBox/Popup Text Box v2.0.setting: the gold framed popup with a title plate (reference/popup, one gold line round the box and the plate: user, 2026-12-27). Names PB_*.
One Visibility key (60 frames): box 0-50 % and title plate 0-40 % open together, each from a gold line; title text 30-70 %; content 50-100 % (user, 2026-12-27).
  python -X utf8 component/gen_popup.py [test DIR]
"""
import json
import os
import re
import sys

from group_lib import E, L, PT, THEMES, V, checkbox, combo, cost, evaluate, fuid, header, keys_text, loader_text, over, point, render, slider, textbox
from gen_graph_panels import H, HERE, RGB, W, Group
from gen_ability_page import GAME, MID, WFUN
from popup_frame import CX, COLOURS, PH, frame, gate, motion, smooth

NAME = "../macros/TextBox/Popup Text Box v2.0"
C = "PB_Ctrl."
CY = "PB_Ctrl.Cy"                     # centre of the box; as designed y 469
PW = f"{C}PlateW"
SOFT = 14                            # softness of the content edges in px


def build():
    g = Group("PB_")
    # ---------------- controls
    g.control("HdrMain", header("Popup", 4), "Controls")
    g.control("Theme", combo("Theme", [t[0] for t in THEMES]), "Controls")
    g.control("Visibility", slider("Visibility (key 0 > 1)", 1, 0, 1), "Controls")
    g.control("LContent", slider("Left Content (key 0 - 1)", 1, 0, 1), "Controls")
    g.control("Content", slider("Right Content (key 0 - 1, whole box when Split = 0)", 1, 0, 1), "Controls")
    g.control("HdrBox", header("Box", 5), "Controls")
    g.control("Center", point("Center"), "Controls")
    g.control("BoxW", slider("Width (px)", 1460, 300, 1900, amin=1, amax=1900), "Controls")
    g.control("BoxH", slider("Height (px)", 678, 200, 960, amin=1, amax=960), "Controls")
    g.control("Split", slider("Split (0 = off, 1 = all left)", 0, 0, 1), "Controls")
    g.control("Back", slider("Background Blend", .9, 0, 1), "Controls")
    font = lambda tool, page: g.pub.extend((tool, k, page, k, None) for k in ("Font", "Style"))          # every text has its own font
    g.control("HdrTitle", header("Title", 7), "Title")
    g.control("ShowT", checkbox("Show Title", 1), "Title")
    g.control("Title", textbox("Title", "Title", 1), "Title")
    font("PB_Title", "Title")
    g.control("TitlePx", slider("Size", 74, 20, 110, amin=1, amax=500), "Title")
    g.control("PlateW", slider("Title Box Width (px)", 700, 200, 1400, amin=1, amax=1900), "Title")
    g.control("TitleIn", slider("Title Blend (key 1 > 0 > 1 to change it)", 1, 0, 1), "Title")
    for q, side, name, text in (("L", "Left Text", "Left Text (needs Split > 0)", "Left Text"), ("", "Right Text", "Right Text (whole box when Split = 0)", "Text 1\nText 2")):
        g.control("Hdr" + q + "Text", header(name, 8), side)
        g.control(q + "Text", textbox("Text", text, 8), side)
        font("PB_" + q + "Body", side)
        g.control(q + "TextPx", slider("Size", 60, 20, 120, amin=1, amax=500), side)
        g.control(q + "TextC", point("Center"), side)
        g.control(q + "Align", combo("Align", ["Center", "Left"]), side)
        g.control(q + "Gold", combo("Colour", ["White", "Gold"]), side)
        g.control(q + "LineSp", slider("Line Spacing", 1, .3, 2, amin=0, amax=10), side)
    g.theme(**{n: c for n, c in COLOURS.items() if n != "Ln"})
    motion(g)
    part = lambda a, b: smooth(f"(Visibility - {a})/{b - a:g}")
    g.calc("Ti", f"TitleIn*{part(.3, .7)}")
    for q in ("", "L"):                                           # one switch per side, the same entrance
        g.calc(q + "Ci", f"{q}Content*{part(.6667, 1)}")
    o = frame(g, split=True)
    X, sp = 23, f"{C}Split"
    # ---------------- the whole popup is placed on the page
    page = g.empty("Page", X + 2, 21)
    o = g.merge("Place", X + 2, 22, page, o, E(f"Point({C}Center.X, {C}Center.Y)", PT()))
    # ---------------- content masks, in page pixels: the box without the title plate, faded at the edges, cut at the split. They are also the group's two extra outputs:
    # plugged into the Effect Mask of any node laid over the popup, they cut and fade that node just like the typed texts.
    # Content shows only after the box is fully open, so they read the plain box size: no motion to work out
    ox, oy = f"({C}Center.X - 0.5)", f"({C}Center.Y - 0.5)"
    soft = g.mask("Soft", "Rectangle", X - 5, 24, W, H, Center=E(f"Point({C}Center.X, 1 - ({CY})/{H} + {oy})", PT()), Width=E(f"({C}BoxW - 54)/{W}", .5), Height=E(f"({C}BoxH - 54)/{H}", .5),
                  CornerRadius=E(f"math.min(1, 166/math.max(1, math.min({C}BoxW, {C}BoxH) - 54))", .2), SoftEdge=V(SOFT / W))
    soft = g.mask("PlateCut", "Rectangle", X - 4, 24, W, H, Center=E(f"Point({C}Center.X, 1 - ({CY} - {C}BoxH/2)/{H} + {oy})", PT()), Width=E(f"({PW} + 4)*{C}ShowT/{W}", .5), Height=V((PH + 4) / H),
                  CornerRadius=V(.27), PaintMode=fuid("Subtract"), EffectMask=L(soft, "Mask"))
    for q, side, row, lo, hi, on in (("", "Right", 24, sp, "1", f"{sp} < 1"), ("L", "Left", 26, "0", sp, f"{sp} > 0")):
        a, b = (f"(({sp} > 0) and {C}BoxW*({sp} - 0.5) + {SOFT} or 0 - 1500)", "1500") if q == "" else ("(0 - 1500)", f"(({sp} < 1) and {C}BoxW*({sp} - 0.5) - {SOFT} or 1500)")
        m = g.mask(side + "ContentMask", "Rectangle", X - 3, row, W, H, Center=E(f"Point({C}Center.X + ({a} + {b})/{2 * W}, 0.5)", PT()), Width=E(f"math.max(0, {b} - {a})/{W}", .5), Height=V(3), SoftEdge=V(SOFT / W),
                   Level=E(f"({on}) and {C}{q}Ci or 0", 1), PaintMode=fuid("Multiply"), EffectMask=L(soft, "Mask"))
        px = f"{C}{q}TextPx"
        x = f"(({C}{q}Align > 0.5) and {CX} - {C}BoxW/2 + {C}BoxW*{lo} + 70 or {CX} + {C}BoxW*({lo} + {hi} - 1)/2) + ({C}{q}TextC.X - 0.5 + {ox})*{W}"
        t = g.text(q + "Body", X + 1, row, W, H, "", px, x, f"{CY} + 26*{C}ShowT - ({C}{q}TextC.Y - 0.5 + {oy})*{H} + {MID}*{px}", left=False)
        g.tools[t]["inputs"].update(StyledText=E(f"{C}{q}Text.Value", ""), LineSpacing=E(f"{C}{q}LineSp", 1), HorizontalLeftCenterRight=E(f"({C}{q}Align > 0.5) and (0 - 1) or 0"),
                                    **{k + "1": E(f"({C}{q}Gold > 0.5) and {C}Nu{b} or 1", 1) for k, b in RGB})
        o = gate(g, side + "On", row + 1, o, g.merge(side + "M", X + 2, row, o, t, EffectMask=L(m, "Mask")), f"{on} and {C}{q}Ci > 0", X + 2)
    o = g.tool("Show", "Dissolve", X + 3, 28, Background=L(page), Foreground=L(o), Mix=E(f"({C}Visibility > 0) and 1 or 0", 1))          # closed: nothing is computed
    cost(g.tools, "PB_Ctrl")
    return g.done(NAME + ".setting", "Popup_Text_Box_v2", [], o, [("PB_LeftContentMask", "Mask", "Mask Left"), ("PB_RightContentMask", "Mask", "Mask Right")])


def page():
    """Popup_Text_Box_Test.setting: the popup over a game picture with sample text and keys: opens 10-100, changes its text 120-180, closes 200-290"""
    s = open(os.path.join(HERE, NAME + ".setting"), encoding="utf-8").read()
    s = s[s.index("\t\tPopup_Text_Box_v2 = GroupOperator"):s.rindex("\n\t},")].rstrip()
    for k, v in (("Title", '"สรุป Astra"'), ("Text", json.dumps("ยืนครบ 4 เทิร์นก่อนกดท่าไม้ตาย\nเลือก Eidolon 1 ก่อน Light Cone", ensure_ascii=False)), ("LText", '"Astra Yao"'), ("Split", "0.35"), ("Align", "0"), ("TextPx", "50")):
        s, n = re.subn(rf"(\t\t\t\t\t\t{k} = Input \{{ Value = )(\"(?:[^\"\\]|\\.)*\"|[-\d.]+),", lambda m: m[1] + v + ",", s, count=1); assert n == 1, k
    for k, ks in (("Visibility", [(10, 0), (100, 1), (200, 1), (290, 0)]), ("Content", [(120, 1), (150, 0), (180, 1)])):
        s, n = re.subn(rf"(\t\t\t\t\t\t{k} = Input \{{) Value = [-\d.]+, \}}", rf'\g<1> SourceOp = "PB_{k}Keys", Source = "Value", }}', s, count=1); assert n == 1, k
        s = s.replace("\t\t\tTools = ordered() {\n", "\t\t\tTools = ordered() {\n" + keys_text(f"PB_{k}Keys", ks), 1)
    back = "\n".join(l[2:] for l in loader_text("Pic_Game", dict(file=GAME, pos=(0, 132))))
    m = '\t\tPopup_Merge = Merge { NameSet = true, Inputs = { Background = Input { SourceOp = "Pic_Game", Source = "Output", }, PerformDepthMerge = Input { Value = 0, }, }, ViewInfo = OperatorInfo { Pos = { 220, 132 } }, },'
    open(os.path.join(HERE, "Popup_Text_Box_Test.setting"), "w", encoding="utf-8", newline="\n").write("{\n\tTools = ordered() {\n" + back + "\n" + s + ",\n" + m + "\n\t},\n}\n")


if __name__ == "__main__":
    g = build()
    page()
    if "test" in sys.argv:
        from concurrent.futures import ThreadPoolExecutor
        import numpy as np
        from PIL import Image
        out = sys.argv[sys.argv.index("test") + 1]
        os.makedirs(out, exist_ok=True)
        ref = Image.open(os.path.join(HERE, "..", "reference", "popup", "red.png")).convert("RGB")
        ground = Image.open(r"E:\Youtube\Workspace\WAF\style-research\popup\final-blank\source\gf\c30.png") if os.path.exists(r"E:\Youtube\Workspace\WAF\style-research\popup\final-blank\source\gf\c30.png") else Image.new("RGB", (W, H), (45, 48, 52))
        ground = ground.convert("RGB").resize((W, H))
        blank = {"Title": "Recap", "Text": ""}
        th = {"Title": "สรุป Astra", "Text": "ยืนครบ 4 เทิร์นก่อนกดท่าไม้ตาย\nเลือก Eidolon 1 ก่อน Light Cone\nตัวหนังสือยาวมากจนเกินกล่องก็ต้องย่อให้พอดีเองไม่ล้นออกไปนอกกรอบทอง"}
        sets = [blank, th, dict(th, Theme=5, Align=1, Gold=1, Text="ยืนครบ 4 เทิร์น\nกดท่าไม้ตาย"), dict(th, ShowT=0, BoxW=900, BoxH=320, Text="ไม่มีหัวข้อ"),
                dict(th, Theme=2, BoxW=1700, BoxH=850, PlateW=1000, Title="หัวข้อยาวๆ ที่ต้องย่อให้พอดีกล่อง"), dict(th, Theme=8, Center="{ 0.4, 0.4 }", BoxW=1000)] + [dict(th, Visibility=v) for v in (0, .1, .2, .35, .5, .85)] + [dict(th, Content=0), dict(th, Visibility=0, Content=1)]
        sp = dict(th, LText="ฝั่งซ้าย", Text="อธิบายด้านขวา\nสองบรรทัด", Split=.4)
        sets += [dict(sp, Theme=k, Back=.5 if k == 1 else .9) for k in (0, 1, 2, 5, 8)] + [dict(sp, Split=1), dict(sp, Visibility=.35), dict(sp, LContent=0), dict(sp, TextC="{ 0.3, 0.5 }", LTextC="{ 0.65, 0.5 }")]
        vals = evaluate(g.tools, "PB_Ctrl", sets, out)
        with ThreadPoolExecutor(3) as ex:
            ims = list(ex.map(lambda v: over(ground, render(g.tools, v, g.output, {})), vals))
        S = Image.new("RGB", (3 * 800, 8 * 450))
        for i, im in enumerate(ims):
            S.paste(im.resize((800, 450)), (i % 3 * 800, i // 3 * 450))
        S.save(os.path.join(out, "popup.png"))
        S = Image.new("RGB", (1500, 1560)); S.paste(ref.crop((210, 50, 1710, 830)), (0, 0)); S.paste(ims[0].crop((210, 50, 1710, 830)), (0, 780)); S.save(os.path.join(out, "popup_cmp.png"))
        assert vals[12]["PB_RightOn", "Mix"] == "0" and vals[12]["PB_TitleM", "Blend"] == "1" and vals[13]["PB_Show", "Mix"] == "0"
        assert vals[6]["PB_Show", "Mix"] == "0" and np.abs(np.asarray(ims[6], int) - np.asarray(ground, int)).max() <= 1
