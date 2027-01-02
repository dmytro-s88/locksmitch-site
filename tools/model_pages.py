"""One page per car model, built only from our own jobs: /<make>-key-replacement/<model>/.

A model gets a page when tools/jobs.json has at least two real jobs for it. The list is titled "Recent <model> jobs" (Dima, 2026-12-09: it must not read as if these were the only jobs
ever done on the model; no "so far", no job count). The job list on the page is read from
tools/jobs.json (rows) and tools/job_pages.json (photo, result, link), so a new job of that model shows up on the next run.
The texts below ("showed", "faq") are written by hand from those jobs: nothing about a year or a key type that we did not
do ourselves. When a new job changes the picture, edit the text here.

Run from the site root after tools/job_pages.py (rerun is safe):
    python3 -I tools/model_pages.py
then tools/sitemap_lastmod.py. The script also:
  - adds the pages to sitemap.xml and to the "## Car makes" section of llms.txt;
  - puts a "Model pages" line under the model list on the make page (data-models="1").
Job pages link here through "model_page" in tools/job_pages.json (written by tools/job_pages.py).

Template: guides/keys-locked-in-car/index.html, the same one the job pages use.
The repo is public: no customer names, addresses, phones, prices paid or lead numbers.
"""
import datetime, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, 'guides', 'keys-locked-in-car', 'index.html')
SITE = 'https://locksmitch.com'
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
STYLE = ('<style>.job-cards{list-style:none;padding:0;margin:0 0 26px;display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:16px}'
         '.job-cards a{display:block;text-decoration:none;color:inherit;border:1px solid var(--line);border-radius:14px;overflow:hidden;height:100%}'
         '.job-cards img{display:block;width:100%;height:auto;aspect-ratio:4/5;object-fit:cover}.job-cards b{display:block;padding:12px 14px 4px}'
         '.job-cards span{display:block;padding:0 14px 14px;color:var(--muted);font-size:15px;line-height:1.45}'
         '.model-jobs{margin:0 0 26px;padding-left:20px}.model-jobs li{margin:0 0 6px}</style>')

