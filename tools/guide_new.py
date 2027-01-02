"""Builds guide pages from the sources in tools/guides_src/*.html.

The page frame (head, header, estimate form, footer) is taken from guides/car-key-broke/index.html,
so a new guide always matches the live design. The script also adds the guide to guides/index.html,
sitemap.xml and llms.txt. Rerun is safe: a page is rewritten only when its source changed, and list
entries are added once.

    python3 -I tools/guide_new.py            # all sources
    python3 -I tools/guide_new.py <slug>     # one guide

Source file format (UTF-8):

    key: value          header lines: slug, page, title, desc, ld_desc, crumb, h1, l2, lede, svc,
                        card_h, card_p, side, more, services, published, modified, updated
    ===
    <h2>...</h2>        article body (HTML). The FAQ block and nothing else is added after it,
                        except the part after the marker line <!--after-faq-->.
    ===
    Q: question         FAQ pairs, plain text (no HTML)
    A: answer

svc is one of: akl, spare, lockout, program. more is a comma list of guide slugs for the side column,
services is a list of "/path/|Label" separated by ";".
"""
import glob, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'tools', 'guides_src')
TEMPLATE = os.path.join(ROOT, 'guides', 'car-key-broke', 'index.html')
SITE = 'https://locksmitch.com'
SVC = {'akl': 's1', 'spare': 's2', 'lockout': 's3', 'program': 's4'}


def read(p):
    return open(p, encoding='utf-8').read()


def old_labels():
    """Side-column labels of the guides that related_guides.py already knows."""
    s = read(os.path.join(ROOT, 'tools', 'related_guides.py'))
    m = re.search(r'GUIDES = \{(.*?)\n\}', s, re.S)
    return dict(re.findall(r"'([a-z0-9-]+)': '([^']*)'", m.group(1)))


def parse(path):
    parts = re.split(r'^===\s*$', read(path), flags=re.M)
    if len(parts) != 3:
        raise SystemExit('%s: need 3 parts separated by ===' % path)
    head = {}
    for line in parts[0].splitlines():
        if line.strip():
            k, v = line.split(':', 1)
            head[k.strip()] = v.strip()
    faq = []
    q = None
    for line in parts[2].splitlines():
        line = line.strip()
        if line.startswith('Q:'):
            q = line[2:].strip()
        elif line.startswith('A:'):
            faq.append((q, line[2:].strip()))
    body, _, after = parts[1].strip('\n').partition('<!--after-faq-->')
    head['body'], head['after'], head['faq'] = body.strip('\n'), after.strip('\n'), faq
    for k in ('slug', 'page', 'title', 'desc', 'ld_desc', 'crumb', 'h1', 'l2', 'lede', 'svc', 'card_h', 'card_p', 'side', 'more', 'services', 'published'):
        if k not in head:
            raise SystemExit('%s: no "%s" line' % (path, k))
    if os.path.basename(path) != head['slug'] + '.html':
        raise SystemExit('%s: file name and slug differ' % path)
    for k in ('title', 'desc', 'ld_desc', 'h1', 'l2', 'lede', 'body', 'after'):
        if '\u2014' in head[k] or '\u2013' in head[k]:
            raise SystemExit('%s: long dash in %s' % (path, k))
    for q, a in faq:
        if '<' in q + a or '\u2014' in q + a:
            raise SystemExit('%s: HTML or long dash in FAQ: %s' % (path, q))
    return head


GT_CSS = ('<style>table.gt{width:100%;border-collapse:collapse;margin:18px 0 8px;font-size:15px}'
          'table.gt th,table.gt td{text-align:left;padding:10px 14px 10px 0;border-bottom:1px solid var(--line);vertical-align:top;color:var(--muted);line-height:1.5}'
          'table.gt th{font-weight:600;font-size:13px;letter-spacing:.02em}table.gt td:first-child{color:var(--ink);font-weight:600}'
          '@media (max-width:640px){table.gt thead{display:none}table.gt tr{display:block;padding:10px 0;border-bottom:1px solid var(--line)}'
          'table.gt td{display:block;border:0;padding:2px 0}table.gt td[data-l]::before{content:attr(data-l) ": ";font-weight:600;color:var(--ink)}}</style>\n')


