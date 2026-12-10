"""Adds an "In short" block at the top of the local section on the 4 main service pages and the 20 make pages.

A few plain lines with the facts a visitor (or an AI answer) needs first: what, price, extra charges, hours, phone.
Nothing new is stated here: every line repeats what the same page already says below.
  - Service pages: the lines are written by hand in SERVICES. When a price or an hour changes on the page, change it here too.
  - Make pages: the price line is read from the page's own "What it costs" paragraph, so it cannot drift from it.
Rerun is safe: an existing block (data-short="1") is replaced.
    python3 -I tools/in_short.py
The guide-style pages (car-key-replacement, key-fob-replacement, push-to-start-smart-key, broken-key-extraction,
erase-lost-key, guides) already open with "Quick answer" and are not touched. Spanish pages are not touched.
"""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHONE = '<a href="tel:7702703333">(770) 270-3333</a>'

SERVICES = {
    'all-keys-lost': [
        ('What', 'a new key made from the car itself when no working key is left, usually within an hour on site. No tow, no dealer.'),
        ('Price', 'from $190 for Toyota, Honda, Ford, GM, Hyundai, Kia, Nissan, Jeep and most other makes. Subaru and European makes are quoted by model.'),
        ('Also', 'erasing the lost keys from the car’s memory is free with a new key from us. A second key in the same visit is 50% off.'),
        ('Distance', 'prices as listed up to 25 miles from Cumming; 25 to 40 miles adds $50.'),
        ('When', '24/7. Nights (9 pm to 7 am), Sundays and holidays add $50.'),
        ('Call or text', PHONE + '. You get the price before we drive out.'),
    ],
    'spare-key': [
        ('What', 'a second key cut and programmed at your car while one key still works.'),
        ('Price', 'key with chip from $140, key with remote or flip key from $150, push-to-start smart key from $180 (2020 and newer from $200), plain metal key from $75. European makes are quoted by model.'),
        ('Also', 'a second new key for the same car in the same visit is 50% off.'),
        ('Distance', 'prices as listed up to 25 miles from Cumming; 25 to 40 miles adds $50.'),
        ('When', 'Monday to Saturday.'),
        ('Call or text', PHONE + '. You get the price before we drive out.'),
    ],
    'car-lockout': [
        ('What', 'we open the locked car with lockout tools made for cars, with no damage.'),
        ('Price', 'flat $75 in Cumming and Forsyth County, $100 up to 25 miles, $125 up to 40 miles. That is the whole price.'),
        ('Nights', '9 pm to 7 am, Sundays and holidays: +$50, charged once.'),
        ('Child or pet locked inside', 'free. If they are in danger, call 911 first.'),
        ('When', '24/7.'),
        ('Call', PHONE + '. Calling is faster than a text for a lockout.'),
    ],
    'key-programming': [
        ('What', 'we cut and program a key or fob you already bought, at your car.'),
        ('Price', 'key or fob from $99, push-to-start smart key $129, remote without a key blade from $89.'),
        ('Before you buy', 'send the part number or a photo and we check that the key fits your car. If a part can’t be programmed, it is $75 for the trip and check.'),
        ('Distance', 'coming to you is included in Cumming and up to 25 miles.'),
        ('When', 'Monday to Saturday.'),
        ('Call or text', PHONE + '.'),
    ],
}


def block(rows):
    return ('<div class="local-notes" data-short="1" style="margin-bottom:34px"><h2>In short</h2><ul class="price-list">' +
            ''.join('<li><b>%s:</b> %s</li>' % (a, b) for a, b in rows) + '</ul></div>\n        ')


def make_rows(s, slug):
    name = re.search(r'<h2>What we do for your (.*?)</h2>', s).group(1)
    name = re.sub(r' or ', ' and ', name)
    m = re.search(r'What it costs</h3>\s*<p[^>]*>(.*?)</p>', s, re.S)
    if not m:
        raise SystemExit('no price paragraph on ' + slug)
    price = re.sub(r'<[^>]+>', '', m.group(1))
    price = price.split('Nights, Sundays')[0].strip()
    price = re.sub(r'^Typical starting prices for [^:]+: ', '', price)
    return [
        ('What', '%s keys made and programmed at your car in Cumming and across North Atlanta, with no tow.' % name),
        ('Price', price),
        ('Nights', '9 pm to 7 am, Sundays and holidays add $50. Every price includes coming to you.'),
        ('When', 'lockouts and all keys lost 24/7; spare keys and programming Monday to Saturday.'),
        ('Call or text', PHONE + ' with the year and model. You get the price before we drive out.'),
    ]


def main():
    makes = sorted(d for d in os.listdir(ROOT) if d.endswith('-key-replacement') and d != 'car-key-replacement')
    changed = []
    for slug in list(SERVICES) + makes:
        p = os.path.join(ROOT, slug, 'index.html')
        old = open(p, encoding='utf-8').read()
        s = re.sub(r'<div class="local-notes" data-short="1"[^>]*>.*?</ul></div>\n\s*', '', old, flags=re.S)
        rows = SERVICES.get(slug) or make_rows(s, slug)
        m = re.search(r'(<section class="local" id="local">\s*<div class="wrap local-grid">\s*<div>\s*)(<h2>)', s)
        if not m:
            raise SystemExit('no local section start on ' + slug)
        s = s[:m.start(2)] + block(rows) + s[m.start(2):]
        if s != old:
            open(p, 'w', encoding='utf-8').write(s)
            changed.append(slug)
    print('in short: %d pages; changed: %s' % (len(SERVICES) + len(makes), ', '.join(changed) or 'none'))


main()