MODELS = [
    {
        'make': 'Ford', 'make_slug': 'ford-key-replacement', 'model': 'F-150', 'slug': 'f-150', 'match': 'Ford F-150', 'thing': 'truck',
        'svc': 'all-keys-lost',
        'l2': 'Lost keys and spare keys, made at the truck.',
        'desc': 'Ford F-150 keys made at the truck around Cumming and North Atlanta: all keys lost and spare keys, from our own F-150 jobs.',
        'lede': 'Lost every key to your F-150, or down to the last one? I come to the truck, cut the key and program it there. No tow, no dealer.',
        'showed': [
            ('No key left is not a problem.', 'On the 2010 and on the 2020 there was no key to copy. I read the door lock to get the cuts, cut the new keys at the truck and programmed them.'),
            ('Two keys, not one.', 'When every key is lost, these trucks want two keys programmed in the same session before the engine starts. Both trucks left with two working keys.'),
            ('The key changes with the year.', 'The 2010 uses a plain key with a chip. The 2019 and the 2020 use a flip key with remote buttons. None of the three had a Start button.'),
            ('A spare is the short job.', 'The 2019 already had a working key, so the new flip key was cut and programmed in the driveway and tested on the start and the remote.'),
        ],
        'price': 'F-150 keys follow our Ford prices: a key with a chip from $140, a flip key with remote from $150, a push-to-start smart key from $180. All keys lost adds $50 to $250. '
                 'A second key for the same truck in the same visit is 50% off. Ford 2021 and newer is confirmed per truck before I quote. Nights, Sundays and holidays add $50. Every price includes coming to you.',
        'faq': [
            ('Can you make an F-150 key if I lost every key?', 'Yes. I did it on a 2010 F-150 in Cumming and on a 2020 F-150 in Marietta. The door lock is read at the truck, the keys are cut and programmed there, and the truck is not towed anywhere.'),
            ('Why do I get two keys when all keys are lost?', 'With no working key left, these Ford trucks need two keys programmed in the same session before the engine starts. That is why both all-keys-lost jobs above ended with two keys.'),
            ('How do I know which key my F-150 has?', 'Tell me the year and whether the truck starts with a key in the ignition or with a Start button. A photo of the old key works too. I check the right key before I drive out.'),
        ],
    },
    {
        'make': 'Toyota', 'make_slug': 'toyota-key-replacement', 'model': 'Camry', 'slug': 'camry', 'match': 'Toyota Camry', 'thing': 'car',
        'svc': 'all-keys-lost',
        'l2': 'Lost keys and broken keys, replaced at the car.',
        'desc': 'Toyota Camry keys made at the car around Cumming and North Atlanta: all keys lost and broken keys, from our own Camry jobs.',
        'lede': 'No key for your Camry, or a key that snapped? I come to the car, cut a new key and program it there. No tow, no dealer.',
        'showed': [
            ('No key at all.', 'One 2011 Camry had nothing to copy. Two new keys were made from scratch at the car, programmed and tested on start, lock and unlock.'),
            ('A key that snapped in half.', 'On the other 2011 Camry the key broke. I read the door lock to get the cuts, cut a new key on site and programmed it.'),
            ('A flip key instead of the old one.', 'Both cars came with a remote head key. The owners now have flip keys, like on newer Toyotas: the same lock, unlock and start, and the blade folds away.'),
            ('Both were 2011 cars.', 'Both of these Camrys start with a key in the ignition. For another year, or a Camry with a Start button, send the year and I check the key before I come.'),
        ],
        'price': 'Camry keys follow our Toyota prices: a key with a chip from $140, a flip key with remote from $150, a push-to-start smart key from $200. All keys lost adds $50 to $150. '
                 'A second key for the same car in the same visit is 50% off. Nights, Sundays and holidays add $50. Every price includes coming to you.',
        'faq': [
            ('Can you make a Camry key with no key to copy?', 'Yes. On a 2011 Camry in Cumming with no key left, two new flip keys were made from scratch at the car and programmed there. No tow.'),
            ('My Camry key broke. Do I need the dealer?', 'No. On a 2011 Camry in Cumming the key snapped in half. I read the door lock, cut a new flip key on site and programmed it to the car.'),
            ('Can I get a flip key instead of my old Camry key?', 'On both 2011 Camrys the old remote head key was replaced with a flip key that locks, unlocks and starts the car. For other years, send the year and I check first.'),
        ],
    },
    {
        'make': 'Kia', 'make_slug': 'kia-key-replacement', 'model': 'Forte', 'slug': 'forte', 'match': 'Kia Forte', 'thing': 'car',
        'svc': 'all-keys-lost',
        'l2': 'Lost keys and spare smart keys, done at the car.',
        'desc': 'Kia Forte smart keys made at the car around Cumming and North Atlanta: all keys lost and spare keys, from our own Forte jobs.',
        'lede': 'Lost the only key to your Forte, or want a second smart key? I come to the car and program the new key there, day or night.',
        'showed': [
            ('A stolen key at night.', 'The only key to a 2020 Forte was stolen with a bag in Downtown Atlanta. I came that night, opened the door with an air wedge, quieted the alarm and programmed a new smart key in the parking lot.'),
            ('A second key at home.', 'The owner of a 2021 Forte in Cumming had one fob. I cut the emergency blade, programmed a second smart key and checked the door lock and the push-to-start.'),
            ('Both were push-to-start.', 'The 2020 and the 2021 both use a smart key with a Start button. An older Forte with a key that turns is a different key: send the year and I check.'),
            ('The part number matters.', 'Kia keys have to match the exact part number, not just the look. I check it by the VIN before I drive out. Do the same before you buy a key online.'),
        ],
        'price': 'Forte keys follow our Kia prices: a key with a chip from $140, a key with remote from $150, a push-to-start smart key from $180. All keys lost adds $50 to $100. '
                 '2022 and newer Kia models add $150 to $250 for the newer immobilizer. A second key for the same car in the same visit is 50% off. Nights, Sundays and holidays add $50. Every price includes coming to you.',
        'faq': [
            ('My only Forte key was stolen. Can the old key be blocked?', 'Usually yes. When the new key is programmed, the stolen one can usually be removed from the car’s memory, so it no longer starts the car. Ask about it when you call.'),
            ('Can you make a Forte smart key at night?', 'Yes. A 2020 Forte in Downtown Atlanta got its new smart key late at night, in the parking lot where it stood. Calls are answered 24/7; nights add $50.'),
            ('Can I buy a Forte key online and have it programmed?', 'You can, but check the part number by your VIN first: a key that looks the same may not match the car. Programming a key you bought starts at $99, or $129 for a push-to-start smart key.'),
        ],
    },
    {
        'make': 'Honda', 'make_slug': 'honda-key-replacement', 'model': 'Accord', 'slug': 'accord', 'match': 'Honda Accord', 'thing': 'car',
        'svc': 'all-keys-lost',
        'l2': 'Lost keys and spare keys, old Accords and new.',
        'desc': 'Honda Accord keys made at the car around Cumming and North Atlanta: all keys lost and spare smart keys, from our own Accord jobs.',
        'lede': 'Lost the only key to your Accord, or need a second one? I come to the car, cut and program the key there. No tow, no dealer.',
        'showed': [
            ('An old Accord with no key.', 'A 2003 Accord in Marietta had lost its only key. I cut new remote head keys, programmed the chip in each so the engine starts, and paired the buttons: lock, unlock, trunk and panic.'),
            ('A newer Accord, one more key.', 'A 2019 Accord on a dealer lot in Cumming needed a spare. I connected to the car, programmed a new smart key and tested the buttons and the push-to-start.'),
            ('Two different keys.', 'The 2003 starts with a key in the ignition; the key and the remote are one piece. The 2019 starts with a button and a smart key. Both were done at the car.'),
            ('A spare while one key works.', 'On the 2019 one key still worked, so the job was only programming one more key. That is the cheap moment to add a key.'),
        ],
        'price': 'Accord keys follow our Honda prices: a key with a chip from $140, a key with remote from $150, a push-to-start smart key from $180. All keys lost adds $50 to $150. '
                 'A second key for the same car in the same visit is 50% off. Nights, Sundays and holidays add $50. Every price includes coming to you.',
        'faq': [
            ('Can you make a key for an older Accord when every key is lost?', 'Yes. On a 2003 Accord in Marietta with no key left, new remote head keys were cut, the chips programmed and the remotes paired at the car, without a tow.'),
            ('Do you program smart keys for newer Accords?', 'Yes. A 2019 Accord in Cumming got a spare smart key programmed on site, with the buttons and the push-to-start tested before I left.'),
            ('Will the buttons on the new key work?', 'Yes. On the 2003 Accord the new keys lock, unlock, open the trunk and sound the panic alarm. On the 2019 the buttons and the push-to-start were tested with the new smart key.'),
        ],
    },
    {
        'make': 'Toyota', 'make_slug': 'toyota-key-replacement', 'model': 'Sienna', 'slug': 'sienna', 'match': 'Toyota Sienna', 'thing': 'car',
        'svc': 'spare-key',
        'l2': 'A second smart key, programmed at the car.',
        'desc': 'Toyota Sienna smart keys programmed at the car around Cumming and North Atlanta: spare keys with all the buttons, from our own Sienna jobs.',
        'lede': 'Only one smart key for your Sienna? I come to the car and program a second one there, with all the same buttons. No dealer visit.',
        'showed': [
            ('Both had only one key.', 'A 2022 and a 2025 Sienna Hybrid in Suwanee each had a single smart key. The owners wanted a second one before anything happened to the first.'),
            ('All the buttons work.', 'On both cars the new key has the same buttons as the original: locks, both sliding doors, liftgate and panic. I tested them and the push-button start before leaving.'),
            ('A genuine Toyota key when you want one.', 'The 2025 got a genuine Toyota (OEM) smart key, so both of its keys are the same.'),
            ('Both were second keys.', 'Both Siennas still had one working key. If every key is lost, send the year and I check the car first, then quote.'),
        ],
        'price': 'Sienna keys follow our Toyota prices: a key with a chip from $140, a key with remote from $150, a push-to-start smart key from $200. All keys lost adds $50 to $150. '
                 'A second key for the same car in the same visit is 50% off. Nights, Sundays and holidays add $50. Every price includes coming to you.',
        'faq': [
            ('Can you add a second smart key to a new Sienna without the dealer?', 'Yes. A 2025 Sienna Hybrid in Suwanee got a second genuine Toyota smart key at the car, and a 2022 Sienna Hybrid got a spare smart key the same way.'),
            ('Will the sliding door and liftgate buttons work on the new key?', 'Yes. On both Siennas the new key has the same buttons as the original: locks, both sliding doors, liftgate and panic. All of them were tested before I left.'),
            ('Can I get a genuine Toyota key for my Sienna?', 'Yes. The 2025 Sienna got a genuine Toyota (OEM) smart key. Say so when you call or text, and that is the key I price.'),
        ],
    },
    {
        'make': 'Toyota', 'make_slug': 'toyota-key-replacement', 'model': 'Highlander', 'slug': 'highlander', 'match': 'Toyota Highlander', 'thing': 'car',
        'svc': 'spare-key',
        'l2': 'Spare smart keys, programmed where the car stands.',
        'desc': 'Toyota Highlander spare smart keys programmed on site around Cumming and North Atlanta, from our own Highlander jobs.',
        'lede': 'One key for your Highlander, or a used one that came with a single key? I come to the car and program a spare smart key there.',
        'showed': [
            ('Two Highlanders in one visit.', 'An auto dealer in Cumming needed spare keys for cars on the lot, among them a 2017 and a 2019 Highlander. Both got a new smart key in the same visit.'),
            ('The liftgate button.', 'On the 2019 I set up the liftgate button on the new key so it opens the hatch, then tested the buttons, the keyless entry and the push start.'),
            ('Same shell, different board.', 'Toyota smart keys that look the same outside can have different boards inside. A key with the wrong board may start the car but not open the doors by touch, so I pick the key by the board of your original.'),
            ('Both were second keys.', 'Both Highlanders still had one working key. A spare made then costs less than replacing a lost only key. If every key is lost, send the year and I check the car first, then quote.'),
        ],
        'price': 'Highlander keys follow our Toyota prices: a key with a chip from $140, a key with remote from $150, a push-to-start smart key from $200. All keys lost adds $50 to $150. '
                 'A second key for the same car in the same visit is 50% off. Nights, Sundays and holidays add $50. Every price includes coming to you.',
        'faq': [
            ('Can you make a spare smart key for a Highlander?', 'Yes. A 2017 and a 2019 Highlander in Cumming each got a new smart key, programmed on site and tested on the buttons and the push-to-start.'),
            ('Why not buy any Highlander key online?', 'Toyota smart keys that look the same can have different boards inside. A key with the wrong board may start the car but not open the doors by touch. The right key is picked by the board of your original, not by the shell.'),
            ('Can you do more than one car in a visit?', 'Yes. Both Highlanders were done in the same visit, together with a third car. Send the year, make and model of each car and I bring the right keys for all of them.'),
        ],
    },
    {
        'make': 'Toyota', 'make_slug': 'toyota-key-replacement', 'model': 'Corolla', 'slug': 'corolla', 'match': 'Toyota Corolla', 'thing': 'car',
        'svc': 'all-keys-lost',
        'l2': 'Lost keys, spare keys and lockouts, done at the car.',
        'desc': 'Toyota Corolla and Corolla Cross keys made at the car around Cumming and North Atlanta: all keys lost, spare smart keys and lockouts, from our own Corolla jobs.',
        'lede': 'No key for your Corolla, down to the last one, or locked out? I come to the car, make the key and program it there. No tow, no dealer.',
        'showed': [
            ('No key left, old Corolla or new.', 'A 2010 Corolla and a 2024 Corolla in Cumming both had no working key. The 2010 got a new flip key and the 2024 got two, made from scratch at the car with no original to copy.'),
            ('A newer Corolla takes one more step.', 'On the 2024 Corolla the car\'s immobilizer had to be reset first, which a newer Toyota needs when no key is left. Then two new flip keys were cut and programmed, and each was checked on the start and the buttons.'),
            ('The Corolla Cross can be either kind.', 'It comes with a push-button start and a smart key, or with a key you turn. The 2024 Corolla Cross in Cumming had a Start button: I read the chip of the original key to match the right smart key and programmed a spare in the parking lot of the owner\'s work, in under an hour.'),
            ('Locked out and a key in one visit.', 'A 2016 Corolla in a store parking lot in Alpharetta was opened and had a key programmed in the same visit.'),
        ],
        'price': 'Corolla keys follow our Toyota prices: a key with a chip from $140, a flip key with remote from $150, a push-to-start smart key from $200. All keys lost adds $50 to $150. '
                 'A second key for the same car in the same visit is 50% off. A lockout is $75 in Cumming and Forsyth County, $100 up to 25 miles, $125 up to 40 miles. Nights, Sundays and holidays add $50. Every price includes coming to you.',
        'faq': [
            ('Can you make a Corolla key if I lost every key?', 'Yes. I did it on a 2010 Corolla and on a 2024 Corolla, both in Cumming. The keys are made from the car itself where it is parked, and the car is not towed anywhere.'),
            ('Is a new Corolla harder than an old one?', 'It takes one more step. On the 2024 Corolla the immobilizer had to be reset before the new keys could be programmed. It was still done at the owner\'s home the same afternoon.'),
            ('Does the Corolla Cross use a smart key?', 'Some do and some use a key you turn. Tell me which one your car has when you call or text, so the right key comes with me. The 2024 Corolla Cross I did in Cumming had a Start button and got a spare smart key.'),
        ],
    },
]


