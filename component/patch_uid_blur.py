"""Blur the game UID at the bottom-left of a gameplay clip (FT1.mp4 / Footage2.mp4 on V1).

Adds UID_BlurMask (rectangle over "UID:xxxxxxxxx", x 38-152 / y 1053-1073 of 1920x1080) and
UID_Blur between MediaIn1 and MediaOut1 of an exported clip comp.

usage: python -I patch_uid_blur.py <exported comp> <out.comp>
"""
import sys

t = open(sys.argv[1], encoding="utf-8").read()
assert "UID_Blur" not in t, "already patched"
nodes = (
    "\t\tUID_BlurMask = RectangleMask {\n\t\t\tNameSet = true,\n\t\t\tInputs = {\n"
    "\t\t\t\tFilter = Input { Value = FuID { \"Fast Gaussian\" }, },\n"
    "\t\t\t\tMaskWidth = Input { Value = 1920, },\n\t\t\t\tMaskHeight = Input { Value = 1080, },\n"
    "\t\t\t\tPixelAspect = Input { Value = { 1, 1 }, },\n"
    "\t\t\t\tUseFrameFormatSettings = Input { Value = 1, },\n"
    "\t\t\t\tClippingMode = Input { Value = FuID { \"None\" }, },\n"
    "\t\t\t\tSoftEdge = Input { Value = 0.004, },\n"
    "\t\t\t\tCenter = Input { Value = { 0.055, 0.022 }, },\n"
    "\t\t\t\tWidth = Input { Value = 0.12, },\n\t\t\t\tHeight = Input { Value = 0.055, },\n"
    "\t\t\t\tCornerRadius = Input { Value = 0.3, },\n\t\t\t},\n"
    "\t\t\tViewInfo = OperatorInfo { Pos = { 110, -33 } },\n\t\t},\n"
    "\t\tUID_Blur = Blur {\n\t\t\tNameSet = true,\n\t\t\tInputs = {\n"
    "\t\t\t\tXBlurSize = Input { Value = 80, },\n"
    "\t\t\t\tInput = Input { SourceOp = \"MediaIn1\", Source = \"Output\", },\n"
    "\t\t\t\tEffectMask = Input { SourceOp = \"UID_BlurMask\", Source = \"Mask\", },\n\t\t\t},\n"
    "\t\t\tViewInfo = OperatorInfo { Pos = { 110, 0 } },\n\t\t},\n"
)
a = t.index("\t\tMediaOut1 = Saver {")
b = t.index('SourceOp = "MediaIn1"', a)
t = t[:b] + 'SourceOp = "UID_Blur"' + t[b + len('SourceOp = "MediaIn1"'):]
i = t.index("\n\tTools = {") + len("\n\tTools = {\n")
t = t[:i] + nodes + t[i:]
open(sys.argv[2], "w", encoding="utf-8", newline="\n").write(t)
print("ok")
