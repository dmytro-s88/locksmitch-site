"""Adds a "Guides" list to the side column of the service pages and every make page.

Rerun is safe: an existing list is replaced, and a page is written only when its list changed.
    python3 -I tools/related_guides.py
"""
import glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUIDES = {
    'lost-all-car-keys': 'Lost all your car keys?',
    'dealer-vs-locksmith-car-key': 'Dealer or locksmith?',
    'bought-car-key-online': 'Bought a key online?',
    'key-fob-not-working': 'Key fob not working?',
    'keys-locked-in-car': 'Keys locked in the car?',
    'smart-key-not-detected': '“Key not detected”?',
    'key-fob-programming-cost': 'Key fob programming cost',
    'locksmith-make-key-without-original': 'Key without the original?',
    'where-to-copy-car-key': 'Where to copy a car key',
    'program-key-fob-yourself': 'Program a key fob yourself?',
    'how-long-to-make-car-key': 'How long does a car key take?',
    'only-one-car-key': 'Only one car key?',
    'car-key-broke': 'Car key broke?',
    'bmw-key-systems': 'Which BMW key system?',
    'key-fob-battery-replacement': 'Change a key fob battery',
    'start-car-with-dead-key-fob': 'Dead key fob: unlock and start',
    'key-stuck-in-ignition': 'Key stuck in the ignition?',
    'key-wont-turn-in-ignition': 'Key won\u2019t turn?',
    'transponder-key': 'What is a transponder key?',
    'car-key-replacement-cost': 'Car key replacement cost',
    'does-insurance-cover-lost-car-keys': 'Does insurance cover lost keys?',
    'car-keys-stolen': 'Car keys stolen?',
    'locksmith-scams': 'How to spot a locksmith scam',
    'key-fob-got-wet': 'Key fob got wet?',
    'lost-car-keys-lake-lanier': 'Lost keys at Lake Lanier?',
}
SERVICES = {
    'car-key-replacement': ['lost-all-car-keys', 'car-key-replacement-cost', 'where-to-copy-car-key', 'only-one-car-key', 'how-long-to-make-car-key', 'dealer-vs-locksmith-car-key', 'bought-car-key-online'],
    'all-keys-lost': ['lost-all-car-keys', 'locksmith-make-key-without-original', 'does-insurance-cover-lost-car-keys', 'car-keys-stolen', 'how-long-to-make-car-key', 'car-key-broke', 'dealer-vs-locksmith-car-key'],
    'spare-key': ['only-one-car-key', 'where-to-copy-car-key', 'bought-car-key-online', 'dealer-vs-locksmith-car-key', 'key-fob-not-working'],
    'car-lockout': ['keys-locked-in-car', 'start-car-with-dead-key-fob', 'smart-key-not-detected', 'key-fob-not-working', 'locksmith-scams'],
    'key-programming': ['key-fob-programming-cost', 'program-key-fob-yourself', 'bought-car-key-online', 'transponder-key', 'key-fob-battery-replacement', 'key-fob-not-working'],
}
MAKE_GUIDES = ['lost-all-car-keys', 'dealer-vs-locksmith-car-key', 'key-fob-not-working']
MAKE_OVERRIDES = {'bmw-key-replacement': ['bmw-key-systems', 'lost-all-car-keys', 'dealer-vs-locksmith-car-key', 'key-fob-not-working']}


def block(slugs):
    items = ''.join('<li><a href="/guides/%s/">%s</a></li>' % (g, GUIDES[g]) for g in slugs)
    return '<h3 style="margin-top:20px" data-guides="1">Guides</h3>\n        <ul style="grid-template-columns:1fr">' + items + '</ul>\n        '


def main():
    pages = {os.path.join(ROOT, k, 'index.html'): v for k, v in SERVICES.items()}
    for p in glob.glob(os.path.join(ROOT, '*-key-replacement', 'index.html')):
        pages.setdefault(p, MAKE_OVERRIDES.get(os.path.basename(os.path.dirname(p)), MAKE_GUIDES))   # car-key-replacement is a service page, listed above
    n = 0
    for p, slugs in pages.items():
        s = before = open(p, encoding='utf-8').read()
        s = re.sub(r'<h3 style="margin-top:20px" data-guides="1">Guides</h3>\n\s*<ul[^>]*>.*?</ul>\n\s*', '', s, flags=re.S)
        m = re.search(r'<aside class="nearby[^"]*">.*?</aside>', s, re.S)
        if not m:
            raise SystemExit('no aside in ' + p)
        aside = m.group(0)
        anchor = '<p style="margin-top:14px"><a href="/#area"'
        if anchor in aside:
            new = aside.replace(anchor, block(slugs) + anchor, 1)
        else:
            new = aside.replace('</aside>', block(slugs) + '</aside>', 1)
        s = s[:m.start()] + new + s[m.end():]
        if s != before:
            open(p, 'w', encoding='utf-8').write(s)
            n += 1
    print('pages changed:', n, 'of', len(pages))


main()