def sub1(pat, repl, s, flags=0):
    return re.sub(pat, lambda m: repl, s, count=1, flags=flags)


def esc(t):
    return html.escape(t, quote=True)


def month(date):
    y, m = date.split('-')[:2]
    return MONTHS[int(m) - 1] + ' ' + y


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + '</script>'


def write(rel, s):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    old = open(path, encoding='utf-8').read() if os.path.exists(path) else None
    if s != old:
        open(path, 'w', encoding='utf-8').write(s)
    return s != old


def build(m, tpl, jobs, pages):
    mine = [j for j in jobs if m['match'] in j['vehicle']]
    if len(mine) < 2:
        raise SystemExit('fewer than two jobs for ' + m['match'])
    name = m['make'] + ' ' + m['model']
    url = '%s/%s/%s/' % (SITE, m['make_slug'], m['slug'])
    with_page = [j for j in mine if j.get('slug') in pages]
    image = SITE + '/assets/jobs/%s.webp' % with_page[0]['slug'] if with_page else None
    newest = max(j['date'] for j in mine)
    title = '%s Key Replacement in Cumming & North Atlanta | LocksMitch' % name
    lds = [
        ld({'@context': 'https://schema.org', '@type': 'Service', '@id': url + '#service', 'name': name + ' key replacement',
            'serviceType': 'Car key replacement', 'description': m['desc'], 'url': url, 'provider': {'@id': SITE + '/#locksmith'},
            'areaServed': [{'@type': 'City', 'name': c + ', GA'} for c in sorted({j['city'] for j in mine if j['city']})]}),
        ld({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in m['faq']]}),
        ld({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'LocksMitch', 'item': SITE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': m['make'] + ' key replacement', 'item': '%s/%s/' % (SITE, m['make_slug'])},
            {'@type': 'ListItem', 'position': 3, 'name': name, 'item': url}]}),
    ]
    s = tpl
    s = sub1(r'<html lang="en" data-page="[^"]*">', '<html lang="en" data-page="%s">' % esc('Model: ' + name), s)
    s = sub1(r'<title>.*?</title>', '<title>%s</title>' % esc(title), s)
    s = sub1(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % esc(m['desc']), s)
    s = sub1(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % url, s)
    s = sub1(r'<meta property="og:type" content="[^"]*">', '<meta property="og:type" content="website">', s)
    s = sub1(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % url, s)
    s = sub1(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % esc(title), s)
    s = sub1(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % esc(m['desc']), s)
    if image:
        s = sub1(r'<meta property="og:image" content="[^"]*">\n<meta property="og:image:width" content="\d+">\n<meta property="og:image:height" content="\d+">',
                 '<meta property="og:image" content="%s">\n<meta property="og:image:width" content="960">\n<meta property="og:image:height" content="1200">' % image, s)
    s = sub1(r'(<script type="application/ld\+json">.*?</script>\n)+</head>', '\n'.join(lds) + '\n' + STYLE + '\n</head>', s, flags=re.S)
    # hero
    s = sub1(r'<nav class="crumbs" aria-label="Breadcrumb">.*?</nav>',
             '<nav class="crumbs" aria-label="Breadcrumb"><a href="/">LocksMitch</a> › <a href="/%s/">%s keys</a> › %s</nav>' % (m['make_slug'], esc(m['make']), esc(m['model'])), s)
    s = sub1(r'<h1>.*?</h1>', '<h1>%s keys<span class="l2">%s</span></h1>' % (esc(name), esc(m['l2'])), s)
    s = sub1(r'<p class="lede">.*?</p>', '<p class="lede">%s</p>' % esc(m['lede']), s)
    s = sub1(r'<p class="byline">.*?</p>', '<p class="byline">By Mitch, owner of LocksMitch · Latest %s job: %s</p>' % (esc(m['model']), month(newest)), s)
    book, radio = {'all-keys-lost': ('akl', 's1'), 'spare-key': ('spare', 's2')}[m['svc']]
    s = s.replace('/book/?svc=lockout', '/book/?svc=' + book, 1)
    s = s.replace('value="Locked out" checked>', 'value="Locked out">', 1)
    s = re.sub(r'(id="%s" value="[^"]*")>' % radio, r'\1 checked>', s, count=1)
    # body
    rows = ''
    for j in mine:
        label = esc(j['vehicle'])
        if j.get('slug') in pages:
            label = '<a href="/jobs/%s/">%s</a>' % (j['slug'], label)
        rows += '<li><b>%s:</b> %s%s, %s</li>' % (label, esc(j['service'][0].lower() + j['service'][1:]), ', ' + esc(j['city']) if j['city'] else '', month(j['date']))
    cards = ''.join('<li><a href="/jobs/%s/"><img src="/assets/jobs/%s.webp" alt="%s" width="960" height="1200" loading="lazy">'
                    '<b>%s</b><span>%s · %s, GA · %s</span></a></li>' % (
                        j['slug'], j['slug'], esc(pages[j['slug']]['alt']), esc(j['vehicle']), esc(pages[j['slug']]['result_short']),
                        esc(j['city']), month(j['date'])) for j in with_page)
    article = (
        '<p>These are recent %s jobs. Each one was done where the %s stood, and everything on this page comes from jobs like these.</p>\n'
        '<h2>Recent %s jobs</h2>\n<ul class="model-jobs">%s</ul>\n%s'
        '<h2>What these jobs showed</h2>\n<ul>%s</ul>\n'
        '<h2>What %s keys cost</h2>\n<p>%s <a href="/pricing/">Full price list</a>.</p>\n'
        '<h2>Questions about %s keys</h2>\n%s\n'
        '<h2>Need a key for your %s?</h2>\n<p>Call or text <a href="tel:7702703333">(770) 270-3333</a> with the year. '
        'You get the price before I drive out. More: <a href="/%s/">%s keys</a>, <a href="/all-keys-lost/">all keys lost</a>, '
        '<a href="/spare-key/">spare key</a>, <a href="/jobs/">all recent jobs</a>.</p>'
    ) % (esc(name), m['thing'], esc(m['model']), rows,
         '<ul class="job-cards">%s</ul>\n' % cards if cards else '',
         ''.join('<li><b>%s</b> %s</li>' % (esc(a), esc(b)) for a, b in m['showed']),
         esc(m['model']), esc(m['price']), esc(m['model']),
         '\n'.join('<h3>%s</h3>\n<p>%s</p>' % (esc(q), esc(a)) for q, a in m['faq']),
         esc(m['model']), m['make_slug'], esc(m['make']))
    others = [o for o in MODELS if o['slug'] != m['slug']]
    aside = ('<aside class="nearby guide-side"><h3>Other models</h3><ul style="grid-template-columns:1fr">%s<li><a href="/%s/">All %s keys</a></li></ul>'
             '<h3 style="margin-top:20px">Services</h3><ul style="grid-template-columns:1fr"><li><a href="/all-keys-lost/">All keys lost</a></li>'
             '<li><a href="/spare-key/">Spare key</a></li><li><a href="/car-lockout/">Car lockout</a></li><li><a href="/key-programming/">Key programming</a></li>'
             '<li><a href="/pricing/">Prices</a></li></ul></aside>') % (
        ''.join('<li><a href="/%s/%s/">%s %s</a></li>' % (o['make_slug'], o['slug'], esc(o['make']), esc(o['model'])) for o in others),
        m['make_slug'], esc(m['make']))
    s = sub1(r'<article class="guide-body">.*?</article>', '<article class="guide-body">\n' + article + '\n      </article>', s, flags=re.S)
    s = sub1(r'<aside class="nearby guide-side">.*?</aside>', aside, s, flags=re.S)
    return url, s


