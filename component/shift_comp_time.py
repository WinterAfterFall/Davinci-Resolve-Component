"""shift_comp_time.py <in.comp> <out.comp> <D> [start end]

Re-time a generated comp so what happened at frame F now happens at comp time F - D.
Used when the Adjustment Clip on the timeline doesn't start its comp at frame 0 (e.g. a copied clip
whose comp runs -1780..4484): generate in "config frames", then shift by D = config frame - comp frame.

- every Expression: `time` -> `(time+D)`
- every spline / path KeyFrames block: key frames and LH/RH handle x values move by -D
- Loader GlobalStart/GlobalEnd and GlobalIn/GlobalOut: set to [start, end] when given
"""
import re
import sys

src, dst, D = sys.argv[1], sys.argv[2], int(sys.argv[3])
rng = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else None
t = open(src, encoding="utf-8").read()


def fix_expr(m):
    body = re.sub(r"(?<![\w.])time(?!\w)", f"(time+{D})", m.group(2))
    return m.group(1) + body + '"'


t, n_expr = re.subn(r'(Expression = ")((?:[^"\\]|\\.)*)"', fix_expr, t)


def fix_keys(block):
    block = re.sub(r"\[(-?\d+(?:\.\d+)?)\] = \{",
                   lambda m: "[%s] = {" % fmt(float(m.group(1)) - D), block)
    block = re.sub(r"\b(LH|RH) = \{ (-?\d+(?:\.\d+)?),",
                   lambda m: "%s = { %s," % (m.group(1), fmt(float(m.group(2)) - D)), block)
    return block


def fmt(x):
    return str(int(x)) if x == int(x) else f"{x:.4f}".rstrip("0").rstrip(".")


out, i, n_kf = [], 0, 0
for m in re.finditer(r"KeyFrames = \{", t):
    if m.start() < i:
        continue
    j, depth = m.end(), 1
    while depth:
        c = t[j]
        depth += (c == "{") - (c == "}")
        j += 1
    out.append(t[i:m.end()])
    out.append(fix_keys(t[m.end():j]))
    i = j
    n_kf += 1
out.append(t[i:])
t = "".join(out)

if rng:
    a, b = rng
    t = re.sub(r"(\n\t+GlobalStart = )-?\d+", lambda m: m.group(1) + str(a), t)
    t = re.sub(r"(\n\t+GlobalEnd = )-?\d+", lambda m: m.group(1) + str(b), t)
    t = re.sub(r"(GlobalIn = Input \{ Value = )-?\d+", lambda m: m.group(1) + str(a), t)
    t = re.sub(r"(GlobalOut = Input \{ Value = )-?\d+", lambda m: m.group(1) + str(b), t)

assert t.count("{") == t.count("}")
open(dst, "w", encoding="utf-8", newline="\n").write(t)
print(dst, "expressions", n_expr, "keyframe blocks", n_kf)
