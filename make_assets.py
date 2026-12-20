"""Готовит иконку и сведения о версии для exe. Вызывается из build_exe.bat."""
import os
import re

from PIL import Image, ImageDraw

here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, "pc_monitor.py"), encoding="utf-8").read()
version = re.search(r'^VERSION = "([\d.]+)"', src, re.M).group(1)
parts = ([int(x) for x in version.split(".")] + [0, 0, 0, 0])[:4]


def icon(size):
    s = size / 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((2 * s, 2 * s, 62 * s, 62 * s), 14 * s, fill=(43, 95, 217))
    pts = [(9, 36), (21, 36), (28, 18), (37, 48), (44, 31), (55, 31)]
    d.line([(x * s, y * s) for x, y in pts], fill="white", width=max(2, round(5 * s)), joint="curve")
    return img


big = icon(256)
big.save(os.path.join(here, "pcmonitor.ico"), sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

ver = f"{parts[0]}, {parts[1]}, {parts[2]}, {parts[3]}"
text = f"""VSVersionInfo(
  ffi=FixedFileInfo(filevers=({ver}), prodvers=({ver}), mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[
    StringFileInfo([StringTable('040904B0', [
      StringStruct('CompanyName', 'Den4ik2442'),
      StringStruct('FileDescription', 'PC Monitor'),
      StringStruct('FileVersion', '{version}'),
      StringStruct('InternalName', 'PCMonitor'),
      StringStruct('OriginalFilename', 'PCMonitor.exe'),
      StringStruct('ProductName', 'PC Monitor'),
      StringStruct('ProductVersion', '{version}')])]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])
  ]
)
"""
open(os.path.join(here, "version_info.txt"), "w", encoding="utf-8").write(text)
print("assets ok, version", version)
