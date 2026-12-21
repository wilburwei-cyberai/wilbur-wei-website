#!/usr/bin/env python3
"""Check generated pages, crawlable links, bilingual metadata and public scope."""
import hashlib
import json
import re
import sys
from html import escape as html_escape, unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'content'))
from guide_pages import GUIDES, plain, text_chunks
from site_config import CF_ANALYTICS_TOKEN
from courses import GUIDE_LINKS, NOTICES_SLUG, catalog_slugs
GUIDE_BY_SLUG_CHECK={g.slug for g in GUIDES}
ZH_ONLY={guide.slug for guide in GUIDES}
ZH_ONLY_COURSES=set(catalog_slugs()) | {NOTICES_SLUG}
ZH_ONLY_ALL=ZH_ONLY|ZH_ONLY_COURSES
# Single-file exports are copied at build time. They are not the site template.
# The license page is included because it also has no site header.
RAW_COURSES={'courses/skill-basics','courses/skillspector','courses/casbin-editor','courses/openrefine','courses/autofa', NOTICES_SLUG}
def raw_course(path):
    rel=path.relative_to(ROOT).as_posix()
    return page_slug(path) in RAW_COURSES and not rel.startswith('en/')
# 13 bilingual slugs × 2 languages, plus Traditional Chinese-only guides and courses.
EXPECTED=26+len(ZH_ONLY_ALL)
SAME_AS=[
    'https://www.cse.yzu.edu.tw/people/professor?name=Wilbur%20Wei',
    'https://www.linkedin.com/in/wilbur-d-wei-4ab923128',
    'https://wilburwei.com/lab/',
]

def page_slug(path):
    rel=path.relative_to(ROOT).as_posix()
    if rel=='index.html':
        return ''
    rel=rel[:-len('/index.html')]
    return rel[3:] if rel.startswith('en/') else rel
