"""Adds a "ZIP codes" row to the facts list on the 24 city pages.

Source, checked 2026-12-09: the USPS city of each standard ZIP (zip-codes.com state table for Georgia; P.O. box
and single-building ZIPs left out). Six cities have no USPS city name of their own, so their ZIPs come from the
city itself or two independent lists: Johns Creek, Milton, Dunwoody, Sandy Springs, Doraville, Sugar Hill.
Rerun is safe: an existing row is replaced.
    python3 -I tools/city_zips.py
"""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ZIPS = {
    'cumming': ['30028', '30040', '30041'],
    'sugarhill': ['30518'],
    'alpharetta': ['30004', '30005', '30009', '30022'],
    'milton': ['30004', '30009'],
    'johnscreek': ['30005', '30022', '30024', '30097'],
    'buford': ['30518', '30519'],
    'suwanee': ['30024'],
    'duluth': ['30096', '30097'],
    'roswell': ['30075', '30076'],
    'dawsonville': ['30534'],
    'gainesville': ['30501', '30504', '30506', '30507'],
    'flowerybranch': ['30542'],
    'dunwoody': ['30338', '30346', '30360'],
    'lawrenceville': ['30043', '30044', '30045', '30046'],
    'canton': ['30114', '30115'],
    'peachtreecorners': ['30092'],
    'sandysprings': ['30319', '30327', '30328', '30342', '30350'],
    'norcross': ['30071', '30093'],
    'doraville': ['30340', '30360'],
    'braselton': ['30517'],
    'woodstock': ['30188', '30189'],
    'smyrna': ['30080', '30082'],
    'marietta': ['30008', '30060', '30062', '30064', '30066', '30067', '30068'],
    'kennesaw': ['30144', '30152'],
}


def row(z):
    if len(z) == 1:
        return '<li data-zip="1"><b>ZIP code:</b> ' + z[0] + '.</li>'
    return '<li data-zip="1"><b>ZIP codes:</b> ' + ', '.join(z[:-1]) + ' and ' + z[-1] + '.</li>'


def main():
    for slug, z in ZIPS.items():
        p = os.path.join(ROOT, slug, 'index.html')
        s = open(p, encoding='utf-8').read()
        s = re.sub(r'<li data-zip="1">.*?</li>', '', s)
        m = re.search(r'<div id="local-facts" class="local-facts">.*?</ul></div>', s, re.S)
        if not m:
            raise SystemExit('no local-facts in ' + slug)
        block = m.group(0)
        roads = re.search(r'<li><b>Main roads we use:</b>.*?</li>', block)
        at = roads.end() if roads else block.rindex('</ul>')
        block = block[:at] + row(z) + block[at:]
        s = s[:m.start()] + block + s[m.end():]
        open(p, 'w', encoding='utf-8').write(s)
        print(slug, ' '.join(z), '' if roads else '(end of list)')


main()
