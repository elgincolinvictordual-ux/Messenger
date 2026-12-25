#!/usr/bin/env python3
"""Turns a HushMessenger checkout into VixMessenger. Run from the repo root; safe to run twice."""
import base64, io, pathlib, re, datetime
from PIL import Image, ImageDraw
root = pathlib.Path('.')

# ===== YOUR TEXT for the top of the Source and licenses page =====
# Type between the three quotes. You can use several lines.
MY_TEXT = """
"""
# =================================================================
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
                 f"Changed {datetime.date.today()}: new name, logo and settings colors.\n\n"
                 + (MY_TEXT.strip() + "\n\n" if MY_TEXT.strip() else "") + t)

# No Morphe or patcher wording outside the licenses page
WORDS = [('Pick patches in Morphe Manager and patch Messenger again', 'Rebuild Messenger with the features you want'),
    ('Pick it in Morphe Manager and patch Messenger again', 'Add it in the installer and rebuild Messenger'),
    ('Updating the patch source alone', 'Updating alone'), ('Morphe Manager', 'the installer'),
    ('Patch controls', 'Vix settings'), ('patch bundle', 'build'), ('patch source', 'source'),
    ('This was patched from', 'This was built from'), ('the build it was patched from', 'the build it was made from'),
    ('patched from', 'built from'), ('Patched from', 'Built from'), ('patch isn', 'feature isn'),
    ('patches aren', 'features aren'), ('match your patches', 'match your features'), ('using these patches', 'using this'),
    ('is patched in', 'is included'), ('patch an APKMirror', 'use an APKMirror'), ('patch in Open', 'include Open'),
    (', or patch ', ', or rebuild '), ('Patch %2$d', 'Rebuild with %2$d')]
def words(m):
    s = m.group(0)
    if ' ' in s and 'github.com' not in s:
        for old, new in WORDS: s = s.replace(old, new)
    return s
for base in (E, root/'patches/src/main'):
    for f in [*base.rglob('*.java'), *base.rglob('*.kt')]:
        t = f.read_text(); n = STR.sub(words, t)
        if n != t: f.write_text(n)

# Delete the credit lines, Report a problem and Support from the main settings page
a = E/'SettingsActivity.java'; t = a.read_text()
if 'Vix build 2' not in (E/'SettingsText.java').read_text():
    for pattern in (
        r'\n[ \t]*homeCard\(rightToLeft, 22\)\.addView\((?:findable\()?(?:explained\()?CategoryRows\.row\(ui, "report_problem".*?LayoutParams\(-1, -2\)\);',
        r'\n[ \t]*homeCard\(rightToLeft, 22\)\.addView\((?:findable\()?CategoryRows\.row\(ui, "support".*?LayoutParams\(-1, -2\)\);',
        r'\n[ \t]*TextView credits = .*?ui\.add\(homeBottom, independent, 12\);'):
        t, count = re.subn(pattern, '', t, flags=re.S)
        assert count == 1, pattern
    # Report a problem was the first card, so the view card now goes back to the top
    t, count = re.subn(r'(indexOfChild\(drawerSearchLink\) \+ 1 : )1;', r'\g<1>0;', t)
    assert count == 1, 'view card position'
    a.write_text(t)
    x = E/'SettingsText.java'; t = x.read_text()
    t, count = re.subn(r'(Some changes apply after [^"\n]*?Restart Messenger\.)', r'\1 Vix build 2.', t)
    assert count >= 1, 'footer marker'
    x.write_text(t)

# The source button shows a message instead of opening a web page
s = E/'LicenseSheet.java'; t = s.read_text()
message = 'Ask Vix for a free copy of the source code.'
if message not in t:
    t, count = re.subn(r'page\.openPage\(SOURCE_PAGE\)',
        lambda m: f'android.widget.Toast.makeText(clicked.getContext(), "{message}", android.widget.Toast.LENGTH_LONG).show()', t)
    assert count == 1, 'source button'
    s.write_text(t)