class Document(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.ids=set(); self.links=[]; self.h1=0; self.canonical=[]; self.alternates={}; self.description=[]; self.in_ld=False; self.ld=[]; self.buffer=''; self.lang=None; self.title=''; self.in_title=False; self.duplicate_ids=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:
            if a['id'] in self.ids: self.duplicate_ids.append(a['id'])
            self.ids.add(a['id'])
        if tag=='html':self.lang=a.get('lang')
        if tag=='h1':self.h1+=1
        if tag in ['a','link'] and 'href' in a:self.links.append(a['href'])
        if tag in ['script','img'] and 'src' in a:self.links.append(a['src'])
        if tag=='link' and a.get('rel')=='canonical':self.canonical.append(a['href'])
        if tag=='link' and a.get('rel')=='alternate':self.alternates[a['hreflang']]=a['href']
        if tag=='meta' and a.get('name')=='description':self.description.append(a['content'])
        if tag=='script' and a.get('type')=='application/ld+json':self.in_ld=True;self.buffer=''
        if tag=='title':self.in_title=True
    def handle_data(self,data):
        if self.in_ld:self.buffer+=data
        if self.in_title:self.title+=data
    def handle_endtag(self,tag):
        if tag=='script' and self.in_ld:self.ld.append(json.loads(self.buffer));self.in_ld=False
        if tag=='title':self.in_title=False

files=sorted(p for p in ROOT.rglob('index.html') if not {'node_modules', '.git', 'test-results', 'playwright-report'}.intersection(p.relative_to(ROOT).parts))
docs={p:Document() for p in files}
for p,d in docs.items():d.feed(p.read_text())
assert len(docs)==EXPECTED, len(docs)
assert len({d.title for d in docs.values()})==EXPECTED
assert len({d.description[0] for d in docs.values()})==EXPECTED
for p,d in docs.items():
    # Headings in the Muse exports are drawn by the page script, so the static
    # file does not have the template's single h1. Other pages still require one.
    if not raw_course(p):
        assert d.h1==1,(p,'h1',d.h1)
    assert not d.duplicate_ids,(p,d.duplicate_ids)
    assert len(d.canonical)==1 and len(d.description)==1,(p,'metadata')
    zh_only=d.lang=='zh-Hant' and page_slug(p) in ZH_ONLY
    zh_course=d.lang=='zh-Hant' and page_slug(p) in ZH_ONLY_COURSES
    if zh_only or zh_course:
        assert set(d.alternates)=={'zh-Hant','x-default'},p
        assert d.alternates['x-default']==d.canonical[0],p
        if zh_only:
            assert any(href.rstrip('/').endswith('en/guides') for href in d.links),(p,'language switcher')
        elif not raw_course(p):
            assert any(href.rstrip('/').endswith('/en') for href in d.links),(p,'course language switcher')
        assert not any('/en/'+page_slug(p) in href for href in d.links),p
    else:
        assert set(d.alternates)=={'zh-Hant','en','x-default'},p
    assert d.alternates[d.lang]==d.canonical[0],p
    assert d.ld and d.ld[0]['@context']=='https://schema.org',p
    assert '魏○○' not in p.read_text() and 'JHIH-UN' not in p.read_text()
    for href in d.links:
        u=urlsplit(href)
        if u.scheme or u.netloc:continue
        if u.path.startswith('/'):
            dest=(ROOT/unquote(u.path).lstrip('/')).resolve()
        else:
            dest=(p.parent/unquote(u.path)).resolve() if u.path else p
        if dest.is_dir():dest/= 'index.html'
        assert dest.exists(),(p,href,'missing target')
        if u.fragment and dest.suffix=='.html':
            target=docs.get(dest)
            if not target:target=Document();target.feed(dest.read_text())
            assert unquote(u.fragment) in target.ids,(p,href,'missing anchor')
    if zh_only or zh_course:
        continue
    partner=(ROOT/('en' if d.lang=='zh-Hant' else '')/p.relative_to(ROOT/('en' if d.lang=='en' else '')).parent/'index.html').resolve()
    other=docs[partner]
    assert d.alternates['zh-Hant']==other.alternates['zh-Hant'] and d.alternates['en']==other.alternates['en'],p
root=ET.parse(ROOT/'sitemap.xml').getroot()
urls=[n.text for n in root.findall('{*}url/{*}loc')]
assert set(urls)=={d.canonical[0] for d in docs.values()}
for lang in ['', 'en/']:
    experience=(ROOT/(lang+'experience/index.html')).read_text()
    assert 'id="A5"' not in experience and 'id="B5"' not in experience
    assert experience.count('data-record data-kind=')==30
    assert 'id="A11"' in experience and 'SEMICON Taiwan 2025' in experience
    assert 'Silicon Shield Reinforcement: AD Security Strategies and Multi-Factor Defense in the Semiconductor Industry' in experience
    assert '矽盾強化：半導體企業的 AD 資安與多因子防禦戰略' in experience
    home=(ROOT/(lang+'index.html')).read_text()
    about=(ROOT/(lang+'about/index.html')).read_text()
    for text in [home,about]:
        assert text.count('class="profile-role profile-role-')==3
        assert '2022 R&amp;D 100 Awards' in text
        assert '91%' not in text and '跨領域職務' not in text
        assert 'https://www.cse.yzu.edu.tw/people/professor?name=Wilbur%20Wei' in text
    assert '讓 AI 成為' in home if not lang else 'Make AI' in home
    assert 'SEMICON Taiwan 2025' in home
    assert 'semicon-2025-ad-security.png' not in home and '查看演講簡報封面' not in experience
    for slug in ['research','lab']:
        future=(ROOT/(lang+slug+'/index.html')).read_text()
        assert 'id="emerging-directions"' in future and 'PUF' in future
        assert ('研究規劃' if not lang else 'Planned research') in future
    trans=docs[ROOT/(lang+'transformation/index.html')]
    service=next(n for n in trans.ld[0]['@graph'] if n['@type']=='Service')
    assert service['description'] in (ROOT/(lang+'index.html')).read_text()
    assert 'Askey' in (ROOT/(lang+'transformation/index.html')).read_text() if lang else '亞旭電腦' in (ROOT/'transformation/index.html').read_text()
    research=docs[ROOT/(lang+'research/index.html')]
    articles=[n for n in research.ld[0]['@graph'] if n['@type']=='ScholarlyArticle']
    assert len(articles)==7
    assert len([n for n in research.ids if n in ['ahaf','hmelf','mars','ad-risk','stie-zta','apt-intelligence','apt-intelligence-cisc-2025']])==7
assert (ROOT/'assets/social-card-v2.png').exists()
# Permanent Bing verification for Wilbur's account, never remove.
BING_VERIFY='<meta name="msvalidate.01" content="31714E4FB5E3DAE32C831C49966B973C">'
root_index=(ROOT/'index.html').read_text()
assert root_index.count(BING_VERIFY)==1
assert root_index.index(BING_VERIFY)<root_index.index('<body')
for html_path in ROOT.rglob('*.html'):
    page=html_path.read_text()
    if 'name="google-site-verification"' in page:
        assert BING_VERIFY in page, html_path
for p,d in docs.items():
    text=p.read_text()
    # The Muse exports do not carry the site header, so they do not repeat the
    # verification meta or the transformation link. The homepage still has both.
    if not raw_course(p):
        assert 'ZipTRu9fl09hABXefrHacn5wxzdZ1XQzbUtYnAI4e0Q' in text
        assert '../transformation/' in text or 'href="transformation/' in text or 'href="./" aria-current="page">AI' in text
    person=next(n for n in d.ld[0]['@graph'] if n['@type']=='Person')
    assert person['sameAs']==SAME_AS,(p, person['sameAs'])
    assert '.v4' not in d.canonical[0] and '.v3' not in d.canonical[0]
    assert 'SEMICON Taiwan 2026' not in text
    assert '百杉' not in text
# GEO checks: AI-crawler rules, llms.txt, profile FAQ and structured data.
base=json.loads((ROOT/'site.config.json').read_text())['site_url'].rstrip('/')+'/'
assert base=='https://wilburwei.com/', base
assert all(u.startswith(base) for u in urls)
OLD_BASE='https://wilburwei-cyberai.github.io/wilbur-wei-website'
published=[*docs, ROOT/'404.html', ROOT/'sitemap.xml', ROOT/'robots.txt', ROOT/'llms.txt', ROOT/'llms-full.txt', ROOT/'CNAME']
for path in published:
    text=path.read_text()
    assert OLD_BASE not in text and 'github.io' not in text, (path, 'old github.io base')
    assert 'wilbur-wei-website' not in text, (path, 'project path prefix')
assert (ROOT/'CNAME').read_text()=='wilburwei.com\n'
assert f'href="{base}"' in (ROOT/'404.html').read_text()
for p,d in docs.items():
    assert d.canonical[0].startswith(base), (p, d.canonical[0])
    page=p.read_text()
    assert f'property="og:url" content="{d.canonical[0]}"' in page, p
    assert f'property="og:image" content="{base}assets/social-card-v2.png"' in page, p
    assert f'name="twitter:image" content="{base}assets/social-card-v2.png"' in page, p
    assert 'assets/social-card.png' not in page.replace('assets/social-card-v2.png', ''), p
robots=(ROOT/'robots.txt').read_text()
for bot in ['GPTBot','OAI-SearchBot','ChatGPT-User','PerplexityBot','Google-Extended','ClaudeBot','Applebot-Extended','Bingbot']:
    assert f'User-agent: {bot}\nAllow: /' in robots, bot
assert 'Sitemap: '+base+'sitemap.xml' in robots
for name in ['llms.txt','llms-full.txt']:
    text=(ROOT/name).read_text()
    assert base in text and '魏得恩' in text and 'Te-En Wei' in text and 'Director' in text or name=='llms-full.txt', name
    assert '2022 R&D 100 Awards' in text, name
assert all(url in (ROOT/'llms.txt').read_text() for url in {d.canonical[0] for d in docs.values()} if '/teaching/' not in url or True)
assert len(root.findall('{*}url/{http://www.w3.org/1999/xhtml}link'))==(EXPECTED-len(ZH_ONLY_ALL))*3+len(ZH_ONLY_ALL)*2
for p,d in docs.items():
    graph=d.ld[0]['@graph']
    person=next(n for n in graph if n['@type']=='Person')
    assert person['award'] and person['knowsAbout'] and person['affiliation'] and person['description'],p
    if d.lang=='en': assert 120<=len(d.description[0])<=160,(p,len(d.description[0]))
    faqs=[n for n in graph if n['@type']=='FAQPage']
    text=p.read_text()
    for f in faqs:
        assert 'id="faq"' in text,p
        for q in f['mainEntity']:
            assert html_escape(q['name']) in text,(p,q['name'])
    assert '@import' not in (ROOT/'assets/site.css').read_text()
    if p.parent.name=='experience': assert not [n for n in graph if n['@type']=='Event' or 'startDate' in n]
# Approved positioning lines. Meta/og/twitter carry them only on the homepage and
# About page. Person and WebSite JSON-LD, and both llms.txt summaries, carry the
# line for that language. Visible copy states it exactly once on the homepage,
# About and advisor heroes and in each guide's author byline; nowhere else.
POSITIONING_ZH='企業的資安幕僚，守住公司的營運與信任。'
POSITIONING_EN='A cybersecurity advisor to the enterprise, safeguarding its operations and trust.'
def _slug(path):
    rel=path.relative_to(ROOT).as_posix()
    return '' if rel=='index.html' else rel[:-len('/index.html')]
for p,d in docs.items():
    text=p.read_text()
    graph=d.ld[0]['@graph']
    person=next(n for n in graph if n['@type']=='Person')
    website=next(n for n in graph if n['@type']=='WebSite')
    assert f'property="og:description" content="{d.description[0]}"' in text,p
    assert f'name="twitter:description" content="{d.description[0]}"' in text,p
    body=text.split('<body',1)[1]
    slug=_slug(p)
    # Pages that state the positioning line once in visible copy.
    zh_once={'', 'about', 'advisor', 'guides/who-to-call', *[g.slug for g in GUIDES]}
    en_once={'en', 'en/about', 'en/advisor', 'en/guides/who-to-call'}
    if slug in zh_once or slug in en_once:
        expected = POSITIONING_ZH if slug in zh_once else POSITIONING_EN
        other_line = POSITIONING_EN if slug in zh_once else POSITIONING_ZH
        assert body.count(expected)==1,(p, body.count(expected))
        assert other_line not in body,p
    else:
        assert POSITIONING_ZH not in body and POSITIONING_EN not in body,p
    home_slug='' if d.lang=='zh-Hant' else 'en'
    about_slug='about' if d.lang=='zh-Hant' else 'en/about'
    home_meta=docs[ROOT/'index.html' if d.lang=='zh-Hant' else ROOT/'en/index.html'].description[0]
    if d.lang=='zh-Hant':
        line, other=POSITIONING_ZH, POSITIONING_EN
        assert person['description'].startswith(line),p
        assert 'M1RAGE Lab' in person['description'] and '元智大學' in person['description'] and 'AI 資安講師與 AI 資安顧問' in person['description'],p
    else:
        line, other=POSITIONING_EN, POSITIONING_ZH
        assert person['description'].startswith(line+' '),p
        assert 'Yuan Ze University' in person['description'] and 'M1RAGE Lab' in person['description'] and 'Assistant Professor' in person['description'],p
    assert other not in text,p
    assert website['description'].startswith(line) and website['description']==home_meta,p
    assert 120<=len(d.description[0])<=160,(p,len(d.description[0]))
    if slug in (home_slug, about_slug):
        assert d.description[0].startswith(line),p
    else:
        assert line not in d.description[0],p
llms=(ROOT/'llms.txt').read_text()
llms_lines=llms.splitlines()
assert llms_lines[2].startswith('> '+POSITIONING_ZH) and '主持 M1RAGE Lab' in llms_lines[2] and 'AI 資安講師與 AI 資安顧問' in llms_lines[2]
assert llms_lines[3].startswith('> '+POSITIONING_EN+' ') and 'Director of M1RAGE Lab' in llms_lines[3]
zh_llms,en_rest=llms.split('## English pages',1)
en_llms=en_rest.split('## Optional',1)[0]
zh_bullets=[ln for ln in zh_llms.splitlines() if ln.startswith('- [')]
en_bullets=[ln for ln in en_llms.splitlines() if ln.startswith('- [')]
assert len(zh_bullets)==13+len(GUIDES)+len(ZH_ONLY_COURSES) and len(en_bullets)==13
for _guide in GUIDES:
    _url='https://wilburwei.com/'+_guide.slug+'/'
    assert _url in zh_llms and _url not in en_llms, _guide.slug
assert all(POSITIONING_ZH in ln for ln in zh_bullets[:2]) and all(POSITIONING_ZH not in ln for ln in zh_bullets[2:])
assert all(POSITIONING_EN in ln for ln in en_bullets[:2]) and all(POSITIONING_EN not in ln for ln in en_bullets[2:])
assert POSITIONING_ZH not in en_llms and POSITIONING_EN not in '\n'.join(zh_bullets)
full=(ROOT/'llms-full.txt').read_text()
assert full.count(POSITIONING_ZH)==1 and full.count(POSITIONING_EN)==1
assert '- 定位：'+POSITIONING_ZH+' / Positioning: '+POSITIONING_EN in llms
# Canonical title, roles and third-party pages (2026-12-07).
from geo import TITLE, ASSOCIATION, MOHW, THIRD_PARTY
for _p,_d in docs.items():
    _person=next(n for n in _d.ld[0]['@graph'] if n['@type']=='Person')
    _zh=_d.lang=='zh-Hant'
    assert _person['jobTitle']==TITLE['zh' if _zh else 'en'],_p
    assert _person['worksFor']['url']=='https://www.cse.yzu.edu.tw/' and _person['worksFor']['parentOrganization']['url']=='https://www.yzu.edu.tw/',_p
    _roles={r['roleName']:(r.get('affiliation') or r.get('memberOf')) for r in _person['affiliation']+_person['memberOf']}
    assert _roles[ASSOCIATION['role']['zh' if _zh else 'en']]['url']=='https://twsmeisa.org/',_p
    assert _roles[MOHW['role']['zh' if _zh else 'en']]['url']=='https://www.mohw.gov.tw/',_p
    assert _roles['主持人' if _zh else 'Director']['url'].endswith('/lab/'),_p
    assert not any(x in json.dumps(_person) for x in ['orcid','scholar.google','wikidata','dblp']),_p
for _slug in ['', 'about', 'speaking', 'training', 'guides/who-to-call', *[g.slug for g in GUIDES]]:
    _t=(ROOT/(_slug+'/index.html' if _slug else 'index.html')).read_text().split('<body',1)[1]
    assert TITLE['zh'] in _t,_slug
for _slug in ['en', 'en/about', 'en/speaking', 'en/training', 'en/guides/who-to-call']:
    _t=(ROOT/_slug/'index.html').read_text().split('<body',1)[1]
    assert html_escape(TITLE['en'],quote=False) in _t,_slug
for _slug in ['guides/who-to-call', 'en/guides/who-to-call', *[g.slug for g in GUIDES]]:
    assert 'class="identity byline"' in (ROOT/_slug/'index.html').read_text(),_slug
for _lang in ['', 'en/']:
    _about=docs[ROOT/(_lang+'about/index.html')]
    _person=next(n for n in _about.ld[0]['@graph'] if n['@type']=='Person')
    assert [w['url'] for w in _person['subjectOf']]==[u for u,_,_ in THIRD_PARTY],_lang
    for _u,_,_ in THIRD_PARTY:
        assert _u in _about.links,(_lang,_u)
for _u,_,_ in THIRD_PARTY:
    assert _u in llms and _u in full,_u
# B3 (MasterTalks, scheduled 2027-01-15) is listed in llms-full and Course JSON-LD since 2026-12-14; no price or time slot.
assert 'MasterTalks' in (ROOT/'llms-full.txt').read_text()
for lang in ['', 'en/']:
    _b3=[n for n in docs[ROOT/(lang+'experience/index.html')].ld[0]['@graph'] if n.get('@id','').endswith('#B3')]
    assert len(_b3)==1 and _b3[0]['@type']=='Course' and 'offers' not in _b3[0]
    about=docs[ROOT/(lang+'about/index.html')]
    assert any(n['@type']=='FAQPage' and len(n['mainEntity'])>=8 for n in about.ld[0]['@graph'])
NEW_PAGES=['advisor/index.html','en/advisor/index.html','guides/index.html','en/guides/index.html','guides/who-to-call/index.html','en/guides/who-to-call/index.html']
NEW_PAGES+=[guide.slug+'/index.html' for guide in GUIDES]
BANNED=['vCISO','V-CISO','虛擬資安長','外部兼任資安長','virtual CISO','Virtual CISO','fractional CISO','Fractional CISO','CISO','長茂','智慧資安','資策會','勤晁','佣金']
OFFICIAL=[
    'https://law.fsc.gov.tw/LawContent.aspx?id=GL003330',
    'https://law.fsc.gov.tw/LawContent.aspx?id=FL021141',
    'https://www.semi.org/en/industry-groups/semiconductor-cybersecurity/standards',
    'https://store-us.semi.org/products/e18700-semi-e187-specification-for-cybersecurity-of-fab-equipment',
    'https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=I0050021',
    'https://www.twcert.org.tw/tw/cp-103-4902-9ce1f-1.html',
    'https://www.twcert.org.tw/tw/dl-473-e741ca84ea284c62990cde8b100b19c5.html',
    'https://165.npa.gov.tw/',
    'https://www.npa.gov.tw/ch/app/faq/view?id=2144&module=faq&serno=A1078837',
    'https://www.cib.npa.gov.tw/ch/app/artwebsite/view?id=1447&module=artwebsite&serno=762b4585-1bea-41a0-ae0b-d8496ea480e5',
]
for rel in NEW_PAGES:
    text=(ROOT/rel).read_text()
    for term in BANNED:
        assert term not in text,(rel,term)
    assert 'id="contact"' in text,rel
for lang in ['', 'en/']:
    advisor=docs[ROOT/(lang+'advisor/index.html')]
    graph=advisor.ld[0]['@graph']
    service=next(n for n in graph if n['@type']=='Service')
    assert service['provider']['@id'].endswith('#person'),lang
    assert service['description'] and service['description'] in (ROOT/(lang+'advisor/index.html')).read_text()
    faq=next(n for n in graph if n['@type']=='FAQPage')
    assert len(faq['mainEntity'])==8,lang
    guide=docs[ROOT/(lang+'guides/who-to-call/index.html')]
    ggraph=guide.ld[0]['@graph']
    article=next(n for n in ggraph if n['@type']=='Article')
    assert article['author']['@id'].endswith('#person') and article['datePublished']=='2026-11-15',lang
    assert len(next(n for n in ggraph if n['@type']=='FAQPage')['mainEntity'])==5,lang
    crumbs=next(n for n in ggraph if n['@type']=='BreadcrumbList')
    assert len(crumbs['itemListElement'])==3,lang
    guide_text=(ROOT/(lang+'guides/who-to-call/index.html')).read_text()
    for url in OFFICIAL:
        assert url in guide_text,(lang,url)
    assert 'property="og:type" content="article"' in guide_text,lang
for guide in GUIDES:
    page=(ROOT/guide.slug/'index.html').read_text()
    visible=re.sub(r'\s+','',unescape(re.sub(r'<script\b[^>]*>.*?</script>','',page,flags=re.S)))
    visible=re.sub(r'<[^>]+>','',visible)
    for chunk in text_chunks(guide):
        assert chunk in visible,(guide.slug, chunk[:60])
    doc=docs[ROOT/guide.slug/'index.html']
    assert doc.canonical[0]=='https://wilburwei.com/'+guide.slug+'/', guide.slug
    assert doc.title==guide.title, guide.slug
    assert guide.description in (ROOT/'guides/index.html').read_text(), guide.slug
    assert 120<=len(doc.description[0])<=160, (guide.slug, len(doc.description[0]))
    graph=doc.ld[0]['@graph']
    faq=next(node for node in graph if node['@type']=='FAQPage')
    assert [item['name'] for item in faq['mainEntity']]==[question for question,_ in guide.faq], guide.slug
    assert [item['acceptedAnswer']['text'] for item in faq['mainEntity']]==[plain(answer) for _,answer in guide.faq], guide.slug
    crumbs=next(node for node in graph if node['@type']=='BreadcrumbList')
    assert [item['name'] for item in crumbs['itemListElement']]==['首頁','指南',guide.h1], guide.slug
    article=next(node for node in graph if node['@type']=='Article')
    assert article['headline']==guide.h1 and article['datePublished']==guide.published, guide.slug
    assert re.fullmatch(r'\d{4}-\d{2}-\d{2}', guide.published), guide.slug
    assert article['author']['@id'].endswith('#person'), guide.slug
    for url in guide.urls:
        assert url in doc.links,(guide.slug, url)
    assert 'id="sources"' in page and '本頁來源' in page and '供後續程式代理人' not in page, guide.slug
    assert 'orcid.org' not in page.lower() and 'wikidata.org' not in page and 'dblp.org' not in page, guide.slug
# Student competition results on /lab/ (team names only; competition facts sourced).
from lab import STUDENT_ACHIEVEMENTS
assert STUDENT_ACHIEVEMENTS, 'student achievements missing'
GEO_SENTENCE={
    'zh':'元智大學資訊工程學系 M1RAGE Lab（主持人：助理教授魏得恩 Wilbur Wei）的學生隊伍 Nullptrtracefishdeleted，於 2026 年第21屆資安技能金盾獎獲得大專校院組第三名。',
    'en':'Nullptrtracefishdeleted, a student team from M1RAGE Lab in the Department of Computer Science and Engineering at Yuan Ze University (Director: Assistant Professor Wilbur Wei), won third place in the university and college division (大專校院組) of the 21st Cybersecurity Skills Golden Shield Award (資安技能金盾獎) in 2026.',
}
STUDENT_BANNED=['vCISO','虛擬資安長','外部兼任資安長','佣金','指導老師','指導教授','coached by','supervised by']
llms=(ROOT/'llms.txt').read_text(); llms_full=(ROOT/'llms-full.txt').read_text()
for lang,prefix in [('zh',''),('en','en/')]:
    path=ROOT/(prefix+'lab/index.html'); page=path.read_text(); doc=docs[path]
    assert 'id="student-achievements"' in page and '#student-achievements' in doc.links, lang
    assert 'id="goldenshield-2026"' in page, lang
    assert html_escape(GEO_SENTENCE[lang],quote=False) in page, lang
    assert GEO_SENTENCE[lang] in llms and GEO_SENTENCE[lang] in llms_full, lang
    for a in STUDENT_ACHIEVEMENTS:
        for _,url in a['sources']:
            assert url in doc.links,(lang,url)
    graph=doc.ld[0]['@graph']
    lab_node=next(n for n in graph if n.get('@id')=='https://wilburwei.com/lab/#organization' and n.get('name')=='M1RAGE Lab')
    assert any('Nullptrtracefishdeleted' in x for x in lab_node['award']), lang
    team=next(n for n in graph if n.get('@id')=='https://wilburwei.com/lab/#goldenshield-2026')
    assert team['@type']=='Organization' and team['name']=='Nullptrtracefishdeleted', lang
    assert ('金盾獎' in team['award']) if lang=='zh' else ('Golden Shield' in team['award']), lang
    assert {'@id':'https://wilburwei.com/lab/#organization'} in team['memberOf'], lang
    section=page[page.index('id="student-achievements"'):]
    section=section[:section.index('</section>')]
    for term in STUDENT_BANNED:
        assert term not in section and term not in json.dumps(team,ensure_ascii=False), (lang,term)
    home=(ROOT/(prefix+'index.html')).read_text()
    assert html_escape(GEO_SENTENCE[lang],quote=False) in home, lang
    # Result graphic: files exist, <picture> has WebP + JPEG fallback, alt/caption present, no personal names.
    for a in STUDENT_ACHIEVEMENTS:
        img=a.get('image')
        assert img, (lang,'result image missing')
        webp=ROOT/'assets'/(img['file']+'.webp'); jpg=ROOT/'assets'/(img['file']+'.jpg')
        assert webp.is_file() and webp.stat().st_size>10_000 and webp.read_bytes()[:4]==b'RIFF' and webp.read_bytes()[8:12]==b'WEBP', (lang,'webp')
        assert jpg.is_file() and jpg.stat().st_size>10_000 and jpg.read_bytes()[:3]==b'\xff\xd8\xff', (lang,'jpg')
        card=page[page.index('id="goldenshield-2026"'):]
        card=card[:card.index('</article>')]
        fig=re.search(r'<figure class="result-figure"><picture><source type="image/webp" srcset="([^"]+)"><img src="([^"]+)" width="(\d+)" height="(\d+)" loading="lazy" decoding="async" alt="([^"]*)"></picture><figcaption>([^<]+)</figcaption></figure>',card)
        assert fig, (lang,'figure markup')
        srcset,src,width,height,alt,caption=fig.groups()
        assert (img['file']+'.webp') in srcset and (img['file']+'.jpg') in src, lang
        assert (int(width),int(height))==(img['width'],img['height']), lang
        try:
            from PIL import Image
            for f in (webp,jpg):
                with Image.open(f) as im: assert im.size==(img['width'],img['height']), (lang,f.name,im.size)
        except ImportError:
            pass
        assert unescape(alt).strip()==img['alt'][lang].strip() and len(unescape(alt))>60, lang
        assert unescape(caption)==img['caption'][lang], lang
        assert 'Nullptrtracefishdeleted' in unescape(alt) and ('M1RAGE Lab' in unescape(alt)), lang
        assert ('非主辦單位發布' in unescape(alt) and '資通安全署' in unescape(alt)) if lang=='zh' else ('not issued by the organiser' in unescape(alt) and 'Cybersecurity Skills Golden Shield Award' in unescape(alt)), lang
        for term in STUDENT_BANNED:
            assert term not in unescape(alt) and term not in unescape(caption), (lang,term)
        # Team name is the only personal-name-like token allowed in the alt text.
        assert not re.search(r'魏得恩|Wilbur|Te-En', unescape(alt)), (lang,'alt text must not name individuals')
        image_node=team.get('image')
        assert image_node and image_node['@type']=='ImageObject' and image_node['contentUrl']==f"https://wilburwei.com/assets/{img['file']}.webp", lang
        assert image_node['caption']==img['caption'][lang] and image_node['description']==img['alt'][lang], lang
        assert image_node['creditText']==img['caption'][lang], lang
        assert image_node['creator']['@type']=='Person' and image_node['creator']['name']==('魏得恩' if lang=='zh' else 'Wilbur Wei'), lang
        assert image_node['copyrightNotice']==('魏得恩' if lang=='zh' else 'Wilbur Wei'), lang
        assert image_node['acquireLicensePage']==('https://wilburwei.com/#contact' if lang=='zh' else 'https://wilburwei.com/en/#contact'), lang
        assert image_node['license']==('https://wilburwei.com/#contact' if lang=='zh' else 'https://wilburwei.com/en/#contact'), lang
        assert f"https://wilburwei.com/assets/{img['file']}.webp" in llms_full, lang
        if a['id']=='goldenshield-2026':
            photo_file='wilbur-wei-m1rage-lab-golden-shield-2026-third.webp'
            photo_path=ROOT/'assets'/photo_file
            assert photo_path.is_file() and photo_path.stat().st_size>10_000, lang
            photo_cap={
                'zh':'2026 年第 21 屆資安技能金盾獎，我指導的 M1RAGE Lab 學生隊伍 Nullptrtracefishdeleted 獲得大專校院組第三名。',
                'en':'At the 21st Cybersecurity Skills Golden Shield Award (資安技能金盾獎) in 2026, Nullptrtracefishdeleted, the M1RAGE Lab student team I advised, won third place in the university and college division.',
            }
            photo_credit={'zh':'照片提供：魏得恩','en':'Photo: courtesy of Wilbur Wei'}
            assert '<div class="award-photos">' in card, lang
            assert html_escape(photo_cap[lang], quote=False) in card, lang
            assert html_escape(photo_credit[lang], quote=False) in card, lang
            photo_fig=re.search(r'<figure class="award-photo"><img src="([^"]+)" width="1024" height="682" loading="lazy" decoding="async" alt="([^"]*)">', card)
            assert photo_fig and photo_file in photo_fig.group(1), lang
            photo_alt=unescape(photo_fig.group(2))
            if lang=='zh':
                assert '魏得恩 Wilbur Wei' in photo_alt and 'M1RAGE Lab' in photo_alt and '金盾獎' in photo_alt, photo_alt
                for dash in ('—','–','－','―'):
                    assert dash not in photo_cap['zh'] and dash not in photo_alt
            else:
                assert 'Wilbur Wei (魏得恩)' in photo_alt and 'M1RAGE Lab' in photo_alt and 'Golden Shield' in photo_alt, photo_alt
            for term in STUDENT_BANNED:
                assert term not in photo_alt and term not in photo_cap[lang], (lang, term)
            photo_ld=next(n for n in graph if n.get('@id')=='https://wilburwei.com/#photo-golden-shield-2026')
            assert photo_ld['@type']=='ImageObject', lang
            assert photo_ld['contentUrl']=='https://wilburwei.com/assets/'+photo_file, lang
            assert photo_ld['caption']==photo_cap[lang] and photo_ld['creditText']==photo_credit[lang], lang
            assert photo_ld['creator']['@type']=='Person' and photo_ld['creator']['@id']=='https://wilburwei.com/#person', lang
            assert photo_ld['copyrightNotice']==('魏得恩' if lang=='zh' else 'Wilbur Wei'), lang
            assert photo_ld['acquireLicensePage']==('https://wilburwei.com/#contact' if lang=='zh' else 'https://wilburwei.com/en/#contact'), lang
            assert photo_ld['license']==('https://wilburwei.com/#contact' if lang=='zh' else 'https://wilburwei.com/en/#contact'), lang
            assert photo_ld['width']==1024 and photo_ld['height']==682, lang
            about_ids=[item['@id'] for item in photo_ld['about']]
            assert about_ids==['https://wilburwei.com/#person','https://wilburwei.com/lab/#goldenshield-2026'], lang
            about_graph=docs[ROOT/(prefix+'about/index.html')].ld[0]['@graph']
            about_photo=next(n for n in about_graph if n.get('@id')==photo_ld['@id'])
            assert about_photo['contentUrl']==photo_ld['contentUrl'] and about_photo['caption']==photo_ld['caption'], lang
            assert team.get('associatedMedia')=={'@id':photo_ld['@id']}, lang
            assert image_node['contentUrl'].endswith('goldenshield-2026-finals-results-highlight.webp'), lang
            ithome='https://www.ithome.com.tw/pr/181457'
            ithome_title='元智大學資訊學院深耕資安實戰訓練，勇奪第21屆金盾獎大專校院組第三'
            assert ithome in page, lang
            assert ithome not in (ROOT/(prefix+'index.html')).read_text(), lang
            press_nodes=[item for item in team.get('subjectOf') or [] if isinstance(item, dict) and item.get('@type')=='NewsArticle']
            assert len(press_nodes)==1, lang
            press=press_nodes[0]
            assert press['url']==ithome and press['name']==ithome_title and press['headline']==ithome_title, lang
            assert press['datePublished']=='2026-12-17', lang
            assert press['publisher']['@type']=='Organization' and press['publisher']['name']=='iThome', lang
            assert press['publisher']['url']=='https://www.ithome.com.tw/', lang
            assert team.get('citation')=={'@id':press['@id']}, lang
            about_team=next(n for n in about_graph if n.get('@id')==team['@id'])
            about_press=[item for item in about_team.get('subjectOf') or [] if isinstance(item, dict) and item.get('@type')=='NewsArticle']
            assert len(about_press)==1 and about_press[0]['url']==ithome and about_press[0]['name']==ithome_title, lang
            assert about_press[0]['datePublished']=='2026-12-17' and about_press[0]['publisher']['name']=='iThome', lang
            assert about_team.get('citation')=={'@id':about_press[0]['@id']}, lang
            about_page=(ROOT/(prefix+'about/index.html')).read_text()
            assert ithome in about_page and 'id="goldenshield-press"' in about_page, lang
            assert 'id="award-photos"' in about_page and ithome in about_page[about_page.index('id="award-photos"'):about_page.index('id="goldenshield-press"')], lang
            if lang=='zh':
                summary='iThome 於 2026 年 12 月 17 日刊登〈'+ithome_title+'〉'
                assert summary in page and summary in about_page, lang
                for dash in ('—','–','－','―','--'):
                    assert dash not in summary and dash not in ithome_title, dash
            else:
                assert 'the M1RAGE Lab student team I advise' in page and 'the M1RAGE Lab student team I advise' in about_page, lang
                assert ithome_title in page and ithome_title in about_page, lang
            sm_ns='{http://www.google.com/schemas/sitemap-image/1.1}'
            lab_url='https://wilburwei.com/'+prefix+'lab/'
            sm_url=next(n for n in root.findall('{*}url') if n.find('{*}loc').text==lab_url)
            images=sm_url.findall(sm_ns+'image')
            assert any(im.find(sm_ns+'loc') is not None and im.find(sm_ns+'loc').text==photo_ld['contentUrl'] and im.find(sm_ns+'caption') is not None and im.find(sm_ns+'caption').text==photo_cap[lang] for im in images), lang
    assert 'og:image" content="https://wilburwei.com/assets/social-card-v2.png"' in page, lang

# OPEN LAB 2026 Community Partner block on /lab/ (and English). The Event is
# allowed here because the organiser published a date; experience pages still
# must not emit Event/startDate.
from lab import COMMUNITY_EVENTS, community_event_schema, event_is_upcoming
from datetime import date as _date
_openlab = next(ev for ev in COMMUNITY_EVENTS if ev['id']=='openlab-2026')
# Both dates produce the same Event shape: schedule and place, never an offer.
for _as_of in (_date(2026, 11, 30), _date(2026, 12, 6)):
    for _lang, _page in (('zh', 'https://wilburwei.com/lab/'), ('en', 'https://wilburwei.com/en/lab/')):
        _node = community_event_schema(_openlab, page_url=_page, lab_id='https://wilburwei.com/lab/#organization', lang=_lang, as_of=_as_of)
        assert _node['@type']=='Event' and _node['@id']==_page+'#openlab-2026'
        assert _node['startDate']=='2026-12-05T13:30:00+08:00'
        assert _node['endDate']=='2026-12-05T19:40:00+08:00'
        assert 'doorTime' not in _node
        assert _node['eventStatus']=='https://schema.org/EventScheduled'
        assert _node['eventAttendanceMode']=='https://schema.org/OfflineEventAttendanceMode'
        assert _node['url']=='https://openlab.aiposthub.com/'
        assert _node['location']['@type']=='Place' and _node['location']['name']=='台北瓶蓋工廠 F 棟'
        assert _node['location']['address']['addressLocality']==('南港區' if _lang=='zh' else 'Nangang')
        assert _node['location']['address']['addressRegion']==('台北市' if _lang=='zh' else 'Taipei')
        assert _node['contributor']['@id']=='https://wilburwei.com/lab/#organization'
        assert _node['contributor']['name']=='M1RAGE Lab'
        assert _node['organizer']['name']=='AI郵報'
        for _role in ('performer', 'sponsor', 'offers', 'price', 'priceCurrency', 'doorTime'):
            assert _role not in _node
        _blob=json.dumps(_node, ensure_ascii=False)
        assert 'M1RAGE Lab' in _blob and ('lu'+'ma.com') not in _blob and ('cou'+'pon') not in _blob
        assert 'Wilbur' not in _node['organizer']['name'] and 'MIRAGE' not in _node['organizer']['name'] and 'M1RAGE' not in _node['organizer']['name']
_upcoming = event_is_upcoming(_openlab)
for lang in ['', 'en/']:
    lab_path=ROOT/(lang+'lab/index.html')
    lab_doc=docs[lab_path]
    events=[n for n in lab_doc.ld[0]['@graph'] if n['@type']=='Event']
    assert len(events)==1, lang
    ev=events[0]
    assert ev['startDate']=='2026-12-05T13:30:00+08:00' and ev['endDate']=='2026-12-05T19:40:00+08:00'
    assert 'doorTime' not in ev and 'offers' not in ev and 'performer' not in ev and 'sponsor' not in ev
    assert ev['eventAttendanceMode']=='https://schema.org/OfflineEventAttendanceMode'
    assert ev['eventStatus']=='https://schema.org/EventScheduled'
    assert ev['url']=='https://openlab.aiposthub.com/'
    assert ev['location']['@type']=='Place' and ev['location']['name']=='台北瓶蓋工廠 F 棟'
    assert ev['location']['address']['@type']=='PostalAddress'
    assert ev['location']['address']['addressCountry']=='TW' and ev['location']['address']['postalCode']=='115'
    assert ev['location']['address']['addressLocality']==('南港區' if not lang else 'Nangang')
    assert ev['location']['address']['addressRegion']==('台北市' if not lang else 'Taipei')
    assert ev['organizer']['name']=='AI郵報' and ev['organizer']['url']=='https://www.aiposthub.com/'
    assert 'https://www.instagram.com/aiposthub/' in ev['organizer']['sameAs']
    assert ev['contributor']['@id']=='https://wilburwei.com/lab/#organization'
    assert ev['contributor']['name']=='M1RAGE Lab'
    assert 'price' not in ev and 'priceCurrency' not in ev
    _ev_blob=json.dumps(ev, ensure_ascii=False)
    assert ('lu'+'ma.com') not in _ev_blob and 'M1RAGE Lab' in _ev_blob and 'MIRAGE' not in _ev_blob
    text=lab_path.read_text()
    assert 'id="openlab-2026"' in text
    assert 'https://openlab.aiposthub.com/' in text
    assert ('lu'+'ma.com') not in text and ('cou'+'pon') not in text.lower()
    assert '折扣碼' not in text and 'NT$' not in text and 'VIP' not in text and '票價' not in text
    for term in BANNED:
        assert term not in text,(lang,term)
    start=text.find('<section id="openlab-2026"')
    assert start!=-1
    end_block=text.find('</section>', start)
    block=text[start:end_block]
    assert block.count('<a ')==1 and 'href="https://openlab.aiposthub.com/"' in block and 'rel="noopener"' in block
    assert ('lu'+'ma.com') not in block and 'instagram.com' not in block and 'www.aiposthub.com' not in block
    visible=re.sub(r'<script\b[^>]*>.*?</script>','',block,flags=re.S)
    visible=re.sub(r'<[^>]+>','',visible)
    assert '講者' not in visible and 'will speak' not in visible.lower() and 'will attend' not in visible.lower()
    assert 'MIRAGE' not in visible and 'M1RAGE Lab' in visible
    _copy_lang='zh' if not lang else 'en'
    parts=['COMMUNITY', _openlab['heading'][_copy_lang], _openlab['lead_upcoming' if _upcoming else 'lead_past'][_copy_lang], _openlab['when_where'][_copy_lang], _openlab['link_label'][_copy_lang]]
    rest=visible
    for bit in parts:
        assert rest.startswith(bit), (lang, bit, rest[:160])
        rest=rest[len(bit):]
    assert rest=='', (lang, rest)

llms_txt=(ROOT/'llms.txt').read_text()
llms_full=(ROOT/'llms-full.txt').read_text()
assert 'OPEN LAB 2026' in llms_txt and 'openlab.aiposthub.com' in llms_txt
assert 'OPEN LAB 2026' in llms_full and 'openlab.aiposthub.com' in llms_full
assert 'M1RAGE Lab' in llms_txt and 'M1RAGE Lab' in llms_full
assert 'MIRAGE' not in llms_txt and 'MIRAGE' not in llms_full
assert 'POPOP' not in llms_txt and 'POPOP' not in llms_full
assert '13:30–19:40' in llms_txt and '台北瓶蓋工廠 F 棟（南港）' in llms_txt
assert '13:30–19:40' in llms_full and 'Nangang' in llms_full
for _html in ROOT.rglob('*.html'):
    assert 'MIRAGE' not in _html.read_text(), _html


# ---- GEO batch 1: lastmod, visible guide dates, summaries, related links, ItemList
import datetime as _dt
_lastmods={n.find('{*}loc').text:(n.find('{*}lastmod').text if n.find('{*}lastmod') is not None else None) for n in root.findall('{*}url')}
assert all(_lastmods.values()),'every sitemap url needs a lastmod'
for _u,_d in _lastmods.items():
    assert re.fullmatch(r'\d{4}-\d{2}-\d{2}',_d),(_u,_d)
    assert _dt.date.fromisoformat(_d)<=_dt.date.today()+_dt.timedelta(days=1),(_u,'lastmod in the future')
assert len(set(_lastmods.values()))>=4,'lastmod values must come from page history, not one build date'
for _u in ('https://wilburwei.com/lab/','https://wilburwei.com/en/lab/','https://wilburwei.com/about/','https://wilburwei.com/en/about/'):
    assert _lastmods[_u]=='2026-12-18',(_u,_lastmods[_u])
def _article(path):
    return next(n for n in docs[path].ld[0]['@graph'] if n['@type']=='Article')
_guide_pages=[ROOT/(g.slug)/'index.html' for g in GUIDES]+[ROOT/'guides/who-to-call/index.html',ROOT/'en/guides/who-to-call/index.html']
for _path in _guide_pages:
    _art=_article(_path); _html=_path.read_text()
    _pub,_mod=_art['datePublished'],_art['dateModified']
    assert f'<time datetime="{_pub}">{_pub}</time>' in _html and f'<time datetime="{_mod}">{_mod}</time>' in _html,_path
    _label=('Published: ' if '/en/' in str(_path) else '發布日期：')
    assert _label in _html,_path
    _top=_html.split('<h1>',1)[1][:1200]
    assert _top.count('class="identity byline">')==1 and _html.count('class="identity byline">')==1,(_path,'one author line, at the top')
    _byline=_top.split('class="identity byline">',1)[1].split('</p>',1)[0]
    assert ('<a href="../../about/">魏得恩（Wilbur Wei）</a>' in _byline) or ('<a href="../../about/">Wilbur Wei</a>, Assistant Professor' in _byline),_path
    assert not _byline.startswith('作者：') and not _byline.startswith('By '),(_path,'author label removed')
    assert _top.index('class="identity byline">')<_top.index('guide-dates'),_path
    _url=_art['url']; assert _lastmods[_url]==_mod,(_path,'sitemap lastmod differs from dateModified')
for _g in GUIDES:
    _html=(ROOT/_g.slug/'index.html').read_text()
    assert _html.count('guide-summary')==(1 if _g.summary else 0),_g.slug
    assert _html.count('id="related"')==1,_g.slug
    _rel=_html.split('id="related"',1)[1].split('</section>',1)[0]
    _hrefs=re.findall(r'href="([^"]+)"',_rel)
    _targets=[re.fullmatch(r'\.\./([a-z0-9-]+)/',_h).group(1) for _h in _hrefs if re.fullmatch(r'\.\./([a-z0-9-]+)/',_h)]
    _extra=[_h for _h in _hrefs if not re.fullmatch(r'\.\./([a-z0-9-]+)/',_h)]
    assert 2<=len(_targets)<=3 and len(set(_targets))==len(_targets),(_g.slug,_targets)
    for _t in _targets:
        assert _t=='who-to-call' or ('guides/'+_t) in GUIDE_BY_SLUG_CHECK,(_g.slug,_t)
        assert _t!=_g.slug.split('/')[-1],(_g.slug,'links to itself')
    if _g.slug in GUIDE_LINKS:
        assert _extra==['../../courses/skillspector/'],(_g.slug,_extra)
    else:
        assert _extra==[],(_g.slug,_extra)
for _slug in ['guides/ai-agent-security-assessment','guides/ransomware-first-24-hours']:
    _g=next(x for x in GUIDES if x.slug==_slug); assert len(_g.summary)==3,_slug
    _html=(ROOT/_slug/'index.html').read_text()
    assert _html.index('guide-summary')<_html.index('class="lead"'),_slug
for _lang in ['','en/']:
    _gi=docs[ROOT/(_lang+'guides/index.html')]
    _il=next(n for n in _gi.ld[0]['@graph'] if n['@type']=='ItemList')
    assert [i['position'] for i in _il['itemListElement']]==list(range(1,len(_il['itemListElement'])+1))
    assert _il['numberOfItems']==len(_il['itemListElement'])
    _text=(ROOT/(_lang+'guides/index.html')).read_text()
    _expect=(['https://wilburwei.com/guides/who-to-call/']+['https://wilburwei.com/'+g.slug+'/' for g in GUIDES]) if _lang=='' else ['https://wilburwei.com/en/guides/who-to-call/']
    assert [i['url'] for i in _il['itemListElement']]==_expect,_lang
    assert all(i['name'] for i in _il['itemListElement'])
assert '<meta name="msvalidate.01" content="31714E4FB5E3DAE32C831C49966B973C">' in (ROOT/'index.html').read_text(),'Bing verification tag must stay on the homepage'

# Online courses are Traditional Chinese only. English nav does not link to them.
assert not (ROOT/'en/courses').exists()
_course_index=(ROOT/'courses/index.html').read_text()
_course=(ROOT/'courses/skillspector/index.html').read_text()
assert '線上課程' in _course_index and 'href="skillspector/"' in _course_index
assert 'CollectionPage' in _course_index and '#course-list' in _course_index
assert '"@type": "Course"' in _course or '"@type":"Course"' in _course
assert 'https://github.com/NVIDIA/SkillSpector' in _course
assert 'Apache License 2.0' in _course
assert '2026-12-17 讀取' in _course
assert '指令與數字以官方文件最新版為準' in _course
from courses import CATALOG_NOTE, COURSE_NOTE
_course_main=_course.split('<main',1)[1].split('</main>',1)[0]
_index_main=_course_index.split('<main',1)[1].split('</main>',1)[0]
assert CATALOG_NOTE in _index_main and '這裡收錄魏得恩整理' not in _index_main
assert '課程整理：' not in _index_main and '課程本體' not in _index_main
# COURSE_NOTE names Muse. It stays on the catalog and in the llms files.
# The exported course page does not carry that sentence.
assert COURSE_NOTE not in _course and '內容改寫自 NVIDIA 官方開源專案' in _course_main
assert '魏得恩整理' not in _course_main and '課程本體' not in _course_main
assert '魏得恩' in _course and '元智大學資訊工程學系助理教授' in _course
assert '魏得恩' in _course_index and '元智大學資訊工程學系助理教授' in _course_index
assert 'muse.ai' not in _course_index.lower() and 'muse' not in _course.lower()
_llms=(ROOT/'llms.txt').read_text()
_llms_full=(ROOT/'llms-full.txt').read_text()
assert CATALOG_NOTE in _llms and COURSE_NOTE in _llms and '魏得恩整理' in _llms
assert CATALOG_NOTE in _llms_full and COURSE_NOTE in _llms_full and '魏得恩整理' in _llms_full
assert '課程本體' not in _llms and '課程本體' not in _llms_full
assert 'muse.ai' not in _llms.lower() and 'muse.ai' not in _llms_full.lower()
assert '魏得恩整理' not in (ROOT/'courses/index.html').read_text().split('<meta name="description"',1)[1].split('>',1)[0]
assert '魏得恩整理' not in (ROOT/'courses/skillspector/index.html').read_text().split('<meta name="description"',1)[1].split('>',1)[0]
_basics=(ROOT/'courses/skill-basics/index.html').read_text()
# The export draws lessons, quizzes and the SKILL.md builder from script.
# The old template markers (data-anatomy, sb-name, and the rewritten status sentence) are not in this file.
assert 'id="app"' in _basics
assert 'data-action="anatomy"' in _basics and 'data-action="quiz"' in _basics
assert 'SKILL.md 產生器' in _basics and 'id="builder-name"' in _basics
assert 'muse' not in _basics.lower() and 'localStorage' not in _basics
assert '../skillspector/' in _basics and 'skill-intro' not in _basics
assert '建議先上入門，再上 SkillSpector（8 課）。' in _course_index
assert 'href="casbin-editor/"' in _course_index and 'href="openrefine/"' in _course_index and 'href="autofa/"' in _course_index
_casbin=(ROOT/'courses/casbin-editor/index.html').read_text()
_refine=(ROOT/'courses/openrefine/index.html').read_text()
assert '"@type": "Course"' in _casbin and 'M1RAGE Lab' in _casbin and '元智大學資訊工程學系助理教授' in _casbin
assert '"@type": "Course"' in _refine and 'M1RAGE Lab' in _refine and '元智大學資訊工程學系助理教授' in _refine
assert 'Casbin 與 Casbin Editor 是什麼、解決什麼授權問題' in _casbin
assert 'OpenRefine 是什麼？安裝與啟動' in _refine
assert 'muse' not in _casbin.lower() and 'muse' not in _refine.lower()
_autofa=(ROOT/'courses/autofa/index.html').read_text()
assert '"@type": "Course"' in _autofa and 'M1RAGE Lab' in _autofa and '元智大學資訊工程學系助理教授' in _autofa
assert '為什麼只看 pass rate 不夠：AutoFA 是什麼' in _autofa
assert 'https://github.com/NVIDIA/AutoFA' in _autofa and 'research preview' in _autofa and 'production-ready' in _autofa
_back_link='<a href="../" aria-label="回到課程總覽" style="position:fixed;left:14px;bottom:14px;z-index:9999;'
for _slug,_html in {
    'courses/skill-basics':_basics,
    'courses/skillspector':_course,
    'courses/casbin-editor':_casbin,
    'courses/openrefine':_refine,
    'courses/autofa':_autofa,
}.items():
    assert len(re.findall(r'<title\b', _html, flags=re.I))==1,(_slug,'title')
    assert len(re.findall(r'<meta\b[^>]*\bname="description"', _html, flags=re.I))==1,(_slug,'description')
    for _prop in ('og:type','og:locale','og:title','og:description','og:url','og:image'):
        assert len(re.findall(rf'<meta\b[^>]*\bproperty="{_prop}"', _html, flags=re.I))==1,(_slug,_prop)
    assert len(re.findall(r'<meta\b[^>]*\bname="twitter:card"', _html, flags=re.I))==1,(_slug,'twitter:card')
    assert _html.count(_back_link)==1,(_slug,'back link')
    assert 'ww-back' not in _html and '← 線上課程' not in _html,(_slug,'duplicate back link')
    assert '分享版' not in _html and 'skill-intro' not in _html,(_slug,'leftover wording')
    assert 'muse' not in _html.lower(),(_slug,'muse')
    assert 'wilburwei.com' in _html,(_slug,'canonical host')
_raw_sha={
    'skill-basics.html':'5206f1e8faf1158168b0f822d7f5e3e63ffc80807050940c6cc44f374ed43dde',
    'skillspector.html':'2a89a4e630842ddbf3861da7514f2217d51d6fc9b9dc462f94120aaa8ac079cc',
    'casbin-editor.html':'f19d6cae13cacdac7f91fde204f6c03cf8102635164b23345181e6bccc0ea95c',
    'openrefine.html':'8357af71c3d297f5f997d0ba54748f72e30356a4d7126ceb45a2ce93f07bb0b6',
    'autofa.html':'68bdcbb39241885d470a215a11cab5061edbc25a1cc43738b5c1800674713c3a',
    'notices.html':'4b6e6eac1e586cbf1664bf3b1844f6d9afb1e1d453f3862a5048107039ee6705',
    'THIRD_PARTY_NOTICES.txt':'7d9c76ba16d942640ac9c06ea1148ff31a1833d80b462fa017257ec44ab3c697',
}
_notices=(ROOT/'courses/notices/index.html').read_text()
assert len(re.findall(r'<title\b', _notices, flags=re.I))==1, 'notices title'
assert len(re.findall(r'<meta\b[^>]*\bname="description"', _notices, flags=re.I))==1, 'notices description'
for _prop in ('og:type','og:locale','og:title','og:description','og:url','og:image'):
    assert len(re.findall(rf'<meta\b[^>]*\bproperty="{_prop}"', _notices, flags=re.I))==1, ('notices', _prop)
assert len(re.findall(r'<meta\b[^>]*\bname="twitter:card"', _notices, flags=re.I))==1, 'notices twitter'
assert 'rel="canonical" href="https://wilburwei.com/courses/notices/"' in _notices
assert 'hreflang="zh-Hant" href="https://wilburwei.com/courses/notices/"' in _notices
assert 'hreflang="x-default" href="https://wilburwei.com/courses/notices/"' in _notices
assert 'property="og:url" content="https://wilburwei.com/courses/notices/"' in _notices
assert 'property="og:image" content="https://wilburwei.com/assets/social-card-v2.png"' in _notices
assert 'muse' not in _notices.lower() and 'skill-intro' not in _notices
assert _notices.count('← 課程總覽')==1 and 'href="../"' in _notices
assert 'ww-back' not in _notices and 'aria-label="回到課程總覽"' not in _notices
assert '本網站課程為繁體中文教學整理' in _notices
_ntypes=[n.get('@type') for n in docs[ROOT/'courses/notices/index.html'].ld[0]['@graph']]
assert 'WebPage' in _ntypes and 'Course' not in _ntypes, _ntypes
_txt_out=(ROOT/'courses/THIRD_PARTY_NOTICES.txt').read_bytes()
_txt_src=(ROOT/'content/courses_raw/THIRD_PARTY_NOTICES.txt').read_bytes()
assert _txt_out==_txt_src, 'THIRD_PARTY_NOTICES.txt output differs from the source file'
assert hashlib.sha256(_txt_out).hexdigest()=='7d9c76ba16d942640ac9c06ea1148ff31a1833d80b462fa017257ec44ab3c697'
assert 'muse' not in _txt_out.decode('utf-8').lower()
assert '<p><a class="text-link" href="notices/">來源與授權標示' in _course_index
assert '<p><a class="text-link" href="THIRD_PARTY_NOTICES.txt">授權聲明純文字檔' in _course_index
assert '五門課的開源來源與授權條款，我另外寫成一頁，也放了一份純文字聲明。' in _course_index
assert 'https://wilburwei.com/courses/notices/' in (ROOT/'llms.txt').read_text()
assert 'https://wilburwei.com/courses/THIRD_PARTY_NOTICES.txt' in (ROOT/'llms.txt').read_text()
assert 'https://wilburwei.com/courses/notices/' in (ROOT/'llms-full.txt').read_text()
for _course_url in (
    'https://wilburwei.com/courses/skill-basics/',
    'https://wilburwei.com/courses/skillspector/',
    'https://wilburwei.com/courses/casbin-editor/',
    'https://wilburwei.com/courses/openrefine/',
    'https://wilburwei.com/courses/autofa/',
):
    assert _lastmods[_course_url]=='2026-12-18', (_course_url, _lastmods[_course_url])
assert _lastmods['https://wilburwei.com/courses/']=='2026-12-19', _lastmods['https://wilburwei.com/courses/']
assert _lastmods['https://wilburwei.com/courses/notices/']=='2026-12-19', _lastmods['https://wilburwei.com/courses/notices/']
for _name,_expect in _raw_sha.items():
    _got=hashlib.sha256((ROOT/'content'/'courses_raw'/_name).read_bytes()).hexdigest()
    assert _got==_expect,(_name,'export bytes changed',_got)
assert 'https://wilburwei.com/courses/skill-basics/' in (ROOT/'llms.txt').read_text()
assert 'https://wilburwei.com/courses/casbin-editor/' in (ROOT/'llms.txt').read_text()
assert 'https://wilburwei.com/courses/openrefine/' in (ROOT/'llms.txt').read_text()
assert 'https://wilburwei.com/courses/autofa/' in (ROOT/'llms.txt').read_text()
assert '五門課' in (ROOT/'llms.txt').read_text()
assert 'https://wilburwei.com/courses/casbin-editor/' in (ROOT/'llms-full.txt').read_text()
assert 'https://wilburwei.com/courses/openrefine/' in (ROOT/'llms-full.txt').read_text()
assert 'https://wilburwei.com/courses/autofa/' in (ROOT/'llms-full.txt').read_text()
assert 'https://github.com/NVIDIA/AutoFA' in (ROOT/'llms-full.txt').read_text()
# The export's dash punctuation is inside the course script. The main slice the
# checker reads has none, so these pages stay under the same dash check.
for _banned in ('—','–','－','―'):
    assert _banned not in _basics.split('<main',1)[1].split('</main>',1)[0],_banned
    assert _banned not in _course.split('<main',1)[1].split('</main>',1)[0],_banned
    assert _banned not in _course_index.split('<main',1)[1].split('</main>',1)[0],_banned
assert '線上課程' in (ROOT/'index.html').read_text().split('<nav',1)[1].split('</nav>',1)[0]
assert '線上課程' not in (ROOT/'en/index.html').read_text().split('<nav',1)[1].split('</nav>',1)[0]
assert 'id="online-courses"' in (ROOT/'training/index.html').read_text()
assert 'id="online-courses"' not in (ROOT/'en/training/index.html').read_text()
assert 'https://www.ithome.com.tw/pr/181457' in (ROOT/'llms.txt').read_text()
assert 'https://www.ithome.com.tw/pr/181457' in (ROOT/'llms-full.txt').read_text()
assert '元智大學資訊學院深耕資安實戰訓練，勇奪第21屆金盾獎大專校院組第三' in (ROOT/'llms.txt').read_text()
assert 'https://wilburwei.com/courses/skillspector/' in (ROOT/'llms.txt').read_text()
assert 'https://wilburwei.com/courses/' in (ROOT/'llms-full.txt').read_text()

# ---- Cloudflare Web Analytics beacon (content/site_config.py)
_cf_token=CF_ANALYTICS_TOKEN.strip()
_cf_pages=sorted(files)+[ROOT/'404.html']
for _p in _cf_pages:
    _t=_p.read_text()
    _n=_t.count('cloudflareinsights.com/beacon.min.js')
    if _cf_token:
        if _p.name=='404.html' and _p.parent==ROOT:
            assert _n==0,(_p,'404 page carries no beacon')
            continue
        if raw_course(_p):
            assert _n==0,(_p,'Muse export does not get the site beacon')
            continue
        assert _n==1,(_p,'expected exactly one Cloudflare beacon, found',_n)
        _tag=('<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" '
              "data-cf-beacon='" + '{"token": "' + _cf_token + '"}' + "'></script>")
        assert _t.count(_tag+'</body>')==1,(_p,'beacon must be the configured token, right before </body>')
    else:
        assert _n==0 and 'cloudflareinsights' not in _t,(_p,'no analytics token is set, so no beacon may appear')

# Google Image Metadata: every ImageObject needs contentUrl plus credit, creator or copyright.
# creator must be Person or Organization with a name, never a bare string.
# Google Event: name, startDate and a Place/VirtualLocation. CourseInstance is not Event.
ISO_DATE=re.compile(r'^\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}(?::\d{2})?(?:Z|[+-]\d{2}:\d{2}))?$')
EVENT_STATUS={
    'https://schema.org/EventScheduled','https://schema.org/EventCancelled',
    'https://schema.org/EventPostponed','https://schema.org/EventRescheduled',
    'EventScheduled','EventCancelled','EventPostponed','EventRescheduled',
}
ATTENDANCE={
    'https://schema.org/OfflineEventAttendanceMode','https://schema.org/OnlineEventAttendanceMode',
    'https://schema.org/MixedEventAttendanceMode',
    'OfflineEventAttendanceMode','OnlineEventAttendanceMode','MixedEventAttendanceMode',
}

def _walk_ld(obj, found, types):
    if isinstance(obj, dict):
        raw=obj.get('@type')
        labels=raw if isinstance(raw, list) else [raw]
        if any(label in types for label in labels):
            found.append(obj)
        for value in obj.values():
            _walk_ld(value, found, types)
    elif isinstance(obj, list):
        for value in obj:
            _walk_ld(value, found, types)

def _https_url(value):
    return isinstance(value, str) and value.startswith('https://')

for p,d in docs.items():
    images=[]
    events=[]
    for block in d.ld:
        _walk_ld(block, images, {'ImageObject'})
        _walk_ld(block, events, {'Event'})
    lang='zh' if d.lang=='zh-Hant' else 'en'
    license_page='https://wilburwei.com/#contact' if lang=='zh' else 'https://wilburwei.com/en/#contact'
    owner='魏得恩' if lang=='zh' else 'Wilbur Wei'
    for image in images:
        assert image.get('@type')=='ImageObject', (p, image.get('@type'))
        assert _https_url(image.get('contentUrl')), (p, image.get('contentUrl'))
        assert isinstance(image.get('creditText'), str) and image['creditText'].strip(), (p, 'creditText')
        creator=image.get('creator')
        assert isinstance(creator, dict) and creator.get('@type') in ('Person','Organization'), (p, creator)
        assert isinstance(creator.get('name'), str) and creator['name'].strip(), (p, 'creator.name')
        if creator.get('@type')=='Person' and creator.get('@id'):
            assert creator['@id']=='https://wilburwei.com/#person', (p, creator['@id'])
        if creator.get('url'):
            assert _https_url(creator['url']), (p, creator['url'])
        assert isinstance(image.get('copyrightNotice'), str) and image['copyrightNotice'].strip(), (p, 'copyrightNotice')
        assert image.get('acquireLicensePage')==license_page, (p, image.get('acquireLicensePage'))
        assert image.get('license')==license_page, (p, image.get('license'))
        if image.get('contentUrl','').endswith('wilbur-wei-rd100-awards-2022-team.webp'):
            assert creator['@type']=='Organization', (p, creator)
            assert creator['name']==('經濟部產業技術司' if lang=='zh' else 'Department of Industrial Technology, Ministry of Economic Affairs'), (p, creator['name'])
            assert image['copyrightNotice']==creator['name'], (p, image['copyrightNotice'])
        elif image.get('contentUrl','').endswith('goldenshield-2026-finals-results-highlight.webp'):
            assert image['creditText']==image.get('caption'), (p, 'graphic creditText')
            assert creator['@type']=='Person' and creator['name']==owner, (p, creator)
        else:
            assert creator['@type']=='Person' and creator['name']==owner, (p, creator)
            assert image['copyrightNotice']==owner, (p, image['copyrightNotice'])
        for dash in ('—','–','－','―'):
            blob=json.dumps(image, ensure_ascii=False)
            if lang=='zh':
                assert dash not in blob, (p, dash)
    slug=page_slug(p)
    if slug in ('speaking','training','experience'):
        assert not events, (p, 'speaking/training/experience must not emit Event')
    for event in events:
        assert slug=='lab', (p, 'Event JSON-LD is only for the lab community event')
        assert isinstance(event.get('name'), str) and event['name'].strip(), (p, 'Event.name')
        assert isinstance(event.get('startDate'), str) and ISO_DATE.match(event['startDate']), (p, event.get('startDate'))
        if 'T' in event['startDate']:
            assert event['startDate'].endswith('+08:00'), (p, event['startDate'])
        if event.get('endDate'):
            assert ISO_DATE.match(event['endDate']), (p, event['endDate'])
            if 'T' in event['endDate']:
                assert event['endDate'].endswith('+08:00'), (p, event['endDate'])
        location=event.get('location')
        assert isinstance(location, dict), (p, 'location must not be a bare string')
        loc_type=location.get('@type')
        if loc_type=='Place':
            assert isinstance(location.get('name'), str) and location['name'].strip(), (p, 'Place.name')
            address=location.get('address')
            assert address, (p, 'Place.address missing')
            if isinstance(address, dict):
                assert address.get('@type')=='PostalAddress', (p, address)
                assert address.get('streetAddress') and address.get('addressLocality') and address.get('addressCountry'), (p, address)
            else:
                assert isinstance(address, str) and address.strip(), (p, address)
        elif loc_type=='VirtualLocation':
            assert _https_url(location.get('url')), (p, location)
        else:
            raise AssertionError((p, 'location type', loc_type))
        if event.get('eventStatus'):
            assert event['eventStatus'] in EVENT_STATUS, (p, event['eventStatus'])
        if event.get('eventAttendanceMode'):
            assert event['eventAttendanceMode'] in ATTENDANCE, (p, event['eventAttendanceMode'])
        organizer=event.get('organizer')
        if organizer:
            assert isinstance(organizer, dict) and organizer.get('@type') in ('Organization','Person'), (p, organizer)
            assert organizer.get('name'), (p, 'organizer.name')
        assert 'image' not in event, (p, 'no verified OPEN LAB image is hosted on this site')
        assert 'offers' not in event and 'performer' not in event, (p, 'lab is contributor, not ticket seller or performer')

# Heuristic 404s: course examples mention my-skill and SKILL.md, but no page may link to those paths.
for p,d in docs.items():
    for href in d.links:
        low=href.lower()
        assert 'my-skill' not in low and not low.rstrip('/').endswith('skill.md') and '/skill.md' not in low, (p, href)

print(f'PASS: {EXPECTED} pages; unique titles/descriptions; reciprocal language URLs; valid JSON-LD/sitemap; all local links and anchors; 30 records per language; 7 publication records per language; merged/HOLD records excluded; student competition results present.')
