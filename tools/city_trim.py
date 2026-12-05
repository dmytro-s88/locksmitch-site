"""Trims the text shared with the home page on the 24 city pages, 3 county pages and Lake Lanier (2026-12-05).

Why: the same service paragraphs and the same 11 general FAQ answers stood on every city page, so city pages were
0.53 similar to each other (LocksMitch-bot/docs/competitors/similarity.py). After this script: 0.37.

What it does, on each page:
  - FAQ: keeps the page's own questions (lockout price, drive time, the two local ones, the "lost all keys in <city>"
    one above the heading) and replaces the general ones with a link to /faq/, where all of them are answered.
  - "What we do": drops the long paragraph in each of the 4 service cards; the title, the "when" line and the link
    to the service page stay.
Brand pages, service pages and the home page are not touched. Rerun is safe.
    python3 -I tools/city_trim.py
"""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = ['cumming', 'sugarhill', 'alpharetta', 'milton', 'johnscreek', 'buford', 'suwanee', 'duluth', 'roswell',
         'dawsonville', 'gainesville', 'flowerybranch', 'dunwoody', 'lawrenceville', 'canton', 'peachtreecorners',
         'sandysprings', 'norcross', 'doraville', 'braselton', 'woodstock', 'smyrna', 'marietta', 'kennesaw',
         'forsyth-county', 'gwinnett-county', 'north-fulton', 'lake-lanier']
GENERAL = ('Is it cheaper than the dealership?', 'Can you make a key if I’ve lost every one?',
           'Do you work on push-to-start and smart keys?', 'Do I need to tow my car to you?', 'Can this damage my car?',
           'Is there a warranty?', 'What are your hours?', 'How can I pay?', 'Can I text instead of calling?',
           'Is there a discount on a second key?', 'How do I get the $15 discount?')
MORE = ('\n        <p class="also" data-faq-more="1">Warranty, payment, hours and discounts: '
        '<a href="/faq/">all questions&nbsp;→</a></p>')


def trim(s):
    faq = cards = 0
    m = re.search(r'(<h2 class="col-h">Common questions</h2>)(.*?)(\n\s*</div>)', s, re.S)
    if m:
        body = re.sub(r'\s*<p class="also" data-faq-more="1">.*?</p>', '', m.group(2), flags=re.S)
        items = re.findall(r'\s*<details[^>]*>\s*<summary>(.*?)</summary>.*?</details>', body, re.S)
        keep = []
        for d in re.finditer(r'\s*<details[^>]*>\s*<summary>(.*?)</summary>.*?</details>', body, re.S):
            if d.group(1).strip() in GENERAL:
                faq += 1
            else:
                keep.append(d.group(0))
        assert len(items) == len(keep) + faq
        s = s[:m.start(2)] + ''.join(keep) + MORE + s[m.end(2):]
    i = s.index('<section id="services">')
    j = s.index('<div class="brands" id="brands">')
    blk, cards = re.subn(r'\s*<p class="what">.*?</p>', '', s[i:j], flags=re.S)
    return s[:i] + blk + s[j:], faq, cards


def main():
    for p in PAGES:
        f = os.path.join(ROOT, p, 'index.html')
        s = open(f, encoding='utf-8').read()
        t, faq, cards = trim(s)
        if t != s:
            open(f, 'w', encoding='utf-8').write(t)
        print('%-18s general questions removed: %2d, card paragraphs removed: %d' % (p, faq, cards))


if __name__ == '__main__':
    main()
