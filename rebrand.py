#!/usr/bin/env python3
"""Turns a HushMessenger checkout into VixMessenger. Run from the repo root; safe to run twice."""
import base64, io, pathlib, re, datetime
from PIL import Image, ImageDraw
root = pathlib.Path('.')
E = root/'extensions/messenger/src/main/java/app/hushmessenger/extension'
STR = re.compile(r'"(?:\\.|[^"\\\n])*"')
def name(m):
    s = m.group(0)
    return s if 'github.com' in s else s.replace('HushMessenger', 'VixMessenger')
for base in (E, root/'patches/src/main'):
    for f in [*base.rglob('*.java'), *base.rglob('*.kt')]:
        t = f.read_text(); n = STR.sub(name, t)
        if n != t: f.write_text(n)
g = root/'patches/build.gradle.kts'
g.write_text(g.read_text().replace('name = "HushMessenger"', 'name = "VixMessenger"'))

# Violet theme
ui = E/'SettingsUi.java'; t = ui.read_text()
for old, new in {'0xfff2f2f7':'0xfff5f2ff', '0xff000000;':'0xff0f0a1a;', '0xff1c1c1e':'0xff1d1530',
                 '0xff38383a':'0xff372a55', '0xff0064e0':'0xff6a3fd0', '0xff4599ff':'0xffb197fc',
                 '0xff0866ff':'0xff7048e8', '0xff2e9e4c':'0xff845ef7', '0xffe7f3ff':'0xffede7ff',
                 '0xff0f1c2e':'0xff1a1233', '0xffcfe3fb':'0xffd9ceff', '0xff1d3350':'0xff33245c'}.items():
    t = t.replace(old, new)
ui.write_text(t)

# New "V" logo
im = Image.new('RGBA', (256, 256)); d = ImageDraw.Draw(im)
d.rounded_rectangle((0, 0, 255, 255), 64, fill='#7048e8')
d.line([(64, 68), (128, 188), (192, 68)], fill='white', width=30, joint='curve')
b = io.BytesIO(); im.save(b, 'PNG'); s = base64.b64encode(b.getvalue()).decode()
lines = ',\n'.join(f'        "{s[i:i+100]}"' for i in range(0, len(s), 100))
logo = E/'SettingsLogo.java'
logo.write_text(re.sub(r'(String\[\] PNG = \{\n).*?(\n\s*\};)', lambda m: m[1]+lines+m[2], logo.read_text(), flags=re.S))

# About page: say it is a modified version, keep every original notice below
n = root/'NOTICE'; t = n.read_text()
if not t.startswith('VixMessenger'):
    n.write_text(f"VixMessenger\n============\n\nA modified version of HushMessenger by SysAdminDoc, under GPL-3.0.\n"
                 f"Changed {datetime.date.today()}: new name, logo and settings colors.\n\n" + t)