def make_page_line(make_slug, models):
    """Line under the model list on the make page: links to our model pages."""
    p = os.path.join(ROOT, make_slug, 'index.html')
    s = open(p, encoding='utf-8').read()
    s = re.sub(r'\n?\s*<p class="also" data-models="1">.*?</p>', '', s)
    line = '<p class="also" data-models="1">Model pages from our own jobs: %s.</p>' % ', '.join(
        '<a href="/%s/%s/">%s %s</a>' % (make_slug, m['slug'], esc(m['make']), esc(m['model'])) for m in models)
    m = re.search(r'models we see most often:</p>\s*<ul class="spots">.*?</ul>', s, re.S)
    if not m:
        raise SystemExit('no model list on ' + make_slug)
    s = s[:m.end()] + '\n        ' + line + s[m.end():]
    return write(make_slug + '/index.html', s)


def sitemap(urls):
    p = os.path.join(ROOT, 'sitemap.xml')
    s = open(p, encoding='utf-8').read()
    today = datetime.date.today().isoformat()
    for u in urls:
        if '<loc>%s</loc>' % u in s:
            continue
        make_url = u.rsplit('/', 2)[0] + '/'
        m = re.search(r'  <url><loc>%s</loc>.*?</url>\n' % re.escape(make_url), s)
        row = '  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq></url>\n' % (u, today)
        s = s[:m.end()] + row + s[m.end():]
    open(p, 'w', encoding='utf-8').write(s)