def label_cells(m):
    """Text tables (class gt) stack on a phone; each cell after the first gets its column name as a label."""
    table = m.group(0)
    heads = [re.sub(r'<[^>]+>', '', h).strip() for h in re.findall(r'<th[^>]*>(.*?)</th>', table, re.S)]
    if len(heads) <= 2:   # title and one text: clear without labels
        return table

    def row(r):
        i = [-1]

        def cell(c):
            i[0] += 1
            if i[0] == 0 or i[0] >= len(heads) or not heads[i[0]] or not c.group(1).strip():
                return c.group(0)
            return '<td data-l="%s">%s</td>' % (html.escape(heads[i[0]], quote=True), c.group(1))
        return re.sub(r'<td>(.*?)</td>', cell, r.group(0), flags=re.S)
    head, sep, rest = table.partition('</thead>')
    return head + sep + re.sub(r'<tr>.*?</tr>', row, rest, flags=re.S)


def sub1(s, old, new, what):
    if s.count(old) < 1:
        raise SystemExit('template changed: cannot find ' + what)
    return s.replace(old, new)


def build(g, labels):
    t = read(TEMPLATE)
    url = '%s/guides/%s/' % (SITE, g['slug'])
    esc = lambda x: html.escape(x, quote=True)
    plain = html.unescape

    # article and side column first, so the global slug replace below cannot touch other guides' links
    body = re.sub(r'<table class="gt">.*?</table>', label_cells, g['body'], flags=re.S)
    faq_html = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (esc(q), esc(a)) for q, a in g['faq'])
    article = body + '\n\n<h2 data-guide-faq="1">Common questions</h2>\n<div class="faq guide-faq">' + faq_html + '</div>\n'
    if g['after']:
        article += '\n' + g['after'] + '\n'
    t, n = re.subn(r'(<article class="guide-body">\n).*?(      </article>)', lambda m: m.group(1) + article + m.group(2), t, flags=re.S)
    if n != 1:
        raise SystemExit('template changed: article')
    more = ''.join('<li><a href="/guides/%s/">%s</a></li>' % (s, esc(labels[s])) for s in [x.strip() for x in g['more'].split(',') if x.strip()])
    serv = ''.join('<li><a href="%s">%s</a></li>' % tuple(x.strip().split('|')) for x in g['services'].split(';') if x.strip())
    aside = ('<aside class="nearby guide-side"><h3>More guides</h3><ul style="grid-template-columns:1fr">' + more +
             '</ul><h3 style="margin-top:20px">Services</h3><ul style="grid-template-columns:1fr">' + serv + '</ul></aside>')
    t, n = re.subn(r'<aside class="nearby guide-side">.*?</aside>', lambda m: aside, t, flags=re.S)
    if n != 1:
        raise SystemExit('template changed: aside')

    t = sub1(t, 'data-page="Guide: Car key broke?"', 'data-page="%s"' % esc(g['page']), 'data-page')
    old_desc = re.search(r'<meta name="description" content="([^"]*)">', t).group(1)
    t = sub1(t, old_desc, esc(g['desc']), 'description')
    t = re.sub(r'<script type="application/ld\+json">.*?</script>\n', '', t, flags=re.S)
    head, rest = t.split('</head>', 1)   # the new article may link to the template guide, so only the head is renamed
    head = sub1(head, 'Car Key Broke? What to Do Next (2026)', esc(g['title']), 'title')
    head = sub1(head, 'guides/car-key-broke/', 'guides/%s/' % g['slug'], 'slug')
    t = head + '</head>' + rest

    article_ld = {"@context": "https://schema.org", "@type": "Article", "headline": plain(g['title']), "description": plain(g['ld_desc']),
                  "url": url, "mainEntityOfPage": url, "datePublished": g['published'], "dateModified": g.get('modified', g['published']),
                  "inLanguage": "en-US", "image": SITE + "/assets/og.png",
                  "author": {"@type": "Person", "name": "Mitch", "jobTitle": "Owner and locksmith", "worksFor": {"@id": SITE + "/#locksmith"}},
                  "publisher": {"@type": "Organization", "name": "LocksMitch", "url": SITE, "logo": {"@type": "ImageObject", "url": SITE + "/assets/logo.png"}},
                  "about": "Mobile auto locksmith service in Cumming and North Atlanta, GA"}
    crumbs_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "LocksMitch", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Guides", "item": SITE + "/guides/"},
        {"@type": "ListItem", "position": 3, "name": plain(g['crumb']), "item": url}]}
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in g['faq']]}
    ld = ''.join('<script type="application/ld+json">%s</script>\n' % json.dumps(x, ensure_ascii=False) for x in (article_ld, crumbs_ld, faq_ld))
    t = sub1(t, '</head>', (GT_CSS if 'class="gt"' in body else '') + ld + '</head>', 'head end')

    t = sub1(t, '› Car key broke</nav>', '› %s</nav>' % esc(g['crumb']), 'crumbs')
    t, n = re.subn(r'<h1>.*?</h1>', lambda m: '<h1>%s<span class="l2">%s</span></h1>' % (g['h1'], g['l2']), t, count=1, flags=re.S)
    t, n2 = re.subn(r'<p class="lede">.*?</p>', lambda m: '<p class="lede">%s</p>' % g['lede'], t, count=1, flags=re.S)
    t, n3 = re.subn(r'<p class="byline">.*?</p>', lambda m: '<p class="byline">By Mitch, owner of LocksMitch · Updated %s</p>' % g.get('updated', 'January 2027'), t, count=1)
    if (n, n2, n3) != (1, 1, 1):
        raise SystemExit('template changed: hero')
    if g['svc'] not in SVC:
        raise SystemExit('svc must be one of ' + ', '.join(SVC))
    t = sub1(t, '/book/?svc=spare', '/book/?svc=' + g['svc'], 'book link')
    t = sub1(t, 'value="Spare key" checked>', 'value="Spare key">', 'radio')
    t, n = re.subn(r'(id="%s" value="[^"]*")>' % SVC[g['svc']], r'\1 checked>', t)
    if n != 1:
        raise SystemExit('template changed: radio ' + g['svc'])
    if 'car-key-broke' in t.split('<article', 1)[0] or 'Car key broke' in t.split('<article', 1)[0]:
        raise SystemExit('template text left in the head of ' + g['slug'])
    return t


