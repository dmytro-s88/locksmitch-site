"""One page per real job: /jobs/<slug>/ plus the hub /jobs/. Data: tools/job_pages.json (texts) + tools/jobs.json (date, vehicle,
service, city; the job is matched by "slug"). Photos: assets/jobs/<slug>.webp.
Optional video of the job ("video" in job_pages.json): our own file assets/jobs/<file>.mp4 (720x1280, H.264, no metadata). Sound: by default NO SOUND TRACK (the raw
sound has voices, and the music of the Instagram version is licensed for Instagram only). A file may keep its own raw sound only
after every part with speech is muted and checked; then set "sound": true in its data with a
cover frame assets/jobs/<poster>. It is not loaded until the visitor taps play (preload="none"). Fields: file, poster, seconds,
published (YYYY-MM-DD, the day the video first went public), text (one sentence: what the video shows), instagram (link, optional).
Optional "guide": {url, text}, a guide linked in the closing "Need this in <City>?" paragraph.
Optional "model_page" + "model": our model page (tools/model_pages.py), linked first in the same paragraph.

Run from the site root (rerun is safe):
    python3 -I tools/job_pages.py
then tools/jobs_build.py (links the job lists to these pages) and tools/sitemap_lastmod.py.

Also builds /jobs/car-lockouts/: short true stories of lockout jobs on one page (data: tools/lockout_stories.json, no photos needed).
A job in tools/jobs.json points to its story with "story": "<id>" (tools/jobs_build.py links the job lists to that anchor).

Template: guides/keys-locked-in-car/index.html (header, estimate form, "How a visit works", footer). Only the head, the hero
text and the article/aside are replaced, so shared parts stay in sync with the guides.
The repo is public: no customer names, addresses, phones, prices or lead numbers in the data.
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, 'guides', 'keys-locked-in-car', 'index.html')
SITE = 'https://locksmitch.com'
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
SVC = {'all-keys-lost': ('akl', 's1'), 'spare-key': ('spare', 's2'), 'car-lockout': ('lockout', 's3'), 'key-programming': ('program', 's4')}
STYLE = ('<style>.job-photo{margin:0 0 26px;border-radius:16px;overflow:hidden;max-width:520px;background:var(--surface)}'
         '.job-photo img{display:block;width:100%;height:auto}'
         '.job-facts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px 18px;margin:0 0 26px;padding:16px 18px;border:1px solid var(--line);border-radius:14px}'
         '.job-facts dt{font-size:13px;color:var(--muted);text-transform:uppercase;letter-spacing:.04em}.job-facts dd{margin:2px 0 0;font-weight:700}'
         '.job-facts .wide{grid-column:1/-1}'
         '.job-gallery{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:14px;margin:0 0 26px}'
         '.job-gallery figure{margin:0}.job-gallery img{display:block;width:100%;height:auto;border-radius:12px}'
         '.job-gallery figcaption{margin-top:6px;font-size:14px;line-height:1.4;color:var(--muted)}'
         '.job-video{margin:0 0 26px;max-width:300px}'
         '.job-video video{display:block;width:100%;height:auto;aspect-ratio:9/16;border-radius:16px;background:#000}'
         '.job-video figcaption{margin-top:8px;font-size:14px;line-height:1.45;color:var(--muted)}'
         '.job-cards{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:16px}'
         '.job-cards a{display:block;text-decoration:none;color:inherit;border:1px solid var(--line);border-radius:14px;overflow:hidden;height:100%}'
         '.job-cards img{display:block;width:100%;height:auto;aspect-ratio:4/5;object-fit:cover}.job-cards b{display:block;padding:12px 14px 4px}'
         '.job-cards span{display:block;padding:0 14px 14px;color:var(--muted);font-size:15px;line-height:1.45}</style>')
STORY_STYLE = ('.story{margin:0 0 30px;padding:0 0 26px;border-bottom:1px solid var(--line);scroll-margin-top:100px}.story h2{margin:0 0 6px}'
               '.story-meta{margin:0 0 12px;color:var(--muted);font-size:15px;line-height:1.5}.story-meta b{color:var(--text,inherit)}'
               '.story p:last-child{margin-bottom:0}'
               '.story-photo{margin:0 0 14px;border-radius:14px;overflow:hidden;max-width:520px;background:var(--surface)}'
               '.story-photo img,.story-photo video{display:block;width:100%;height:auto}'
               '.story-reel{max-width:300px;background:none;border-radius:0;overflow:visible}'
               '.story-reel video{aspect-ratio:9/16;border-radius:16px;background:#000}'
               '.story-reel figcaption{margin-top:8px;font-size:14px;line-height:1.45;color:var(--muted)}')
# A story video is one of two kinds. With "seconds": the whole reel (720x1280), it plays on tap, like the video on a job page.
# Without "seconds": a short silent clip that plays in a loop only while on screen. Without JS, with "reduce motion" or data saver
# the clip keeps its controls and plays on tap.
STORY_SCRIPT = ('<script>(function(){var v=[].slice.call(document.querySelectorAll(".story-photo video[loop]"));if(!v.length||!("IntersectionObserver" in window))return;'
                'if(window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches)return;var c=navigator.connection;if(c&&c.saveData)return;'
                'var io=new IntersectionObserver(function(es){es.forEach(function(e){var x=e.target;if(e.isIntersecting){var p=x.play();'
                'if(p&&p.then)p.then(function(){x.removeAttribute("controls")},function(){})}else x.pause()})},{threshold:0.6});'
                'v.forEach(function(x){x.muted=true;io.observe(x)})})();</script>\n')


def sub1(pat, repl, s, flags=0):
    """re.sub once with a literal replacement (text may contain backslashes)."""
    return re.sub(pat, lambda m: repl, s, count=1, flags=flags)


def esc(t):
    return html.escape(t, quote=True)


def month(date):
    y, m = date.split('-')[:2]
    return MONTHS[int(m) - 1] + ' ' + y


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + '</script>'


PHONE = ' Call (770) 270-3333.'


def with_phone(text):
    """Meta description with the phone at the end when it still fits in a search snippet (160 characters)."""
    return text + PHONE if len(text + PHONE) <= 160 else text


def set_head(s, title, desc, url, image, page_name, og_type, lds):
    s = sub1(r'<html lang="en" data-page="[^"]*">', '<html lang="en" data-page="%s">' % esc(page_name), s)
    s = sub1(r'<title>.*?</title>', '<title>%s</title>' % esc(title), s)
    s = sub1(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % esc(desc), s)
    s = sub1(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % url, s)
    s = sub1(r'<meta property="og:type" content="[^"]*">', '<meta property="og:type" content="%s">' % og_type, s)
    s = sub1(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % url, s)
    s = sub1(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % esc(title), s)
    s = sub1(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % esc(desc), s)
    if image:
        s = sub1(r'<meta property="og:image" content="[^"]*">\n<meta property="og:image:width" content="\d+">\n<meta property="og:image:height" content="\d+">',
                   '<meta property="og:image" content="%s">\n<meta property="og:image:width" content="960">\n<meta property="og:image:height" content="1200">' % image, s)
    s = sub1(r'(<script type="application/ld\+json">.*?</script>\n)+</head>', '\n'.join(lds) + '\n' + STYLE + '\n</head>', s, flags=re.S)
    return s


def set_hero(s, crumbs, h1, l2, lede, byline, svc):
    s = sub1(r'<nav class="crumbs" aria-label="Breadcrumb">.*?</nav>', '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % crumbs, s)
    s = sub1(r'<h1>.*?</h1>', '<h1>%s<span class="l2">%s</span></h1>' % (esc(h1), esc(l2)), s)
    s = sub1(r'<p class="lede">.*?</p>', '<p class="lede">%s</p>' % esc(lede), s)
    s = sub1(r'<p class="byline">.*?</p>', '<p class="byline">%s</p>' % esc(byline), s)
    book, radio = SVC.get(svc, ('spare', 's2'))
    s = s.replace('/book/?svc=lockout', '/book/?svc=' + book, 1)
    s = s.replace('value="Locked out" checked>', 'value="Locked out">', 1)
    s = re.sub(r'(id="%s" value="[^"]*")>' % radio, r'\1 checked>', s, count=1)
    return s


def set_body(s, article, aside):
    s = sub1(r'<article class="guide-body">.*?</article>', '<article class="guide-body">\n' + article + '\n      </article>', s, flags=re.S)
    s = sub1(r'<aside class="nearby guide-side">.*?</aside>', aside, s, flags=re.S)
    return s


def write(rel, s):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    old = open(path, encoding='utf-8').read() if os.path.exists(path) else None
    if s != old:
        open(path, 'w', encoding='utf-8').write(s)
    return s != old


def lockout_page(tpl):
    """/jobs/car-lockouts/: one page of short true lockout stories (tools/lockout_stories.json)."""
    data = json.load(open(os.path.join(ROOT, 'tools', 'lockout_stories.json'), encoding='utf-8'))
    stories = data['stories']
    by_story = {j['story']: j for j in json.load(open(os.path.join(ROOT, 'tools', 'jobs.json'), encoding='utf-8'))['jobs'] if j.get('story')}
    for st in stories:
        j = by_story.get(st['id'])
        if not j:
            raise SystemExit('lockout story %s: no job with "story": "%s" in tools/jobs.json' % (st['id'], st['id']))
        if (j['vehicle'], j['city'], j['date']) != (st['vehicle'], st['city'], st['date']):
            raise SystemExit('lockout story %s: vehicle, city or date differ from tools/jobs.json' % st['id'])
        if st.get('page') and not os.path.exists(os.path.join(ROOT, 'jobs', st['page'], 'index.html')):
            raise SystemExit('lockout story %s: no job page %s' % (st['id'], st['page']))
        if st.get('photo') and not os.path.exists(os.path.join(ROOT, 'assets', 'jobs', st['photo'])):
            raise SystemExit('lockout story %s: no file assets/jobs/%s' % (st['id'], st['photo']))
        if st.get('video') and not (st.get('photo') and os.path.exists(os.path.join(ROOT, 'assets', 'jobs', st['video']))):
            raise SystemExit('lockout story %s: video needs the file assets/jobs/%s and a cover in "photo"' % (st['id'], st['video']))
    for sid in set(by_story) - {st['id'] for st in stories}:
        raise SystemExit('tools/jobs.json has "story": "%s" but tools/lockout_stories.json has no such story' % sid)
    url = SITE + '/jobs/car-lockouts/'
    title = 'Recent Car Lockout Jobs Around Cumming, GA: Real Calls'
    desc = 'Real car lockout calls around Cumming and North Atlanta: the car, where it was and how the door was opened. Told by the locksmith who did them.'
    lds = [ld({'@context': 'https://schema.org', '@type': 'Article', 'headline': 'Recent car lockout jobs: real calls around Cumming and North Atlanta',
               'description': desc, 'image': [SITE + '/assets/jobs/' + st['photo'] for st in stories if st.get('photo')],
               'datePublished': data['published'], 'dateModified': data['updated'],
               'author': {'@type': 'Person', 'name': 'Mitch', 'url': SITE + '/'}, 'publisher': {'@id': SITE + '/#locksmith'},
               'about': {'@type': 'Service', 'name': 'Car lockout', 'provider': {'@id': SITE + '/#locksmith'}}, 'mainEntityOfPage': url}),
           ld({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
               {'@type': 'ListItem', 'position': 1, 'name': 'LocksMitch', 'item': SITE + '/'},
               {'@type': 'ListItem', 'position': 2, 'name': 'Recent jobs', 'item': SITE + '/jobs/'},
               {'@type': 'ListItem', 'position': 3, 'name': 'Car lockout jobs', 'item': url}]})]
    s = set_head(tpl, title + ' | LocksMitch', with_phone(desc), url, None, 'Recent car lockout jobs', 'article', lds)
    s = s.replace('</style>\n</head>', STORY_STYLE + '</style>\n</head>', 1)
    y, m, d = data['updated'].split('-')
    s = set_hero(s, '<a href="/">LocksMitch</a> › <a href="/jobs/">Recent jobs</a> › Car lockouts',
                 'Recent car lockout jobs', 'Real calls around Cumming and North Atlanta.',
                 'Every story here is a real call: the car, where it stood, how the door was opened and how it ended. No customer names.',
                 'By Mitch, owner of LocksMitch · Updated %s %d, %s' % (MONTHS[int(m) - 1], int(d), y), 'car-lockout')
    parts = ['<p>These are lockout jobs from the last weeks, newest first. I write only what happened.</p>']
    for st in stories:
        meta = '<b>%s</b> · %s, GA · %s' % (esc(st['vehicle']), esc(st['city']), month(st['date']))
        if st.get('how'):
            meta += ' · Opened with: %s' % esc(st['how'])
        text = ''.join('<p>%s</p>' % esc(t) for t in st['text'])
        if st.get('photo'):
            pw, ph = st.get('photo_size', [880, 660])
            cls = 'story-photo'
            if st.get('video') and st.get('seconds'):
                cls += ' story-reel'
                media = ('<video controls playsinline preload="none" poster="/assets/jobs/%s" width="%d" height="%d" aria-label="%s">'
                         '<source src="/assets/jobs/%s" type="video/mp4"></video><figcaption>%d seconds, no sound.</figcaption>' % (
                             st['photo'], pw, ph, esc('Video, no sound: ' + st['alt']), st['video'], st['seconds']))
            elif st.get('video'):
                media = ('<video muted loop playsinline controls preload="none" poster="/assets/jobs/%s" width="%d" height="%d" aria-label="%s">'
                         '<source src="/assets/jobs/%s" type="video/mp4"></video>' % (st['photo'], pw, ph, esc('Video, no sound: ' + st['alt']), st['video']))
            else:
                media = '<img src="/assets/jobs/%s" alt="%s" width="%d" height="%d" loading="lazy">' % (st['photo'], esc(st['alt']), pw, ph)
            text = '<figure class="%s">%s</figure>' % (cls, media) + text
        if st.get('page'):
            text += '<p><a href="/jobs/%s/">The full story of this job&nbsp;→</a></p>' % st['page']
        parts.append('<section class="story" id="%s"><h2>%s</h2><p class="story-meta">%s</p>%s</section>' % (st['id'], esc(st['title']), meta, text))
    parts.append(
        '<h2>How I open a locked car</h2>\n'
        '<p>In these jobs I used two ways, and both are made for cars.</p>\n'
        '<ul><li><b>Through the door lock.</b> A Lishi pick turns the lock the same way the key does. Nothing on the door is bent or pulled.</li>'
        '<li><b>Through the door gap.</b> Two air wedges make a small gap at the top of the door, and a long reach tool presses the unlock button '
        'or pulls the handle inside.</li></ul>\n<p>Which way is better depends on the car and its locks.</p>\n'
        '<h2>Locked out right now?</h2>\n'
        '<p>Call <a href="tel:7702703333">(770) 270-3333</a>. A call is faster than a text for a lockout. Tell me the car and where it is. '
        'You get the price before I drive out.</p>\n'
        '<ul><li>A child or a pet is locked inside: if they are in danger, call 911 first. Then call me. I open the car for free.</li>'
        '<li>It is night and the car can wait: tell me. A visit after 7 am has no night fee.</li>'
        '<li>You are in a parking lot: send a map pin by text. It is faster than an address.</li></ul>\n'
        '<p>More: <a href="/car-lockout/">car lockout service</a>, <a href="/guides/keys-locked-in-car/">what to do when the keys are locked in the car</a>, '
        '<a href="/pricing/">prices</a>.</p>')
    aside = ('<aside class="nearby guide-side"><h3>On this page</h3><ul style="grid-template-columns:1fr">%s</ul>'
             '<h3 style="margin-top:20px">Services</h3><ul style="grid-template-columns:1fr"><li><a href="/car-lockout/">Car lockout</a></li>'
             '<li><a href="/all-keys-lost/">All keys lost</a></li><li><a href="/spare-key/">Spare key</a></li>'
             '<li><a href="/pricing/">Prices</a></li><li><a href="/jobs/">All recent jobs</a></li></ul></aside>') % ''.join(
        '<li><a href="#%s">%s, %s</a></li>' % (st['id'], esc(st['vehicle']), esc(st['city'])) for st in stories)
    s = set_body(s, '\n'.join(parts), aside)
    if any(st.get('video') and not st.get('seconds') for st in stories):
        s = s.replace('\n</body>', '\n' + STORY_SCRIPT + '</body>', 1)
    return write('jobs/car-lockouts/index.html', s)


def main():
    tpl = open(TEMPLATE, encoding='utf-8').read()
    pages = json.load(open(os.path.join(ROOT, 'tools', 'job_pages.json'), encoding='utf-8'))['pages']
    jobs = {j['slug']: j for j in json.load(open(os.path.join(ROOT, 'tools', 'jobs.json'), encoding='utf-8'))['jobs'] if j.get('slug')}
    for p in pages:
        if p['slug'] not in jobs:
            raise SystemExit('no job with slug %s in tools/jobs.json' % p['slug'])
        v = p.get('video')
        for f in [p['slug'] + '.webp'] + [x['file'] for x in p.get('photos', [])] + ([v['file'], v['poster']] if v else []):
            if not os.path.exists(os.path.join(ROOT, 'assets', 'jobs', f)):
                raise SystemExit('no file assets/jobs/%s' % f)
    order = [j['slug'] for j in json.load(open(os.path.join(ROOT, 'tools', 'jobs.json'), encoding='utf-8'))['jobs'] if j.get('slug')]
    pages.sort(key=lambda p: order.index(p['slug']))
    changed = []

    for p in pages:
        j = jobs[p['slug']]
        url = '%s/jobs/%s/' % (SITE, p['slug'])
        img = '/assets/jobs/%s.webp' % p['slug']
        when = month(j['date'])
        svc_slug = p['service_page'].strip('/')
        headline = p['title'] + (': ' + p['title_result'] if p.get('title_result') else '')
        extra = p.get('photos', [])
        images = [SITE + img] + [SITE + '/assets/jobs/' + x['file'] for x in extra]
        lds = [
            ld({'@context': 'https://schema.org', '@type': 'Article', 'headline': headline, 'description': p['summary'],
                'image': images if len(images) > 1 else images[0], 'datePublished': j['date'] + '-01', 'dateModified': j['date'] + '-01',
                'author': {'@type': 'Person', 'name': 'Mitch', 'url': SITE + '/'},
                'publisher': {'@id': SITE + '/#locksmith'}, 'about': {'@type': 'Service', 'name': j['service'], 'provider': {'@id': SITE + '/#locksmith'},
                'areaServed': {'@type': 'City', 'name': j['city'] + ', GA'}}, 'mainEntityOfPage': url}),
            ld({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'LocksMitch', 'item': SITE + '/'},
                {'@type': 'ListItem', 'position': 2, 'name': 'Recent jobs', 'item': SITE + '/jobs/'},
                {'@type': 'ListItem', 'position': 3, 'name': p['title'], 'item': url}]}),
        ]
        video = p.get('video')
        video_html = ''
        if video:
            lds.append(ld({'@context': 'https://schema.org', '@type': 'VideoObject', 'name': '%s: video from the job' % p['title'],
                           'description': video['text'], 'thumbnailUrl': SITE + '/assets/jobs/' + video['poster'],
                           'contentUrl': SITE + '/assets/jobs/' + video['file'], 'uploadDate': video['published'],
                           'duration': 'PT%dS' % video['seconds'], 'publisher': {'@id': SITE + '/#locksmith'}}))
            more = ' <a href="%s" target="_blank" rel="noopener">%s</a>.' % (
                video['instagram'], 'Watch on Instagram' if video.get('sound') else 'Watch it with sound on Instagram') if video.get('instagram') else ''
            video_html = ('<h2>Video from this job</h2>\n<figure class="job-video"><video controls playsinline preload="none" '
                          'poster="/assets/jobs/%s" width="720" height="1280" aria-label="%s">'
                          '<source src="/assets/jobs/%s" type="video/mp4"></video>'
                          '<figcaption>%d seconds%s. %s%s</figcaption></figure>\n') % (
                video['poster'], esc('Video: ' + p['title']), video['file'], video['seconds'], '' if video.get('sound') else ', no sound',
                esc(video['text']), more)
        s = set_head(tpl, p['title'] + ' | LocksMitch', with_phone(p['summary']), url, SITE + img, 'Job: ' + p['title'], 'article', lds)
        s = set_hero(s, '<a href="/">LocksMitch</a> › <a href="/jobs/">Recent jobs</a> › %s' % esc(j['vehicle']),
                     headline, 'Recent job · %s' % when, p['summary'], 'By Mitch, owner of LocksMitch · Job done %s' % when, svc_slug)
        did = ''.join('<li>%s</li>' % esc(x) for x in p['did'])
        city_name = j['city']
        gallery = ''
        if extra:
            gallery = '<h2>More photos from this job</h2>\n<div class="job-gallery">%s</div>\n' % ''.join(
                '<figure><img src="/assets/jobs/%s" alt="%s" width="960" height="1200" loading="lazy"><figcaption>%s</figcaption></figure>' % (
                    x['file'], esc(x['alt']), esc(x['alt'])) for x in extra)
        article = (
            '<figure class="job-photo"><img src="%s" alt="%s" width="960" height="1200" loading="eager"></figure>\n'
            '<dl class="job-facts"><div><dt>Vehicle</dt><dd>%s</dd></div><div><dt>Service</dt><dd>%s</dd></div>'
            '<div><dt>Area</dt><dd>%s, GA</dd></div><div><dt>Date</dt><dd>%s</dd></div>'
            '<div class="wide"><dt>Result</dt><dd>%s</dd></div></dl>\n'
            '<h2>The problem</h2>\n<p>%s</p>\n'
            '<h2>What I did</h2>\n<ol>%s</ol>\n'
            '<h2>The result</h2>\n<p>%s</p>\n%s'
            '<h2>%s</h2>\n<p>%s</p>\n%s'
            '<h2>Need this in %s?</h2>\n<p>Call or text <a href="tel:7702703333">(770) 270-3333</a> with the year, make and model. '
            'You get the price before I drive out. More: %s<a href="%s">%s keys</a>, <a href="%s">%s</a>, <a href="%s">car locksmith in %s</a>, %s'
            '<a href="/pricing/">prices</a>.</p>'
        ) % (img, esc(p['alt']), esc(j['vehicle']), esc(j['service']), esc(city_name), when, esc(p['result_short']), esc(p['problem']), did,
             esc(p['result']), video_html, esc(p.get('tip_title') or 'Good to know'), esc(p['tip']), gallery, esc(city_name),
             '<a href="%s">%s %s keys</a>, ' % (p['model_page'], esc(p['make']), esc(p['model'])) if p.get('model_page') else '',
             p['make_page'], esc(p['make']), p['service_page'], esc(j['service'].lower()),
             p['city_page'], esc(city_name),
             '<a href="%s">%s</a>, ' % (p['guide']['url'], esc(p['guide']['text'])) if p.get('guide') else '')
        others = [o for o in pages if o['slug'] != p['slug']][:6]
        aside = ('<aside class="nearby guide-side"><h3>More recent jobs</h3><ul style="grid-template-columns:1fr">%s<li><a href="/jobs/">All recent jobs</a></li></ul>'
                 '<h3 style="margin-top:20px">Services</h3><ul style="grid-template-columns:1fr"><li><a href="/all-keys-lost/">All keys lost</a></li>'
                 '<li><a href="/spare-key/">Spare key</a></li><li><a href="/car-lockout/">Car lockout</a></li><li><a href="/key-programming/">Key programming</a></li>'
                 '<li><a href="/pricing/">Prices</a></li></ul></aside>') % ''.join(
            '<li><a href="/jobs/%s/">%s, %s</a></li>' % (o['slug'], esc(jobs[o['slug']]['vehicle']), esc(jobs[o['slug']]['city'])) for o in others)
        s = set_body(s, article, aside)
        if write('jobs/%s/index.html' % p['slug'], s):
            changed.append(p['slug'])

    # hub
    url = SITE + '/jobs/'
    title = 'Recent Car Key Jobs in North Atlanta, GA'
    desc = 'Real car key jobs done by LocksMitch around Cumming and North Atlanta: the car, the problem, what was done, with a photo from each job.'
    items = [{'@type': 'ListItem', 'position': i + 1, 'url': '%s/jobs/%s/' % (SITE, p['slug']), 'name': p['title']} for i, p in enumerate(pages)]
    lds = [ld({'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': title, 'description': desc, 'url': url,
               'mainEntity': {'@type': 'ItemList', 'itemListElement': items}}),
           ld({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
               {'@type': 'ListItem', 'position': 1, 'name': 'LocksMitch', 'item': SITE + '/'},
               {'@type': 'ListItem', 'position': 2, 'name': 'Recent jobs', 'item': url}]})]
    s = set_head(tpl, title + ' | LocksMitch', 'Real car key jobs by LocksMitch around Cumming and North Atlanta: the car, the problem and the fix, with a photo.' + PHONE, url, None, 'Recent jobs', 'website', lds)
    s = set_hero(s, '<a href="/">LocksMitch</a> › Recent jobs', 'Recent jobs', 'Real cars, real keys, around North Atlanta.',
                 'Every job here is a real one: the car, what went wrong and what I did, with a photo from the job. No customer names.',
                 'By Mitch, owner of LocksMitch · Updated %s' % month(jobs[pages[0]['slug']]['date']), 'spare-key')
    cards = ''.join('<li><a href="/jobs/%s/"><img src="/assets/jobs/%s.webp" alt="%s" width="960" height="1200" loading="lazy">'
                    '<b>%s</b><span>%s · %s, GA · %s</span></a></li>' % (
                        p['slug'], p['slug'], esc(p['alt']), esc(jobs[p['slug']]['vehicle']), esc(p['result_short']),
                        esc(jobs[p['slug']]['city']), month(jobs[p['slug']]['date'])) for p in pages)
    article = ('<p>These are jobs from the last weeks, newest first. Each page tells what the problem was, what I did at the car and how it ended.</p>\n'
               '<ul class="job-cards">%s</ul>\n'
               '<h2>Locked out of the car?</h2>\n<p>Lockout jobs have their own page: <a href="/jobs/car-lockouts/">recent car lockout jobs</a>, '
               'short true stories of how each car was opened.</p>\n'
               '<h2>Have a car like one of these?</h2>\n<p>Call or text <a href="tel:7702703333">(770) 270-3333</a> with the year, make and model, '
               'or see <a href="/pricing/">prices</a>.</p>') % cards
    aside = ('<aside class="nearby guide-side"><h3>Services</h3><ul style="grid-template-columns:1fr"><li><a href="/all-keys-lost/">All keys lost</a></li>'
             '<li><a href="/spare-key/">Spare key</a></li><li><a href="/car-lockout/">Car lockout</a></li><li><a href="/key-programming/">Key programming</a></li>'
             '<li><a href="/pricing/">Prices</a></li><li><a href="/guides/">Guides</a></li></ul></aside>')
    s = set_body(s, article, aside)
    if write('jobs/index.html', s):
        changed.append('(hub)')
    if lockout_page(tpl):
        changed.append('(car-lockouts)')
    print('job pages: %d; changed: %s' % (len(pages), ', '.join(changed) or 'none'))


main()