def llms(items):
    p = os.path.join(ROOT, 'llms.txt')
    s = open(p, encoding='utf-8').read()
    s = re.sub(r'- Model pages built from our own jobs: .*\n', '', s)
    line = '- Model pages built from our own jobs: %s\n' % ', '.join('[%s](%s)' % (n, u) for n, u in items)
    m = re.search(r'## Car makes\n(?:- .*\n)+', s)
    s = s[:m.end()] + line + s[m.end():]
    open(p, 'w', encoding='utf-8').write(s)


def main():
    tpl = open(TEMPLATE, encoding='utf-8').read()
    jobs = json.load(open(os.path.join(ROOT, 'tools', 'jobs.json'), encoding='utf-8'))['jobs']
    pages = {p['slug']: p for p in json.load(open(os.path.join(ROOT, 'tools', 'job_pages.json'), encoding='utf-8'))['pages']}
    changed, urls, items = [], [], []
    for m in MODELS:
        url, s = build(m, tpl, jobs, pages)
        urls.append(url)
        items.append((m['make'] + ' ' + m['model'], url))
        if write('%s/%s/index.html' % (m['make_slug'], m['slug']), s):
            changed.append(m['slug'])
    for make_slug in sorted({m['make_slug'] for m in MODELS}):
        if make_page_line(make_slug, [m for m in MODELS if m['make_slug'] == make_slug]):
            changed.append(make_slug)
    sitemap(urls)
    llms(items)
    print('model pages: %d; changed: %s' % (len(MODELS), ', '.join(changed) or 'none'))


main()
