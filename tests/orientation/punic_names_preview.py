"""A preview of the Punic Wars names index page (30 Nov 2026, Session 3), for Morgan's review before the course folder exists: the page
tools/build.py names_index() writes for a course, from the Gazetteer and Name forms rows as they stand. Writes
tests/orientation/punic-names-preview/names.html and names.csv. Run: python3 tests/orientation/punic_names_preview.py"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
import export_battles as E
import build

W = E.load()
html, csv = build.names_index(W['Gazetteer'], W['Name forms'], 'The Punic Wars: places, ancient and modern (preview)', home='../../../')
out = os.path.join(ROOT, 'tests', 'orientation', 'punic-names-preview'); os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'names.html'), 'w', encoding='utf-8').write(html)
open(os.path.join(out, 'names.csv'), 'w', encoding='utf-8').write(csv)
print('wrote %s (%d places)' % (os.path.join(out, 'names.html'), len(W['Gazetteer'])))
