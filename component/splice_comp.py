"""Swap the ClipCallback group inside an exported comp for the current .setting version,
keeping the outside wiring (MediaIn1 -> footage, MediaIn2 -> cover) and the user's text."""
import re
import sys

comp_in, setting, old_setting, comp_out = sys.argv[1:5]
comp = open(comp_in, encoding="utf-8").read()
new = open(setting, encoding="utf-8").read()
old_set = open(old_setting, encoding="utf-8").read()


def block(text, header):
    a = text.index(header)
    depth = 0
    for j in range(text.index("{", a), len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return a, j + 1
    raise ValueError(header)


def sub_once(g, old, new_text):
    assert g.count(old) == 1, ("not found once", old[:80])
    return g.replace(old, new_text)


na, nb = block(new, "ClipCallback = GroupOperator {")
g = new[na:nb]
g = sub_once(g, "CC_Blur = Blur {\n\t\t\t\t\tNameSet = true,\n\t\t\t\t\tInputs = {\n",
             "CC_Blur = Blur {\n\t\t\t\t\tNameSet = true,\n\t\t\t\t\tInputs = {\n"
             '\t\t\t\t\t\tInput = Input { SourceOp = "MediaIn1", Source = "Output", },\n')
g = sub_once(g, 'Background = Input { SourceOp = "CC_Ctrl", Source = "Output", },\n\t\t\t\t\t\tCenter = Input { Value = { 0.5, 0.54 }',
             'Background = Input { SourceOp = "CC_Ctrl", Source = "Output", },\n'
             '\t\t\t\t\t\tForeground = Input { SourceOp = "MediaIn2", Source = "Output", },\n'
             '\t\t\t\t\t\tCenter = Input { Value = { 0.5, 0.54 }')
texts = re.findall(r'StyledText = Input \{ Value = "([^"]*)"', old_set)
body = [t for t in texts if t != "Guide Pearl"]
assert len(body) == 1, texts
g = sub_once(g, r'Value = "Text line 1\nText line 2\nText line 3"', 'Value = "%s"' % body[0])

ca, cb = block(comp, "ClipCallback = GroupOperator {")
open(comp_out, "w", encoding="utf-8", newline="\n").write(comp[:ca] + g + comp[cb:])
print("ok")
