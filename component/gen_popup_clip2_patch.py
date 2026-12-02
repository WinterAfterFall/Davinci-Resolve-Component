"""Emit only the tools of one prefix from gen_popup_clip2.py as a pasteable .setting.

Used to patch the live clip-2 comp without regenerating it. The first merge's Background is
left unconnected; wire it to the current end of the content chain after pasting.

usage: python gen_popup_clip2_patch.py <prefix> <out.setting>     e.g. P2_E
"""
import sys

here = __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0]
src = open(f"{here}/gen_popup_clip2.py", encoding="utf-8").read()
exec(src.split("# ---------------------------------------------------------------- macro edits")[0])

prefix, out = sys.argv[1], sys.argv[2]
picked = [t for t in tools if t[0].startswith(prefix)]
first_merge = next(t[0] for t in picked if t[1] == "Merge")
body = ""
for k, (name, ttype, inputs, x, y) in enumerate(picked):
    if name == first_merge:
        inputs = [i for i in inputs if not i.startswith("Background =")]
    lines = "\n".join("\t\t\t\t" + i for i in inputs)
    body += (f"\t\t{name} = {ttype} {{\n\t\t\tNameSet = true,\n\t\t\tInputs = {{\n{lines}\n\t\t\t}},\n"
             f"\t\t\tViewInfo = OperatorInfo {{ Pos = {{ {(k % 6) * 110}, {(k // 6) * 40} }} }},\n\t\t}},\n")
open(out, "w", encoding="utf-8", newline="\n").write("{\n\tTools = ordered() {\n" + body + "\t},\n}\n")
last_merge = [t[0] for t in picked if t[1] == "Merge"][-1]
print("tools", len(picked), "first merge", first_merge, "last merge", last_merge)
