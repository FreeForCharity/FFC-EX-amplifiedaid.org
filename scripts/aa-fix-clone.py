#!/usr/bin/env python3
"""Fixes for the amplifiedaid.org static copy (run on public/, idempotent).

Live-site problems found in the 2026-12-14 review, fixed here so the GitHub
Pages copy works without the old server:

- Two articles were saved from a logged-in WordPress admin view (admin bar,
  "Logged in as", comment form, old Divi header/footer, a Forminator quiz that
  needs the WordPress server). They are rebuilt in the site's own article shell
  (same header/footer as the other articles) with their real text and images.
- The About page contact form posted to a PHP script on the old server; it is
  replaced by an email button.
- The About page had no menu on phones; a MENU button is added.
- Google Fonts are self-hosted (assets/fonts/fonts.css).
- Cloudflare challenge / email-decode leftovers are removed.
- "Powered by InterServer" is removed (the FFC strip says "Supported by").
- Every footer gets a Policies link; the Amazon Music tile points at a
  search for the artist instead of Amazon's profile chooser.

    python3 scripts/aa-fix-clone.py [public_dir]
"""
import html
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else 'public'
SHELL = 'articles/live-aid-to-lost-momentum/index.html'
MARK = 'data-aa-fixed'


def rd(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()


def wr(p, s):
    with open(os.path.join(ROOT, p), 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)


def pages():
    out = []
    for d, _, files in os.walk(ROOT):
        rel = os.path.relpath(d, ROOT)
        if rel.split(os.sep)[0] in ('_next', 'assets', 'cdn-cgi', 'includes', 'Images', 'Svgs'):
            continue
        for f in files:
            if f == 'index.html':
                out.append(os.path.normpath(os.path.join(rel, f)))
    return out


def prefix(p):
    depth = p.count('/')
    return '../' * depth if depth else './'


# ---------------------------------------------------------------- articles
def clean_wp_content(seg):
    seg = re.sub(r'<script.*?</script>|<style.*?</style>|<noscript.*?</noscript>', '', seg, flags=re.S)
    seg = re.sub(r'<!--.*?-->', '', seg, flags=re.S)

    def img(m):
        tag = m.group(0)
        src = re.search(r'src="([^"]+)"', tag)
        alt = re.search(r'alt="([^"]*)"', tag)
        if not src:
            return ''
        name = src.group(1).split('?')[0].rsplit('/', 1)[1].lower()
        return f'<img src="../../assets/images/articles/{name}" alt="{alt.group(1) if alt else ""}" loading="lazy">'

    seg = re.sub(r'<img\b[^>]*>', img, seg)
    seg = re.sub(r'<(/?)(div|span|section|figure|figcaption)\b[^>]*>', '', seg)
    seg = re.sub(r'\s(class|id|style|data-[\w-]+|decoding|fetchpriority|sizes|srcset|width|height)="[^"]*"', '', seg)
    seg = re.sub(r'<p>\s*</p>', '', seg)
    seg = re.sub(r'\n\s*\n+', '\n', seg)
    return seg.strip()


def article_page(shell, title, eyebrow, subtitle, intro, body):
    i = shell.index('<main')
    j = shell.index('</main>') + len('</main>')
    main = f'''<main id="main" {MARK}="1">
    <section class="article-hero">
      <div class="page">
        <p class="eyebrow">{eyebrow}</p>
        <h1>{title}</h1>
        <p class="article-subtitle">{subtitle}</p>
        <p class="article-intro">{intro}</p>
      </div>
    </section>
    <section class="article-shell">
      <div class="page">
        <div class="embed-card aa-article-body">
{body}
        </div>
        <div class="article-actions">
          <a class="btn btn-outline" href="../../articles/">Back to Articles</a>
        </div>
      </div>
    </section>
  </main>'''
    out = shell[:i] + main + shell[j:]
    out = re.sub(r'<title>[^<]*</title>', f'<title>{html.escape(html.unescape(title))} | Amplified Aid</title>', out, count=1)
    style = '''<style id="aa-article-body">
.aa-article-body{padding:clamp(1.25rem,4vw,2.5rem);line-height:1.75;color:var(--text,#263149)}
.aa-article-body h2,.aa-article-body h3{font-family:"Montserrat",sans-serif;color:var(--ink,#10162f);margin:1.6em 0 .5em}
.aa-article-body img{max-width:100%;height:auto;border-radius:18px;margin:1.25rem auto}
.aa-article-body a{color:var(--blue,#155dff);text-decoration:underline}
.aa-article-body ul,.aa-article-body ol{padding-left:1.25rem}
</style>'''
    if 'id="aa-article-body"' not in out:
        out = out.replace('</head>', style + '\n</head>', 1)
    return out


def rebuild_articles():
    shell = rd(SHELL)
    # Article 2: "Welcome to Amplified Aid: Making Content to End Hunger"
    p = 'articles/making-content-to-end-hunger/index.html'
    h = rd(p)
    if MARK not in h:
        i = h.index('class="entry-content"')
        i = h.index('>', i) + 1
        j = h.find('<div class="et_post_meta_wrapper">', i)
        if j < 0:
            j = h.index('id="comment-wrap"', i)
        body = clean_wp_content(h[i:j])
        body = re.sub(r'(</?)(?:div)\b[^>]*>', '', body)
        wr(p, article_page(shell,
                           'Welcome to Amplified Aid: Making Content to End Hunger',
                           'Amplified Aid Archives',
                           'March 8, 2025 &middot; Initiatives',
                           'Why ending hunger takes collective action, and how music, media and community turn creativity into impact.',
                           body))
    # Article 4: Meet The Fam Quiz (Forminator quiz needs the WordPress server)
    p = 'articles/meet-the-fam-quiz/index.html'
    h = rd(p)
    if MARK not in h:
        body = '''<h2>Meet the Global Famine Family</h2>
<img src="../../assets/images/articles/global-famine-fam-9-overload-octuplets-1024x1024.png" alt="The Global Famine Family" loading="lazy">
<p>Do you know the causes of global hunger? The Global Famine Family puts a face on each one: conflict, climate shocks, poverty, food waste, inequality and more.</p>
<p>Our interactive quiz is being rebuilt for the new site. Until it is back, meet the whole family and the stories behind them on the WAOW page.</p>
<p><a class="btn btn-primary" href="../../waow/">Meet the family on WAOW</a></p>'''
        wr(p, article_page(shell, 'Meet The Fam Quiz', 'Amplified Aid Archives',
                           'March 9, 2025 &middot; Hunger &amp; Food Security',
                           'Do you know the causes of global hunger? Meet the Global Famine Family.', body))


def add_article_banner():
    """The live post showed its LinkedIn header banner as the featured image (round 2 review)."""
    p = 'articles/making-content-to-end-hunger/index.html'
    h = rd(p)
    if 'li-article-header-banner' not in h and '<div class="embed-card aa-article-body">' in h:
        img = ('<img src="../../assets/images/articles/li-article-header-banner-1080x675.png" '
               'alt="Welcome to Amplified Aid: Making Content to End Hunger" width="1080" height="675">')
        h = h.replace('<div class="embed-card aa-article-body">', '<div class="embed-card aa-article-body">\n' + img, 1)
        wr(p, h)


# ---------------------------------------------------------------- about
MENU_CSS = '''<style id="aa-phone-menu">
.aa-menu-toggle{display:none;border:0;background:transparent;font-family:"Montserrat",sans-serif;font-weight:900;letter-spacing:.12em;color:var(--blue-2,#0596ff);font-size:.9rem;padding:.75rem;cursor:pointer}
.aa-mobile-menu{display:none}
.aa-mobile-menu.is-open{display:block;border-top:1px solid rgba(16,22,47,.08);background:#fff}
.aa-mobile-menu a{display:block;padding:1rem 0;border-bottom:1px solid rgba(16,22,47,.08);font-family:"Montserrat",sans-serif;font-weight:800;text-transform:uppercase;color:var(--blue-2,#0596ff)}
@media (max-width:979px){.aa-menu-toggle{display:block}}
@media (min-width:980px){.aa-mobile-menu,.aa-mobile-menu.is-open{display:none}}
</style>'''

MENU_JS = '''<script id="aa-phone-menu-js">
(function(){var b=document.querySelector('.aa-menu-toggle'),m=document.getElementById('aa-mobile-menu');if(!b||!m)return;
b.addEventListener('click',function(){var o=m.classList.toggle('is-open');b.setAttribute('aria-expanded',String(o));});
m.querySelectorAll('a').forEach(function(a){a.addEventListener('click',function(){m.classList.remove('is-open');b.setAttribute('aria-expanded','false');});});})();
</script>'''


def fix_about():
    p = 'about/index.html'
    h = rd(p)
    if 'aa-menu-toggle' not in h:
        m = re.search(r'(<nav class="nav-links" aria-label="Primary navigation">.*?</nav>)\s*</div>', h, re.S)
        if m:
            links = re.findall(r'<a [^>]*>[^<]*</a>', m.group(1))
            btn = '<button class="aa-menu-toggle" type="button" aria-expanded="false" aria-controls="aa-mobile-menu">MENU</button>'
            mob = '<nav id="aa-mobile-menu" class="aa-mobile-menu" aria-label="Mobile primary navigation"><div class="page">' + ''.join(links) + '</div></nav>'
            h = h[:m.end(1)] + btn + h[m.end(1):]
            k = h.index('</header>')
            h = h[:k] + mob + h[k:]
            h = h.replace('</head>', MENU_CSS + '\n</head>', 1)
            h = h.replace('</body>', MENU_JS + '\n</body>', 1)
    # contact form -> email button (the PHP handler does not exist on Pages)
    if 'contact-handler.php' in h:
        i = h.index('<form')
        i = h.rfind('<form', 0, h.index('contact-handler.php') + 1)
        j = h.index('</form>', i) + len('</form>')
        repl = '''<div class="aa-contact-email" style="text-align:center;padding:1.5rem 0">
  <p style="margin:0 0 1rem">Send us a note about collaboration, media, music, volunteer ideas, local hunger relief, or questions about the project.</p>
  <p style="margin:0 0 1.25rem"><a class="btn btn-primary" href="mailto:support@amplifiedaid.org?subject=Amplified%20Aid%20website%20inquiry">Email support@amplifiedaid.org</a></p>
  <p style="margin:0;font-size:.9rem;opacity:.8">Opens your email app. We read every message.</p>
</div>'''
        h = h[:i] + repl + h[j:]
        # status script that read ?sent=true from the old handler
        h = re.sub(r'<script>\s*const params = new URLSearchParams\(window\.location\.search\);.*?</script>', '', h, flags=re.S)
    wr(p, h)


# ---------------------------------------------------------------- all pages
CF_CHALLENGE = re.compile(r'<script>\(function\(\)\{function c\(\)\{var b=a\.contentDocument.*?</script>', re.S)
EMAIL_DECODE = re.compile(r'<script[^>]*email-decode\.min\.js[^>]*></script>')
GFONTS_LINK = re.compile(r'<link[^>]*fonts\.googleapis\.com/css2[^>]*>')
PRECONNECT = re.compile(r'<link[^>]*rel="preconnect"[^>]*fonts\.(googleapis|gstatic)\.com[^>]*>|<link[^>]*fonts\.(googleapis|gstatic)\.com[^>]*rel="preconnect"[^>]*>')
POWERED = re.compile(r'\s*<a [^>]*interserver\.net[^>]*>\s*Powered by InterServer\.?\s*</a>')


def fix_all():
    for p in pages():
        h = rd(p)
        o = h
        pre = prefix(p)
        h = CF_CHALLENGE.sub('', h)
        h = EMAIL_DECODE.sub('', h)
        h = PRECONNECT.sub('', h)
        if GFONTS_LINK.search(h):
            h = GFONTS_LINK.sub(f'<link rel="stylesheet" href="{pre}assets/fonts/fonts.css">', h, count=1)
            h = GFONTS_LINK.sub('', h)
        h = POWERED.sub('', h)
        h = h.replace('https://music.amazon.com/identity/who-is-listening',
                      'https://music.amazon.com/search/amplified%20aid')
        # Policies link in the site footer nav
        m = re.search(r'(<footer\b.*?<nav\b[^>]*>)(.*?)(</nav>)', h, re.S)
        if m and 'policies/' not in m.group(2):
            h = h[:m.end(2)] + f' <a href="{pre}policies/">Policies</a>\n      ' + h[m.end(2):]
        if h != o:
            wr(p, h)


def fix_copyright_overflow():
    # copyright: long words in main; terms-of-use: footer grid items had no min-width
    for p in ('copyright/index.html', 'terms-of-use/index.html'):
        h = rd(p)
        if 'id="aa-no-overflow"' not in h:
            h = h.replace('</head>', '<style id="aa-no-overflow">html,body{overflow-x:hidden}main *{overflow-wrap:break-word}.footer-row>*{min-width:0}.footer-row .nav-links{flex-wrap:wrap}</style>\n</head>', 1)
            wr(p, h)


def fix_phone_menus():
    """Live pages show a dead 'Menu' label on phones (nav-links are display:none there).
    Give every such page the About page's working menu. copyright and terms-of-use also
    never close <header>, so <main> ends up inside the header bar; close it first."""
    for p in pages():
        h = rd(p)
        o = h
        if '<header' in h and '</header>' not in h and '<main' in h:
            h = h.replace('<main', '</div></header>\n<main', 1)
        if 'mobile-note' in h and 'aa-menu-toggle' not in h:
            m = re.search(r'(<nav class="nav-links" aria-label="Primary navigation">.*?</nav>)', h, re.S)
            if m and '</header>' in h:
                links = re.findall(r'<a [^>]*>[^<]*</a>', m.group(1))
                btn = '<button class="aa-menu-toggle" type="button" aria-expanded="false" aria-controls="aa-mobile-menu">MENU</button>'
                mob = '<nav id="aa-mobile-menu" class="aa-mobile-menu" aria-label="Mobile primary navigation"><div class="page">' + ''.join(links) + '</div></nav>'
                h = re.sub(r'<span class="mobile-note">Menu</span>', '', h, count=1)
                h = h[:m.end(1)] + btn + h[m.end(1):]
                k = h.index('</header>')
                h = h[:k] + mob + h[k:]
                h = h.replace('</head>', MENU_CSS + '\n</head>', 1)
                h = h.replace('</body>', MENU_JS + '\n</body>', 1)
        # long words in big headings (e.g. 'Indemnification') push phones sideways
        if 'id="aa-wrap"' not in h and '</head>' in h:
            h = h.replace('</head>', '<style id="aa-wrap">h1,h2,h3{overflow-wrap:break-word;hyphens:auto}</style>\n</head>', 1)
        # policies page typo: hides the desktop nav at >=980px instead of showing it
        h = h.replace('@media(min-width:980px){.nav-links,.desktop-cta{display:none}', '@media(min-width:980px){.nav-links,.desktop-cta{display:flex}')
        if h != o:
            wr(p, h)


def fix_manifest():
    """The live site.webmanifest has an empty name and root-absolute icon paths (dead on
    github.io), and the template forbids public/site.webmanifest. Move it to
    assets/amplified-aid.webmanifest with the charity name and manifest-relative icons."""
    import json
    src = os.path.join(ROOT, 'site.webmanifest')
    dst = os.path.join(ROOT, 'assets', 'amplified-aid.webmanifest')
    if os.path.exists(src):
        m = json.load(open(src))
        m['name'] = m['short_name'] = 'Amplified Aid'
        for i in m.get('icons', []):
            i['src'] = '..' + i['src'] if i['src'].startswith('/') else i['src']
        json.dump(m, open(dst, 'w'), indent=2)
        os.remove(src)
    for p in pages():
        h = rd(p)
        if 'site.webmanifest' in h:
            wr(p, h.replace(prefix(p) + 'site.webmanifest', prefix(p) + 'assets/amplified-aid.webmanifest'))


CSP = ("default-src 'self' https: data: blob:; script-src 'self' 'unsafe-inline' https:; "
       "style-src 'self' 'unsafe-inline' https:; img-src 'self' data: blob: https:; "
       "font-src 'self' data: https:; frame-src https:; connect-src 'self' https:; "
       "object-src 'none'; base-uri 'self'; form-action 'self' mailto:")


def fix_head_meta():
    """Heads the FFC post-deploy smoke check expects (CSP, referrer, OG/Twitter, manifest),
    plus Privacy and Cookie Policy links in the FFC footer strip (the site has both pages)."""
    for p in pages():
        h = rd(p)
        o = h
        pre = prefix(p)
        add = []
        if not re.search(r'<meta[^>]+http-equiv=["\']Content-Security-Policy', h, re.I):
            add.append(f'<meta http-equiv="Content-Security-Policy" content="{CSP}">')
        if not re.search(r'<meta[^>]+name=["\']referrer["\']', h, re.I):
            add.append('<meta name="referrer" content="strict-origin-when-cross-origin">')
        if not re.search(r'<meta[^>]+name=["\']theme-color["\']', h, re.I):
            add.append('<meta name="theme-color" content="#ffffff">')
        t = re.search(r'<title>([^<]*)</title>', h)
        title = html.escape(html.unescape(t.group(1)), quote=True) if t else 'Amplified Aid'
        d = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content="([^"]*)"', h, re.I)
        desc = d.group(1) if d else 'Amplified Aid: music and media that raise awareness to end hunger.'
        url = 'https://amplifiedaid.org/' + (os.path.dirname(p) + '/' if os.path.dirname(p) else '')
        if not re.search(r'property=["\']og:title', h):
            add += [f'<meta property="og:title" content="{title}">',
                    f'<meta property="og:description" content="{desc}">',
                    '<meta property="og:type" content="website">',
                    f'<meta property="og:url" content="{url}">',
                    '<meta property="og:image" content="https://amplifiedaid.org/assets/images/amplified-aid.png">']
        if not re.search(r'name=["\']twitter:card', h):
            add.append('<meta name="twitter:card" content="summary_large_image">')
        if not re.search(r'<link[^>]+rel=["\']manifest', h):
            add.append(f'<link rel="manifest" href="{pre}assets/amplified-aid.webmanifest">')
        if add and '<head>' in h:
            h = h.replace('<head>', '<head>\n' + '\n'.join(add), 1)
        m = re.search(r'(<footer id="ffc-standard-footer".*?<nav aria-label="Policies"[^>]*>)', h, re.S)
        if m and 'privacy-policy/' not in h[m.end():m.end() + 2000]:
            st = 'style="color:inherit;text-decoration:underline;margin:0 .5em"'
            links = (f'<a href="{pre}privacy-policy/" {st}>Privacy Policy</a>'
                     f'<a href="{pre}cookie-policy/" {st}>Cookie Policy</a>')
            h = h[:m.end()] + links + h[m.end():]
        if h != o:
            wr(p, h)


if __name__ == '__main__':
    fix_manifest()
    rebuild_articles()
    add_article_banner()
    fix_about()
    fix_phone_menus()
    fix_all()
    fix_copyright_overflow()
    fix_head_meta()
    print('aa-fix-clone: done')
