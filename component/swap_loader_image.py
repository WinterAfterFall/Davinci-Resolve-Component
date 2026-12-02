r"""swap_loader_image.py <in.comp> <out.comp> <old file regex> <new full path, / or \ separators>

Every top-level Loader whose Filename contains <old> is pointed at <new>, and a disabled copy that
still reads the old file is kept beside it (<name>_Old) so nothing is deleted (house rule).
"""
import re
import sys

src, dst, old, new = sys.argv[1:5]
new = "\\\\".join(p for p in re.split(r"[\/]+", new) if p)   # comp files write each path backslash as \
s = open(src, encoding="utf-8").read()
out, i, n = [], 0, 0
for m in re.finditer(r"^\t\t(\w+) = Loader \{", s, re.M):
    if m.start() < i:
        continue
    d, j = 0, s.index("{", m.start())
    while True:
        d += {"{": 1, "}": -1}.get(s[j], 0)
        j += 1
        if d == 0:
            break
    blk = s[m.start():j]
    fm = re.search(r'Filename = "([^"]*)"', blk)
    if not fm or not re.search(old, fm.group(1)):
        continue
    name = m.group(1)
    oldblk = blk.replace(f"{name} = Loader {{", f"{name}_Old = Loader {{\n\t\t\tPassThrough = true,", 1)
    oldblk = re.sub(r"Pos = \{ (-?[\d.]+), (-?[\d.]+) \}",
                    lambda p: "Pos = { %s, %s }" % (p.group(1), float(p.group(2)) + 33), oldblk, count=1)
    newblk = blk.replace(fm.group(0), f'Filename = "{new}"', 1)
    out.append(s[i:m.start()])
    out.append(newblk + ",\n" + oldblk)
    i = j
    n += 1
out.append(s[i:])
s = "".join(out)
assert s.count("{") == s.count("}")
open(dst, "w", encoding="utf-8", newline="\n").write(s)
print(dst, "swapped", n)
