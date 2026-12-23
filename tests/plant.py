"""Throwaway: plant one of the eight faults of claude/check-diet-outcome.md, rebuild, and run the quick tier: it must fail, for the named reason."""
import os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = 'data/WarMapper battle data/csv/'
SN, RW = D + 'Sources and notes/', D + 'Revolutionary War/'
F = {
 'number-tie': ('greene-sc-1781', SN + 'Chapter view lines.csv', 'four days at the Pee Dee for boats.",GS-GR-02,', 'four days at the Pee Dee for boats.",GS-GR-01,', r'tied to GS-GR-01, not GS-GR-02'),
 'guilford-pace': ('guilford-courthouse', SN + 'Chapter display.csv', '{""from"": ""1781-03-15T12:44"", ""rate"": 4.5}', '{""from"": ""1781-03-15T12:44"", ""rate"": 2.4}', r'runs at 2\.4|the page takes|px/s'),
 'standard-page': ('none', RW + 'Events.csv', ',Crossing the Delaware,', ',Crossing of the Delaware,', r'trenton'),
 'ship-on-land': ('none', RW + 'Positions.csv', '"Newport harbour, R.I.",point,41.48,-71.33,', '"Newport harbour, R.I.",point,40.2,-74.5,', r'(?i)naval|on land|GL-FR-S'),
 'box-overlap': ('cowpens', 'app/core.css', '.vwbox{position:absolute;left:max(10px,env(safe-area-inset-left,0px));', '.vwbox{position:absolute;left:560px;', r'lie on each other|under the box'),
 'tarleton': ('cowpens', SN + 'Chapter display.csv', '""to"": ""1781-01-17T06:48"", ""seconds"": 3,', '""to"": ""1781-01-17T06:48"", ""seconds"": 8,', r'the approach takes'),
 'historian': ('cowpens', SN + 'Chapter view lines.csv', '**Morgan forms** three lines, with his cavalry in reserve.', '**Morgan forms** three lines, as Babits shows, with his cavalry in reserve.', r'Babits'),
 'quotation': ('cowpens', RW + 'Events.csv', 'They gave us the British halloo, boys', 'They gave us the British hallo, boys', r'quoted text|byte for byte'),
}
page, path, old, new, why = F[sys.argv[1]]; p = os.path.join(ROOT, path); s = open(p, encoding='utf-8', newline='').read()
assert s.count(old) == 1, '%d places' % s.count(old); open(p, 'w', encoding='utf-8', newline='').write(s.replace(old, new))
for c in (['tools/export_battles.py'], ['tools/build.py']):
    r = subprocess.run([sys.executable] + c, cwd=ROOT, capture_output=True, text=True); print(c, r.returncode, (r.stdout + r.stderr)[-300:])
subprocess.run('git status --short | grep -v pipeline | head -20', shell=True, cwd=ROOT)
r = subprocess.run([sys.executable, 'tests/run_quick.py', '--pages', page], cwd=ROOT, capture_output=True, text=True); print(r.stdout[-9000:], r.stderr[-1500:])
hit = [l.strip()[:300] for l in r.stdout.split('\n') if re.search(why, l) and ('FAIL' in l or l.startswith('    '))]
print('\nPLANTED %s: quick tier exit %d; the reason named: %s' % (sys.argv[1], r.returncode, hit[:4] or 'NOT NAMED'))
sys.exit(0 if r.returncode and hit else 1)