def add_once(path, marker, find_after, new_line):
    """Insert new_line after the last line that contains find_after, unless marker is already in the file."""
    s = read(path)
    if marker in s:
        return False
    lines = s.split('\n')
    idx = max(i for i, l in enumerate(lines) if find_after in l)
    lines.insert(idx + 1, new_line)
    open(path, 'w', encoding='utf-8').write('\n'.join(lines))
    return True


def lists(g):
    esc = lambda x: html.escape(x, quote=True)
    slug, url = g['slug'], '%s/guides/%s/' % (SITE, g['slug'])
    idx = os.path.join(ROOT, 'guides', 'index.html')
    card = '        <a class="guide-card" href="/guides/%s/"><h3>%s</h3><p>%s</p><span class="more">Read the guide</span></a>' % (slug, esc(g['card_h']), esc(g['card_p']))
    add_once(idx, 'href="/guides/%s/"' % slug, '<a class="guide-card"', card)
    s = read(idx)
    if url not in s.split('</head>')[0]:
        m = re.search(r'<script type="application/ld\+json">(\{"@context": "https://schema.org", "@type": "CollectionPage".*?)</script>', s, re.S)
        d = json.loads(m.group(1))
        d['hasPart'].append({"@type": "Article", "headline": html.unescape(g['title']), "url": url})
        s = s[:m.start(1)] + json.dumps(d, ensure_ascii=False) + s[m.end(1):]
        open(idx, 'w', encoding='utf-8').write(s)
    add_once(os.path.join(ROOT, 'sitemap.xml'), '<loc>%s</loc>' % url, '<loc>%s/guides/' % SITE,
             '  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq></url>' % (url, g.get('modified', g['published'])))
    add_once(os.path.join(ROOT, 'llms.txt'), '(%s)' % url, '](%s/guides/' % SITE, '- [%s](%s)' % (html.unescape(g['title']), url))


def main():
    only = sys.argv[1:]
    guides = [parse(p) for p in sorted(glob.glob(os.path.join(SRC, '*.html')))]
    labels = old_labels()
    labels.update({g['slug']: g['side'] for g in guides})
    for g in guides:
        if only and g['slug'] not in only:
            continue
        page = build(g, labels)
        out = os.path.join(ROOT, 'guides', g['slug'], 'index.html')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        if not os.path.exists(out) or read(out) != page:
            open(out, 'w', encoding='utf-8').write(page)
            print('written:', g['slug'])
        lists(g)
    print('guides in sources:', len(guides))


main()
