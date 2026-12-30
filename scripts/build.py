#!/usr/bin/env python3
"""Build complete static HTML. Python standard library only; no runtime framework."""
import argparse
import hashlib
import html
import json
import posixpath
import re
import sys
from pathlib import Path
from urllib.parse import quote, unquote, urlencode, urlsplit
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'content'))
from records import RECORDS, STATUS, bi
from pages import PAGES, SERVICES, TOPICS, FAQ
from lab import LAB_NAME, LAB_ZH, LAB_AFFILIATION, LAB_INTRO, LAB_DIRECTIONS, STUDENT_ACHIEVEMENTS, COMMUNITY_EVENTS, community_llms_suffix, event_is_upcoming
from transformation import INTRO as TRANSFORMATION_INTRO, SCENARIOS, STEPS, ASKEY_TITLE, ASKEY_DESCRIPTION
from research_directions import INTRO as FUTURE_INTRO, DIRECTIONS as FUTURE_DIRECTIONS
from research_projects import RESEARCH_PROJECTS
from profile import FACULTY_URL, ROLES, METRICS, ACHIEVEMENT_INTRO, METRIC_CONTEXT, AWARD_DESCRIPTION
from geo import AI_CRAWLERS, SAME_AS, KNOWS_ABOUT, AWARDS, SUMMARY, PROFILE_FAQ, SALES_FAQ, POSITIONING_EN, POSITIONING_ZH, with_positioning_en, with_positioning_zh, TITLE, ASSOCIATION, MOHW, THIRD_PARTY, EXPERIENCE_IDENTITY, EXPERIENCE_THIRD_PARTY, EXPERIENCE_PRESS
from owner_guide import ADVISOR_FAQ, ADVISOR_H1, ADVISOR_LEAD, ADVISOR_SECTIONS, ADVISOR_SERVICE, GUIDE_FAQ, GUIDE_H1, GUIDE_LEAD, GUIDE_NOTE, GUIDE_SECTIONS, SOURCES
from guide_pages import GUIDE_BY_SLUG, GUIDES, RELATED, date_line, plain, related_html, render_guide, render_inline
from lastmod import PAGE_LASTMOD
from site_config import CF_ANALYTICS_TOKEN
from courses import CATALOG_NOTE, COURSE_NOTE, COURSES, GUIDE_LINKS, NOTICES_SLUG, RAW_COURSE_DETAILS, catalog_slugs, raw_course_nodes
from skillspector_course import COURSE_FAQ, course_nodes
from skill_basics_course import FAQ as SKILL_BASICS_FAQ, skill_basics_nodes
# The first guide predates the guide files; its dates live here and feed both the visible line and the schema.
WHO_TO_CALL_PUBLISHED = '2026-11-15'
WHO_TO_CALL_MODIFIED = '2026-12-17'
FAQ = {**FAQ, 'about': PROFILE_FAQ}
FAQ = {slug: FAQ.get(slug, []) + SALES_FAQ.get(slug, []) for slug in dict.fromkeys([*FAQ, *SALES_FAQ])}
FAQ['advisor'] = ADVISOR_FAQ
FAQ['guides/who-to-call'] = GUIDE_FAQ
# New guides are Traditional Chinese only. FAQ answers in JSON-LD are the
# approved wording; links stay in the visible page.
ZH_ONLY = {guide.slug for guide in GUIDES}
# Online courses have no English pages. The language switch opens the English
# homepage, not the English guides index used by ZH_ONLY.
ZH_ONLY_COURSES = set(catalog_slugs()) | {NOTICES_SLUG}
FAQ['courses/skillspector'] = COURSE_FAQ
FAQ['courses/skill-basics'] = SKILL_BASICS_FAQ
for _guide in GUIDES:
    FAQ[_guide.slug] = [({'zh': question}, {'zh': plain(answer)}) for question, answer in _guide.faq]
PAPERS = json.loads((ROOT / 'content/publications.json').read_text())
CONFIG = json.loads((ROOT / 'site.config.json').read_text())
EMAIL = 'wilbur.wei.cyberai@gmail.com'
ACADEMIC = 'wilbur.wei@saturn.yzu.edu.tw'
CV = 'https://drive.google.com/file/d/1xieEdX66-irNiDhZ4ZV2F09sCOKy4BS9/view?usp=sharing'
NEWS = 'https://yznews.yzu.edu.tw/index.php/zh/yzu-campus-news-zh/1042-3'
ZYELL_NEWS = 'https://www.cse.yzu.edu.tw/news/announcement?id=193'
FONTS_CSS = 'https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&amp;family=Noto+Sans+TC:wght@400;500;600&amp;family=Noto+Serif+TC:wght@500;600;700&amp;display=swap'
e = html.escape

def directory(slug, lang):
    return '/'.join(x for x in [('en' if lang == 'en' else ''), slug] if x)

class Page:
    def __init__(self, slug, lang, base):
        self.slug, self.lang, self.base = slug, lang, base
    def t(self, value): return value[self.lang]
    def l(self, zh, en): return zh if self.lang == 'zh' else en
    def href(self, slug='', lang=None, anchor=None):
        dest = directory(slug, lang or self.lang) or '.'
        source = directory(self.slug, self.lang) or '.'
        rel = posixpath.relpath(dest, source)
        result = './' if rel == '.' else rel + '/'
        return result + ('#' + anchor if anchor else '')
    def asset(self, name):
        path = posixpath.relpath('assets/' + name, directory(self.slug, self.lang) or '.')
        version = hashlib.sha256((ROOT / 'assets' / name).read_bytes()).hexdigest()[:10]
        return path + '?v=' + version
    def url(self, slug=None, lang=None):
        path = directory(self.slug if slug is None else slug, lang or self.lang)
        return self.base + (path + '/' if path else '')
    def link(self, slug, label=None, anchor=None, css='text-link'):
        return f'<a class="{css}" href="{self.href(slug, anchor=anchor)}">{e(label or self.t(PAGES[slug]["label"]))} <span aria-hidden="true">↗</span></a>'
    def mail(self, service):
        zh = self.lang == 'zh'
        names = {'transformation':('AI 賦能轉型洽詢','AI transformation inquiry'),'speaking':('演講邀約','Speaking inquiry'),'training':('企業內訓洽詢','Training inquiry'),'consulting':('顧問需求討論','Consulting inquiry')}
        fields = (['單位／姓名','受眾與人數','主題／目標','日期／時長','地點或線上形式'] if service=='speaking' else ['單位／姓名','團隊角色與人數','現有工具／學習需求','期望成果','預計時程']) if service!='consulting' else ['單位／姓名','業務情境與導入階段','目前問題（請勿包含機密）','期望成果','預計時程']
        english = (['Organisation / name','Audience and size','Topic / goal','Date / duration','Location or online format'] if service=='speaking' else ['Organisation / name','Team roles and size','Tools / learning needs','Desired outcomes','Timeline']) if service!='consulting' else ['Organisation / name','Business context and deployment stage','Current problem (no confidential information)','Desired outcomes','Timeline']
        if service == 'transformation':
            fields = ['單位／姓名','想改善的工作流程','目前瓶頸（請勿包含機密）','現有工具與資料類型','期望改善的指標','預計時程']
            english = ['Organisation / name','Workflow to improve','Current bottleneck (no confidential information)','Existing tools and data types','Desired improvement measures','Timeline']
        body = ('魏老師您好：\n\n' if zh else 'Hello Wilbur,\n\n') + '\n'.join(f'{x}: ' for x in (fields if zh else english))
        body += '\n\n' + ('得知管道（選填）: ' if zh else 'How you found me (optional): ')
        return 'mailto:' + EMAIL + '?' + urlencode({'subject':names[service][0 if zh else 1], 'body':body}, quote_via=quote)
    def button(self, label, url, outline=False):
        inquiry = ' data-inquiry' if url.startswith('mailto:') and '?subject=' in url else ''
        return f'<a class="button{" outline" if outline else ""}" href="{e(url,quote=True)}"{inquiry}>{e(label)} <span aria-hidden="true">↗</span></a>'
    def heading(self, label, title, action=''):
        return f'<div class="section-head"><div><span class="eyebrow">{e(label)}</span><h2>{e(title)}</h2></div>{action}</div>'
    def section(self, body, id=None, tinted=False, css=''):
        classes = 'section' + (' tinted' if tinted else '') + (f' {css}' if css else '')
        return f'<section{f" id=\"{id}\"" if id else ""} class="{classes}"><div class="wrap">{body}</div></section>'

def paragraph(text, css=''):
    return f'<p{f" class=\"{css}\"" if css else ""}>{e(text)}</p>'

def list_html(items): return '<ul>' + ''.join(f'<li>{e(x)}</li>' for x in items) + '</ul>'

def record_card(c,r,compact=False):
    label = STATUS[r['status']][c.lang]
    title = e(c.t(r['title']))
    badge = f'<span class="tag status-{r["status"]}">{e(label)}</span>'
    year = str(r['year']) if r['year'] else c.l('企業演講','Corporate talk')
    if compact:
        return f'<article class="card"><div class="tag-list">{badge}<span class="meta">{year}</span></div><h3>{title}</h3><p class="meta">{e(c.t(r["org"]))}<br>{e(c.t(r["meta"]))}</p>{paragraph(c.t(r["description"]))}{c.link("experience",c.l("查看紀錄","View record"),r["id"])}</article>'
    original = paragraph(r['title']['zh'],'original-title') if c.lang=='en' else ''
    if r['id']=='A11' and c.lang=='zh': original=paragraph(r['title']['en'],'original-title')
    return f'<article class="record" id="{r["id"]}" data-record data-kind="{r["kind"]}"><div class="record-year">{year}</div><div><div class="tag-list">{badge}</div><h3>{title}</h3>{original}<div class="meta">{e(c.t(r["org"]))} · {e(c.t(r["meta"]))}</div>{paragraph(c.t(r["description"]))}</div></article>'

def record_list(c, ids):
    return ''.join(record_card(c,next(r for r in RECORDS if r['id']==id)) for id in ids)

# Training cards only. Experience pages keep the single-line org · meta layout.
# 「至少 3 小時」 is Wilbur's answer for these records, which have no hour count of their own.
TRAINING_AT_LEAST_3 = {'B9', 'B10', 'B11', 'B8', 'B12', 'B14'}

def training_record_list(c, ids):
    return ''.join(training_course_card(c, next(r for r in RECORDS if r['id']==id)) for id in ids)

def training_hours_and_note(c, r):
    """Return (hours line or '', leftover meta note or ''). Hours are omitted when there is no source."""
    meta = c.t(r['meta'])
    zh = c.lang == 'zh'
    if r['id'] in {'B1', 'B6', 'B7'}:
        return (f'時數：{meta}' if zh else f'Hours: {meta}'), ''
    if r['id'] == 'B2':
        parts = meta.split('｜' if zh else ' · ')
        if len(parts) == 2 and parts[0].strip() and parts[1].strip():
            hours = parts[0].strip()
            return (f'時數：{hours}' if zh else f'Hours: {hours}'), parts[1].strip()
        return '', meta
    if r['id'] in TRAINING_AT_LEAST_3:
        return ('時數：至少 3 小時' if zh else 'Hours: at least 3 hours'), meta
    return '', meta

def training_audience(c, r):
    """B6 only. The phrase is already in that record's description."""
    if r['id'] != 'B6':
        return ''
    if c.lang == 'zh':
        desc = r['description']['zh']
        if '面向' not in desc:
            return ''
        audience = desc.split('面向', 1)[1].split('。', 1)[0].strip()
        return f'對象：{audience}' if audience else ''
    desc = r['description']['en']
    if ', for ' not in desc:
        return ''
    audience = desc.split(', for ', 1)[1].rstrip('.').strip()
    return f'Audience: {audience}' if audience else ''

def training_course_card(c, r):
    """Labeled training card. Missing fields are omitted. Experience pages do not use this."""
    label = STATUS[r['status']][c.lang]
    title = e(c.t(r['title']))
    badge = f'<span class="tag status-{r["status"]}">{e(label)}</span>'
    year = str(r['year']) if r['year'] else ''
    org = c.t(r['org'])
    lines = [f'合作單位：{org}' if c.lang == 'zh' else f'Partner: {org}']
    hours, note = training_hours_and_note(c, r)
    if hours:
        lines.append(hours)
    if note:
        lines.append(note)
    audience = training_audience(c, r)
    if audience:
        lines.append(audience)
    meta_html = '<div class="meta">' + '<br>'.join(e(line) for line in lines) + '</div>'
    original = paragraph(r['title']['zh'], 'original-title') if c.lang == 'en' else ''
    return f'<article class="record" id="{r["id"]}" data-record data-kind="{r["kind"]}"><div class="record-year">{year}</div><div><div class="tag-list">{badge}</div><h3>{title}</h3>{original}{meta_html}{paragraph(c.t(r["description"]))}</div></article>'

def service_cards(c):
    cards=[]
    for i,(slug,title,subtitle,desc) in enumerate(SERVICES):
        cards.append(f'<article class="card"><span class="number">0{i+1} / {slug.upper()}</span><h3>{e(c.t(title))}</h3>{paragraph(c.t(subtitle))}{paragraph(c.t(desc))}{c.link(slug,c.l("了解合作方式","Explore this service"))}</article>')
    return '<div class="grid-2">'+''.join(cards)+'</div>'

def faq(c,slug):
    items = ''.join(f'<details><summary>{e(c.t(q))}</summary><p>{render_inline(c, c.t(a))}</p></details>' for q,a in FAQ[slug])
    if slug=='about':
        title = c.l('常見問題：認識魏得恩','Frequently asked questions about Wilbur Wei')
    elif slug=='':
        title = c.l('常見問題：老闆最常問的事','Frequently asked questions: what owners ask most')
    elif slug in ('advisor','guides/who-to-call'):
        title = c.l('常見問題','Frequently asked questions')
    else:
        title = c.l('合作前，你可能想知道','Before we work together')
    return c.section(c.heading('QUESTIONS',title)+'<div class="faq">'+items+'</div>',id='faq')


def guide_byline(c):
    """Name and role under a guide title, beside the dates. No author label.
    Same wording as the site's existing title and positioning line; the name links to the About page."""
    who=f'<a href="{c.href("about")}">{c.l("魏得恩（Wilbur Wei）","Wilbur Wei")}</a>'
    if c.lang=='zh':
        inner=f'{who}｜{e(c.t(TITLE))}・M1RAGE Lab 主持人｜{e(POSITIONING_ZH)}'
    else:
        inner=f'{who}, {e(c.t(TITLE))} · Director, M1RAGE Lab · {e(POSITIONING_EN)}'
    return f'<p class="identity byline">{inner}</p>'

def byline(c, positioning=False, label=None):
    """One-line author/speaker line: name, canonical title, lab role and,
    on guides, the approved positioning line."""
    who=f'<a href="{c.href("about")}">{c.l("魏得恩 Wilbur Wei","Wilbur Wei (魏得恩)")}</a>'
    parts=[c.t(TITLE)+c.l('、M1RAGE Lab 主持人','; Director, M1RAGE Lab')]
    if positioning:
        parts.append(POSITIONING_ZH if c.lang=='zh' else POSITIONING_EN)
    lead=label if label is not None else c.l('作者：','By ')
    return f'<p class="identity byline">{e(lead)}{who}'+''.join(f'{c.l("｜"," · ")}{e(x)}' for x in parts)+'</p>'

def page_hero(c, headline, lead, anchors=None, crumbs=None, eyebrow=None, byline_html='', after_title='', side=''):
    links = '<div class="anchor-nav">'+''.join(f'<a href="#{key}">{e(text)}</a>' for key,text in anchors or [])+'</div>'
    if crumbs is None:
        trail = f'<a href="{c.href()}">{c.l("首頁","Home")}</a> / {e(c.t(PAGES[c.slug]["label"]))}'
    else:
        trail = crumbs
    eye = eyebrow or f'WILBUR WEI / {c.slug.upper()}'
    if side:
        return '<section class="page-hero page-hero-portrait"><div class="wrap"><div class="page-hero-copy">'+f'<div class="breadcrumbs">{trail}</div><span class="eyebrow">{e(eye)}</span><h1>{e(headline)}</h1>'+after_title+paragraph(lead,'lead')+byline_html+links+'</div>'+side+'</div></section>'
    return '<section class="page-hero"><div class="wrap">'+f'<div class="breadcrumbs">{trail}</div><span class="eyebrow">{e(eye)}</span><h1>{e(headline)}</h1>'+after_title+paragraph(lead,'lead')+byline_html+links+'</div></section>'

PORTRAIT_FILE='wilbur-wei-portrait.webp'
PORTRAIT_ALT=bi('魏得恩 Wilbur Wei 的形象照，元智大學資訊工程學系助理教授、M1RAGE Lab 主持人',
               'Headshot of Wilbur Wei (魏得恩), Assistant Professor at Yuan Ze University and Director of M1RAGE Lab')
# Visible only on the About page. The homepage hero has no figcaption.
PORTRAIT_CAPTION=bi('魏得恩 Wilbur Wei，元智大學資訊工程學系助理教授、M1RAGE Lab 主持人。',
                    'Wilbur Wei (魏得恩), Assistant Professor at Yuan Ze University and Director of M1RAGE Lab.')
COURTESY=bi('照片提供：魏得恩','Photo: courtesy of Wilbur Wei')
RD100_AWARD_ID='#award-rd100-2022'
GOLDEN_SHIELD_TEAM_ID='lab/#goldenshield-2026'

def portrait(c, cls, eager=True, caption=False):
    load='fetchpriority="high"' if eager else 'loading="lazy"'
    cap=''
    if caption:
        cap=(f'<figcaption><span class="portrait-caption">{e(c.t(PORTRAIT_CAPTION))}</span> '
             f'<span class="portrait-credit">{e(c.t(COURTESY))}</span></figcaption>')
    return (f'<figure class="portrait {cls}"><img src="{c.asset(PORTRAIT_FILE)}" width="800" height="800" {load} decoding="async" '
            f'alt="{e(c.t(PORTRAIT_ALT),quote=True)}">{cap}</figure>')

# APO-35 award photos.
# R&D 100: photo supplied by Wilbur, identical to the one published by the MOEA Department of Industrial Technology (DOIT) case page; the DOIT file is slightly sharper, so it is used.
# Golden Shield: photo supplied by Wilbur of the third-place team only. Public articles show the same scene from a different frame, so the credit is Wilbur.
AWARD_PHOTOS=[
    dict(id='photo-rd100-2022', file='wilbur-wei-rd100-awards-2022-team.webp', width=2000, height=1472,
         alt=bi('2022 R&D 100 Awards 獲獎記者會，資策會團隊五人戴口罩合影，手持「2022 R&D 100 WINNER」牌，桌前長牌寫著「勒索軟體智能獵捕平台」，右二為光頭、戴眼鏡的魏得恩 Wilbur Wei',
                'Five masked members of the III team at the 2022 R&D 100 Awards press conference, holding “2022 R&D 100 WINNER” signs in front of a banner reading 「勒索軟體智能獵捕平台」; Wilbur Wei (魏得恩), bald and wearing glasses, is second from the right'),
         caption=bi('2022 年我在資策會資安所擔任中心主任，團隊的勒索軟體智能獵捕平台獲得 R&D 100 Awards，右二是我。',
                    'In 2022, while I was a center director at the Cybersecurity Technology Institute (CSTI) of the Institute for Information Industry, our team’s ransomware intelligent hunting platform (勒索軟體智能獵捕平台) won a 2022 R&D 100 Award. I am second from the right.'),
         credit=bi('照片來源：經濟部產業技術司','Photo source: Department of Industrial Technology, Ministry of Economic Affairs'),
         credit_url='https://www.moea.gov.tw/MNS/doit/achievement/AchieveCase.aspx?menu_id=5391&ac_id=1733',
         about_id=RD100_AWARD_ID),
    dict(id='photo-golden-shield-2026', file='wilbur-wei-m1rage-lab-golden-shield-2026-third.webp', width=1024, height=682,
         alt=bi('2026 資安技能金盾獎頒獎台上，魏得恩 Wilbur Wei 所指導的元智大學 M1RAGE Lab 學生隊伍與頒獎人合影，三位學生手持「大專校院組 第三名」與寫有「元智大學 Nullptrtracefishdeleted」的牌子',
                'Award presentation at the 2026 Golden Shield cybersecurity skills competition: three students from M1RAGE Lab at Yuan Ze University, the team advised by Wilbur Wei (魏得恩), with the presenter, holding signs reading 「大專校院組 第三名」 (third place, university and college division) and 「元智大學 Nullptrtracefishdeleted」'),
         caption=bi('2026 年第 21 屆資安技能金盾獎，我指導的 M1RAGE Lab 學生隊伍 Nullptrtracefishdeleted 獲得大專校院組第三名。',
                    'At the 21st Cybersecurity Skills Golden Shield Award (資安技能金盾獎) in 2026, Nullptrtracefishdeleted, the M1RAGE Lab student team I advised, won third place in the university and college division.'),
         credit=COURTESY,
         credit_url=None,
         about_id=GOLDEN_SHIELD_TEAM_ID),
]

def award_photo_figure(c, ph):
    """Same figure markup as the About page award photos."""
    if ph['credit_url']:
        credit=f'<a class="award-photo-credit" href="{e(ph["credit_url"],quote=True)}" target="_blank" rel="noopener">{e(c.t(ph["credit"]))} ↗</a>'
    else:
        credit=f'<span class="award-photo-credit">{e(c.t(ph["credit"]))}</span>'
    return (f'<figure class="award-photo"><img src="{c.asset(ph["file"])}" width="{ph["width"]}" height="{ph["height"]}" loading="lazy" decoding="async" alt="{e(c.t(ph["alt"]),quote=True)}">'
            f'<figcaption><span class="award-photo-caption">{e(c.t(ph["caption"]))}</span> '
            f'{credit}</figcaption></figure>')

def golden_shield_photo():
    return next(ph for ph in AWARD_PHOTOS if ph['id']=='photo-golden-shield-2026')

_PRESS_MONTHS=(None,'January','February','March','April','May','June','July','August','September','October','November','December')

def press_date_label(c, iso):
    year, month, day=(int(part) for part in iso.split('-'))
    return c.l(f'{year} 年 {month} 月 {day} 日', f'{day} {_PRESS_MONTHS[month]} {year}')

def press_link(c, item, blank=False):
    label=f'{item["publisher"]}{c.l("：",": ")}{c.t(item["title"])}'
    target=' target="_blank"' if blank else ''
    return f'<a href="{e(item["url"],quote=True)}" rel="noopener"{target}>{e(label)}</a>'

def press_articles(items):
    """schema.org NewsArticle nodes. The Chinese title is the published headline."""
    articles=[]
    for item in items:
        title=item['title']['zh']
        articles.append({
            '@type':'NewsArticle',
            '@id':item['url']+'#newsarticle',
            'url':item['url'],
            'name':title,
            'headline':title,
            'inLanguage':'zh-Hant',
            'datePublished':item['date'],
            'publisher':{'@type':'Organization','name':item['publisher'],'url':item['publisher_url']},
        })
    return articles

def attach_press(node, items):
    """Hang each report on the team as subjectOf, and point citation at it.

    The NewsArticle object lives on subjectOf, so the page has one copy of its
    @id. citation refers to that same @id.
    """
    articles=press_articles(items)
    if not articles:
        return []
    subject=node.get('subjectOf')
    if subject is None:
        subject_list=[]
    elif isinstance(subject, list):
        subject_list=list(subject)
    else:
        subject_list=[subject]
    subject_list.extend(articles)
    node['subjectOf']=subject_list
    node['citation']={'@id':articles[0]['@id']} if len(articles)==1 else [{'@id':art['@id']} for art in articles]
    return []

def press_status_note(c, achievement, *, blank=False, with_date=False):
    items=achievement.get('press') or []
    if not items:
        return ''
    bits=[]
    for item in items:
        link=press_link(c, item, blank=blank)
        if with_date:
            link+=e(c.l(f'（{press_date_label(c, item["date"])}）', f' ({press_date_label(c, item["date"])})'))
        bits.append(link)
    return f'<p class="status-note">{c.l("媒體報導：","Press coverage: ")}{c.l("、"," · ").join(bits)}</p>'

def press_summary_html(c, achievement):
    return ''.join(paragraph(c.t(item['summary'])) for item in achievement.get('press') or [])

def award_photos_section(c):
    figs=''.join(award_photo_figure(c, ph) for ph in AWARD_PHOTOS)
    head=c.heading(c.l('獲獎照片 / AWARD PHOTOS','AWARD PHOTOS'),c.l('兩張獲獎照片','Two award photos'))
    # APO-35: speaking photos will be added here once Wilbur provides them. No placeholder image is shown.
    note=''
    ach=next((a for a in STUDENT_ACHIEVEMENTS if a['id']=='goldenshield-2026'), None)
    if ach:
        note=press_status_note(c, ach, with_date=True)
    return c.section(head+'<div class="award-photos">'+figs+'</div>'+note,id='award-photos',tinted=True)

# APO-36 training photos: 自強基金會 computer-lab classes, supplied by Wilbur on 2026-12-17 (credit 「照片提供：魏得恩」, no link).
# Source files 08, 09, 12 and 06 in /workspace/geo/photos_src/ctci_training_wilbur_provided/. Captions use only what the photos show; no dates or course names.
TRAINING_PHOTOS=[
    dict(id='photo-ctci-ollama', file='wilbur-wei-ctci-training-ollama.webp', width=1600, height=1200,
         alt=bi('元智大學助理教授魏得恩 Wilbur Wei 在自強基金會電腦教室手持麥克風授課，身後投影畫面是 Ubuntu 虛擬機終端機執行 ollama pull gemma3:4b，前方學員背對鏡頭坐在電腦前',
                'Wilbur Wei (魏得恩), Assistant Professor at Yuan Ze University, holding a microphone while teaching in a computer classroom at the Tze-Chiang Foundation of Science & Technology (TCFST); the projected screen shows a terminal running ollama pull gemma3:4b, and participants sit at their computers with their backs to the camera'),
         caption=bi('我在自強基金會的電腦教室示範用 ollama 下載並執行本地模型 gemma3:4b。',
                    'I demonstrate how to download and run the local model gemma3:4b with Ollama in a computer classroom at the Tze-Chiang Foundation of Science & Technology (TCFST).')),
    dict(id='photo-ctci-llm-defense', file='wilbur-wei-ctci-training-llm-defense.webp', width=1600, height=1200,
         alt=bi('元智大學助理教授魏得恩 Wilbur Wei 在自強基金會電腦教室前方講解，投影片標題為「LLM 作為防禦工具與其風險」，學員背對鏡頭坐在各自的電腦前',
                'Wilbur Wei (魏得恩), Assistant Professor at Yuan Ze University, teaching at the front of a computer classroom at the Tze-Chiang Foundation of Science & Technology (TCFST), with the slide 「LLM 作為防禦工具與其風險」 (LLMs as a defensive tool and their risks) on the screen and participants seated at their computers'),
         caption=bi('我在自強基金會的電腦教室講解投影片「LLM 作為防禦工具與其風險」。',
                    'I go through the slide 「LLM 作為防禦工具與其風險」 (LLMs as a defensive tool and their risks) with a class at TCFST.')),
    dict(id='photo-ctci-llm-usage', file='wilbur-wei-ctci-training-llm-usage-patterns.webp', width=1600, height=1200,
         alt=bi('元智大學助理教授魏得恩 Wilbur Wei 站在自強基金會電腦教室前方，投影片標題為「六大 LLM 使用模式（跨場景）」，學員坐在電腦前，桌上有講義',
                'Wilbur Wei (魏得恩), Assistant Professor at Yuan Ze University, standing at the front of a computer classroom at the Tze-Chiang Foundation of Science & Technology (TCFST) beside the slide 「六大 LLM 使用模式（跨場景）」 (six LLM usage patterns across scenarios), with participants at their computers and handouts on the desks'),
         caption=bi('我在自強基金會說明投影片「六大 LLM 使用模式（跨場景）」，學員在座位上跟著操作。',
                    'I explain the slide 「六大 LLM 使用模式（跨場景）」 (six LLM usage patterns across scenarios) at TCFST while participants work at their computers.')),
    dict(id='photo-ctci-hands-on', file='wilbur-wei-ctci-training-hands-on.webp', width=1477, height=1108,
         alt=bi('元智大學助理教授魏得恩 Wilbur Wei 在自強基金會電腦教室前方俯身查看學員的電腦畫面，其他學員背對鏡頭在各自的電腦前實作',
                'Wilbur Wei (魏得恩), Assistant Professor at Yuan Ze University, leaning over to look at a participant’s screen at the front of a computer classroom at the Tze-Chiang Foundation of Science & Technology (TCFST), while other participants work at their own computers'),
         caption=bi('實作時間，我走到學員座位旁，一起看操作畫面。',
                    'During the hands-on part of the class, I go over to a participant’s desk to look at their work together.')),
]

def training_photos_section(c):
    credit=c.t(COURTESY)
    figs=''
    for ph in TRAINING_PHOTOS:
        figs+=(f'<figure class="training-photo"><img src="{c.asset(ph["file"])}" width="{ph["width"]}" height="{ph["height"]}" loading="lazy" decoding="async" alt="{e(c.t(ph["alt"]),quote=True)}">'
               f'<figcaption><span class="training-photo-caption">{e(c.t(ph["caption"]))}</span> '
               f'<span class="training-photo-credit">{e(credit)}</span></figcaption></figure>')
    head=c.heading(c.l('上課照片 / CLASSROOM PHOTOS','CLASSROOM PHOTOS'),c.l('我在自強基金會的上課照片','Photos from my classes at TCFST'))
    return c.section(head+'<div class="training-photos">'+figs+'</div>',id='training-photos')

def profile_section(c, id='about'):
    role_cards=[]
    for i,(kind,title,desc) in enumerate(ROLES,1):
        if kind=='academic':
            links=c.link('lab','M1RAGE Lab')+f'<a class="text-link" href="{FACULTY_URL}">{c.l("元智資工教師介紹","University faculty profile")} ↗</a>'
        elif kind=='government':
            links=c.link('consulting',c.l('顧問合作方向','Consulting approach'))
        else:
            links=c.link('experience','SEMICON Taiwan 2025','A11')
        role_cards.append(f'<article class="profile-role profile-role-{kind}"><span class="role-number">ROLE 0{i}</span><h3>{e(c.t(title))}</h3>{paragraph(c.t(desc))}<div class="role-links">{links}</div></article>')
    intro=c.l('很多人問我：你到底是教授、顧問，還是政府委員？我的答案是：三者都是，也因為三者兼具，我看到的威脅風景才完整。',
              'People often ask: are you a professor, a consultant or a government committee member? My answer is all three. Working across these roles gives me a fuller view of the threat landscape.')
    highlight=c.l('當 AI Agent 開始自主執行任務、生成式 AI 被整合進企業核心系統，攻擊面與以往截然不同。身為 AI 資安顧問與 AI 資安講師，我不只研究這些新型威脅，更幫組織在技術落地前就把防禦架構想清楚。',
                  'When AI agents begin executing tasks autonomously and generative AI enters core business systems, the attack surface changes fundamentally. As an AI security consultant and speaker, I study these emerging threats and help organisations think through their defensive architecture before deploying the technology.')
    title=c.l('一位在課堂、政府<br>與企業之間穿梭的<br>AI 資安顧問','An AI security consultant<br>across academia,<br>government and industry')
    left=f'<div class="profile-intro"><span class="eyebrow">{c.l("關於我 / ABOUT","ABOUT / PERSPECTIVE")}</span><h2>{title}</h2>'+paragraph(intro,'lead')+'<div class="profile-highlight">'+paragraph(highlight)+'</div>'+paragraph(c.l('這三個角色告訴我同一件事：AI 時代的資安問題，從來不只是技術問題，更是管理決策與組織文化的問題。','These three roles have taught me the same lesson: cybersecurity in the AI era is as much about management decisions and organisational culture as it is about technology.'))
    left+=paragraph(c.l('在資安專業之外，也提供 AI 賦能轉型服務：協助企業盤點流程、評估 AI 導入機會，並結合團隊培訓與安全要求。','Alongside my security practice, I offer AI transformation services: assess workflows and adoption opportunities, with team training and security requirements considered together.'))+c.link('transformation',c.l('AI 賦能轉型服務','AI transformation services'))
    if c.slug!='about': left+=c.link('about',c.l('認識完整經歷','Explore my background'))
    return c.section('<div class="profile-layout">'+left+'</div><div class="profile-roles">'+''.join(role_cards)+'</div></div>',id=id)

def achievements_section(c):
    targets=[c.href('about'),c.href('consulting'),c.href('research',anchor='publications'),c.href('research',anchor='awards')]
    metrics=''.join(f'<a class="achievement-number" href="{href}"><strong>{value}</strong><span>{e(c.t(label))}</span></a>' for (value,label),href in zip(METRICS,targets))
    award=f'<div class="recognition"><span class="recognition-year" aria-hidden="true">2022</span><div><h3>2022 R&amp;D 100 Awards</h3>{paragraph(c.t(AWARD_DESCRIPTION))}<a class="text-link" href="{CV}" target="_blank" rel="noopener">{c.l("查看專業簡歷","Professional CV")} ↗</a></div></div>'
    content='<div><span class="eyebrow">'+c.l('代表成就 / ACHIEVEMENTS','ACHIEVEMENTS')+'</span><h2>'+c.l('數字背後，是真實<br>解決過的問題','Behind the numbers,<br>real problems addressed')+'</h2>'+paragraph(c.t(ACHIEVEMENT_INTRO))+award+'</div>'
    return c.section('<div class="achievement-layout"><div><div class="achievement-grid">'+metrics+'</div>'+paragraph(c.t(METRIC_CONTEXT),'metric-context')+'</div>'+content+'</div>',id='achievements')

def home(c):
    hero_title=c.l('讓 AI 成為<br>你的<em>資安護盾</em>','Make AI<br>your <em>cyber shield</em>')
    tags=[('primary','AI 資安講師','AI security speaker','speaking'),('primary','AI 資安顧問','AI security consultant','consulting'),('secondary','AI Agent 資安','AI agent security','consulting'),('secondary','生成式 AI 資安','Generative AI security','training'),('tertiary','零信任架構','Zero trust architecture','consulting'),('tertiary','AI 賦能轉型','AI transformation','transformation')]
    chips='<div class="hero-keywords">'+''.join(f'<a class="expertise-tag {color}" href="{c.href(slug)}">{e(c.l(zh,en))}</a>' for color,zh,en,slug in tags)+'</div>'
    actions=c.button(c.l('邀請演講／顧問洽詢','Speaking / consulting inquiry'),'#contact')+c.button(c.l('了解服務項目','Explore services'),'#services',True)
    trust=[('10+',c.l('年產官學研資歷','years across industry, government and academia'),c.href('about')),('10+',c.l('政府與企業 AI 專案','government and enterprise AI projects'),c.href('consulting')),('7',c.l('筆論文發表紀錄｜2025–2026','publication records · 2025–2026'),c.href('research')),('R&D 100',c.l('2022 R&D 100 Awards','2022 R&D 100 Awards'),'#achievements')]
    proof='<div class="hero-trust">'+''.join(f'<a href="{href}" class="trust-item"><strong class="trust-value{ " trust-award" if value=="R&D 100" else ""}">{e(value)}</strong><span>{e(label)}</span></a>' for value,label,href in trust)+'</div>'
    result=f'<section class="hero hero-profile" id="hero"><div class="wrap hero-with-portrait"><div class="hero-copy"><span class="eyebrow">{c.l("AI 資安講師 × AI 資安顧問・產官學研三棲專家","AI SECURITY SPEAKER × CONSULTANT · INDUSTRY / GOVERNMENT / ACADEMIA")}</span><h1>{hero_title}</h1>'+paragraph(c.l('魏得恩 Wilbur Wei｜'+TITLE['zh']+'・M1RAGE Lab 主持人','Wilbur Wei (魏得恩) / Te-En Wei · '+TITLE['en']+' · Director, M1RAGE Lab'),'identity')+'<p class="lead">'+e(c.l(POSITIONING_ZH,POSITIONING_EN))+'<br>'+c.l('我當企業主的資安幕僚，用老闆聽得懂的話，把資安變成公司做得到的事。<br>專精 AI Agent 資安風險、生成式 AI 防護策略、零信任架構導入<br class="desktop-break">與 Active Directory 勒索軟體防禦。','I advise business owners on cybersecurity in plain language and turn it into steps their companies can actually take.<br>My work covers AI agent risks, generative AI security, zero trust architecture and Active Directory ransomware defence.')+'</p>'+chips+f'<div class="actions">{actions}</div></div>'+portrait(c,'portrait-hero')+f'{proof}</div></section>'
    result+=profile_section(c)
    owner_callout='<div class="callout"><h3>'+e(c.l('給還不熟悉資安的企業主','For business owners'))+'</h3>'+paragraph(c.l('公司如果沒有資安主管，或報告看不懂，可以先看這兩個說明。','If there is no security lead in-house, or the reports are hard to follow, start with these two pages.'))+'<div class="actions">'+c.button(c.l('企業主資安幕僚','Advisor beside the owner'),c.href('advisor'))+c.button(c.l('老闆不懂資安，該找誰？','Who to call'),c.href('guides/who-to-call'),True)+'</div></div>'
    result+=c.section(c.heading('WAYS TO WORK TOGETHER',c.l('從你的需求，開始合作。','Start with what your organisation needs.'))+service_cards(c)+owner_callout,id='services',tinted=True)
    topics=''.join(f'<div class="topic"><h3>{e(c.t(t))}</h3>{paragraph(c.t(d))}</div>' for t,d in TOPICS)
    result+=c.section('<div class="split"><div><span class="eyebrow">FOCUS</span><h2>'+c.l('同時看見技術風險<br>與管理決策。','Technical risk.<br>Management decisions.')+'</h2>'+paragraph(c.l('從資料、權限到工作流程，讓 AI 安全與企業需求接得起來。','Connect AI security to your business through data, permissions and workflows.'))+'</div><div>'+topics+'</div></div>',id='topics')
    result+=achievements_section(c)
    cards=''.join(record_card(c,next(r for r in RECORDS if r['id']==id),True) for id in ['A11','A1','A2','B1'])
    result+=c.section(c.heading('SELECTED EXPERIENCE',c.l('不同受眾，不同的切入方式。','Different audiences. Different starting points.'),c.link('experience',c.l('查看完整紀錄','All records')))+'<div class="grid-2">'+cards+'</div>',id='portfolio',tinted=True)
    result+=c.section(c.heading('RESEARCH',c.l('以研究支撐專業判斷。','Research that informs practice.'),c.link('research',c.l('論文與獎項','Publications & awards')))+'<div class="grid-2">'+''.join(f'<article class="card"><span class="number">{p["year"]} / CISC</span><h3>{e(p["slug"].upper())}</h3>{paragraph(c.t(p["description"]))}{c.link("research",c.l("研究摘要與書目","Read the research"),p["slug"])}</article>' for p in [PAPERS[0],PAPERS[4]])+'</div><div class="callout">'+c.link('research',c.l('FY115 國科會計畫：LLM 驅動紅隊代理平台','FY115 NSTC project: LLM-driven red team agent platform'),RESEARCH_PROJECTS[0]['slug'])+'</div>',id='research-highlights')
    result+=c.section(c.heading('COLLABORATION',c.l('產學合作，連結研究與實務。','Connecting research and industry.'))+'<div class="grid-2"><article class="card"><h3>'+c.l('竣盟科技｜Billows Tech.','Billows Tech.')+'</h3>'+paragraph(c.l('共同推動資安欺敵誘捕產學合作，結合學術研究與產業場景。','Industry–academia collaboration on cybersecurity deception, connecting research with operational contexts.'))+f'<a class="text-link" href="{NEWS}">{c.l("元智大學合作報導","Yuan Ze University report")} ↗</a></article><article class="card"><h3>'+c.l('勤晁科技｜Zyell Solutions','Zyell Solutions')+'</h3>'+paragraph(c.l('AI 驅動異常行為偵測引擎（SEDE）研發合作，聚焦以行為分析支持資安防禦。','Research collaboration on the SEDE AI-driven anomaly-detection engine, focusing on behavioural analysis for cyber defence.'))+f'<a class="text-link" href="{ZYELL_NEWS}">{c.l("元智資工勤晁合作公告","Yuan Ze–Zyell collaboration announcement")} ↗</a></article></div>',id='cases')
    result+=faq(c,'')
    return result+lab_feature(c)

def lab_feature(c):
    return f'''<section class="lab-feature" id="mirage-lab"><div class="wrap lab-feature-grid">
<div class="lab-feature-logo"><img src="{c.asset('mirage-logo-white.png')}" width="688" height="764" loading="lazy" decoding="async" alt="M1RAGE Lab Logo"></div>
<div><span class="eyebrow">YUAN ZE UNIVERSITY / CSE</span><h2>M1RAGE Lab</h2>
<p class="lab-feature-name">{c.l(LAB_ZH,'AI agent security · Red teaming · Zero trust')}</p>
{paragraph(c.l('元智大學資訊工程學系。研究 AI 代理人授權與攻防驗證，並規劃拓展至無人機、機器人通訊資安，以及 PUF 硬體資安應用。','Based in Computer Science and Engineering at Yuan Ze University. Research on AI agent authorisation and defence, with planned directions in communication security for drones and robots, and PUF hardware security applications.'))}
{''.join(paragraph(c.t(a['statement'])) for a in STUDENT_ACHIEVEMENTS)}
{c.link('lab',c.l('認識 M1RAGE Lab','Explore M1RAGE Lab'))}</div></div></section>'''

def achievement_figure(c,a):
    """Optional result graphic: WebP with a JPEG fallback, fixed dimensions, lazy loaded."""
    img=a.get('image')
    if not img:
        return ''
    stem=img['file']
    return (f'<figure class="result-figure"><picture><source type="image/webp" srcset="{c.asset(stem+".webp")}">'
            f'<img src="{c.asset(stem+".jpg")}" width="{img["width"]}" height="{img["height"]}" loading="lazy" decoding="async" alt="{e(c.t(img["alt"]),quote=True)}"></picture>'
            f'<figcaption>{e(c.t(img["caption"]))}</figcaption></figure>')

def achievement_figures(c,a):
    """Result graphic, with the Golden Shield team photo beside it on /lab/.

    The photo is the same file as the About page. award-photos stacks to one column on narrow screens.
    """
    graphic=achievement_figure(c,a)
    if a['id']!='goldenshield-2026':
        return graphic
    return '<div class="award-photos">'+award_photo_figure(c, golden_shield_photo())+graphic+'</div>'

def student_achievements_section(c):
    """Render /lab/ student competition results (team names only, with sources)."""
    if not STUDENT_ACHIEVEMENTS:
        return ''
    cards=[]
    for a in STUDENT_ACHIEVEMENTS:
        sources=c.l('、',' · ').join(f'<a href="{e(url,quote=True)}" rel="noopener">{e(c.t(label))}</a>' for label,url in a['sources'])
        cards.append(f'<article class="card" id="{a["id"]}"><span class="tag">{a["year"]}</span><h3>{e(c.t(a["title"]))}</h3><p><strong>{c.l("隊伍：","Team: ")}</strong>{e(a["team"])}</p>'
                     +paragraph(c.t(a['statement']))+paragraph(c.t(a['context']))+achievement_figures(c,a)
                     +f'<p class="status-note">{c.l("競賽資訊來源：","Competition details: ")}{sources}</p>'
                     +press_status_note(c, a)+press_summary_html(c, a)+'</article>')
    body=c.heading('STUDENT ACHIEVEMENTS',c.l('學生競賽成果','Student competition results'))
    body+=paragraph(c.l('M1RAGE Lab 的學生以攻防實作參與國內資安競賽。以下列出競賽名稱、組別、名次與隊伍名稱。','M1RAGE Lab students take part in national cybersecurity competitions through hands-on offence and defence work. Each entry lists the competition, division, placing and team name.'))
    return c.section(body+''.join(cards),id='student-achievements')

def community_partnership_section(c):
    """Render /lab/ community-partner blocks. Wording switches after event_date."""
    blocks = []
    first_id = None
    for ev in COMMUNITY_EVENTS:
        upcoming = event_is_upcoming(ev)
        first_id = first_id or ev['id']
        link = (
            f'<p><a href="{e(ev["event_url"], quote=True)}" rel="noopener">{e(c.t(ev["link_label"]))}</a></p>'
        )
        blocks.append(
            c.heading('COMMUNITY', c.t(ev['heading']))
            + paragraph(c.t(ev['lead_upcoming' if upcoming else 'lead_past']))
            + paragraph(c.t(ev['when_where']))
            + link
        )
    if not blocks:
        return ''
    return c.section(''.join(blocks), id=first_id, tinted=True)

def lab(c):
    academic_mail = 'mailto:' + ACADEMIC + '?' + urlencode({
        'subject':c.l('M1RAGE Lab 研究合作洽詢','M1RAGE Lab research inquiry'),
        'body':c.l('魏老師您好：\n\n姓名／單位：\n研究主題或問題：\n合作構想：\n預計時程：\n\n得知管道（選填）：',
                   'Hello Wilbur,\n\nName / organisation:\nResearch topic or question:\nCollaboration idea:\nTimeline:\n\nHow you found me (optional):')
    }, quote_via=quote)
    result=f'''<section class="lab-hero"><div class="wrap">
<div class="breadcrumbs"><a href="{c.href()}">{c.l('首頁','Home')}</a> / M1RAGE Lab</div>
<div class="lab-hero-grid"><div><span class="eyebrow">YUAN ZE UNIVERSITY / CSE</span><h1>M1RAGE Lab</h1>
<p class="lab-subtitle">{LAB_ZH}</p><p class="lab-affiliation">{e(c.t(LAB_AFFILIATION))}</p>
<p class="lab-statement">{c.l('理解攻擊如何發生，<br>驗證防禦如何成立。','Understand the attack.<br>Evaluate the defence.')}</p>
<div class="anchor-nav"><a href="#lab-profile">{c.l('認識實驗室','About the lab')}</a><a href="#lab-directions">{c.l('研究方向','Research areas')}</a><a href="#projects">{c.l('研究計畫','Projects')}</a><a href="#emerging-directions">{c.l('未來方向','Future directions')}</a><a href="#student-achievements">{c.l('學生成果','Student results')}</a><a href="#openlab-2026">{c.l('社群合作','Community')}</a><a href="#lab-collaboration">{c.l('研究合作','Collaborate')}</a></div></div>
<div class="lab-emblem"><img src="{c.asset('mirage-logo-white.png')}" width="688" height="764" decoding="async" alt="M1RAGE Lab — {LAB_ZH}"><span>AI AGENTS · RED TEAMING · ZERO TRUST</span></div></div></div></section>'''
    profile=f'''<div class="lab-profile-grid"><div><span class="eyebrow">THE LAB</span><h2>{c.l('從攻防情境，提出可以驗證的問題。','Turn attack and defence scenarios into testable questions.')}</h2></div><div>{paragraph(c.t(LAB_INTRO),'lead')}<div class="lab-advisor"><img src="{c.asset('mirage-logo-dark.png')}" width="688" height="764" loading="lazy" decoding="async" alt="M1RAGE Lab Logo"><span>{c.l('主持','Director')}</span><strong>{c.l('魏得恩 Wilbur Wei','Wilbur Wei / Te-En Wei')}</strong><p>{c.l('元智大學資訊工程學系助理教授','Assistant Professor, Computer Science and Engineering, Yuan Ze University')}</p>{c.link('about',c.l('教師經歷與專業背景','Faculty background'))}</div></div></div>'''
    result+=c.section(profile,id='lab-profile')
    result+=student_achievements_section(c)
    directions=[]
    for number,title,question,desc,papers in LAB_DIRECTIONS:
        links=''.join(c.link('research',label,slug) for slug,label in papers)
        directions.append(f'<article class="lab-research-card"><span class="number">{number}</span><h3>{e(c.t(title))}</h3><p class="lab-question">{e(c.t(question))}</p>{paragraph(c.t(desc))}<div class="lab-paper-links"><small>{c.l("相關研究","Related papers")}</small>{links}</div></article>')
    result+=c.section(c.heading('RESEARCH AREAS',c.l('三個相互連結的研究方向','Three connected research areas'))+'<div class="grid-3">'+''.join(directions)+'</div>',id='lab-directions',tinted=True)
    result+=research_projects(c)
    result+=future_research(c)
    research_body=c.heading('RELATED PUBLICATIONS',c.l('以研究成果，說明問題與方法。','Explore the questions through published work.'),c.link('research',c.l('閱讀完整論文書目','Full publication list')))
    research_body+=paragraph(c.l('主持人與共同作者的相關研究包含 AHAF、HMELF、MARS、STIE-ZTA，以及 AD 風險與 APT 情資分析。研究頁保留各篇論文的作者、發表出處及研究範圍。','Related work by the Director and co-authors includes AHAF, HMELF, MARS, STIE-ZTA, AD risk and APT intelligence analysis. The research page provides author lists, publication venues and the scope of each study.'))
    result+=c.section(research_body)
    result+=community_partnership_section(c)
    result+=f'''<section class="lab-collaboration" id="lab-collaboration"><div class="wrap lab-profile-grid"><div><span class="eyebrow">RESEARCH & COLLABORATION</span><h2>{c.l('一起釐清值得研究的問題。','Find a research question worth investigating.')}</h2></div><div>{paragraph(c.l('歡迎就 AI 代理人安全、攻防驗證與零信任，以及規劃中的無人機／機器人通訊資安、PUF 硬體資安應用討論學術或產學合作。來信可簡述研究問題、已有背景與合作構想。','For academic or industry research on AI agent security and zero trust, or planned work on drone / robot communication security and PUF applications, share the research question, relevant background and your collaboration idea.'))}<div class="actions">{c.button(c.l('討論研究合作','Discuss research collaboration'),academic_mail)}</div><p class="lab-email"><a href="mailto:{ACADEMIC}">{ACADEMIC}</a></p></div></div></section>'''
    return result

def speaking(c):
    result=page_hero(c,c.l('讓受眾聽得懂，也知道如何行動。','Talks that connect understanding with action.'),c.l('為主管、產業公協會與教育機構，把 AI 應用機會、流程改善與使用風險轉成聽眾能判斷的情境。先確認受眾與活動目標，再選擇案例、深度與形式。','For leaders, industry associations and educators: explore AI opportunities, workflow improvements and risks through situations the audience can reason about. We start with the audience and the purpose of the event.'),[('talk-topics',c.l('演講方向','Topics')),('selected',c.l('代表紀錄','Selected records')),('faq',c.l('邀約問題','Questions'))],byline_html=byline(c,label=''))
    result+=c.section(c.heading('TOPICS',c.l('可以從這些問題切入。','Questions we can explore together.'))+'<div class="grid-2">'+''.join(f'<article class="card"><h3>{e(c.t(t))}</h3>{paragraph(c.t(d))}</article>' for t,d in TOPICS)+'</div>',id='talk-topics')
    result+=c.section(c.heading('SELECTED TALKS',c.l('從製造業現場到校務決策。','From manufacturing operations to campus decisions.'),c.link('experience',c.l('所有演講與授課','All speaking & teaching')))+record_list(c,['A11','A1','A2','A3','A4','A9','A10']),id='selected',tinted=True)
    result+=c.section(c.heading('FORMAT',c.l('時長與互動，配合活動目的。','A format that fits the purpose.'))+paragraph(c.l('已有研討會短講、兩小時研習及三小時企業培訓紀錄。可以討論案例解說、問答與情境練習的配置；課程時數依活動與學習目標確認。','Past engagements include conference talks, two-hour seminars and three-hour corporate sessions. We can discuss the balance of examples, questions and scenario exercises.'))+c.button(c.l('提供活動需求','Send an event brief'),c.mail('speaking')))
    upcoming=[r['id'] for r in RECORDS if r['kind']=='talk' and r['status']=='scheduled']
    if upcoming: result+=c.section(c.heading('UPCOMING',c.l('已排定的演講','Scheduled talks'))+record_list(c,upcoming),id='upcoming')
    return result+faq(c,'speaking')

def training(c):
    result=page_hero(c,c.l('把安全判斷，練進團隊的工作裡。','Build security judgement into the team’s work.'),c.l('從管理者、一般同仁到技術團隊，依工作情境安排課綱與練習。先了解現有工具與學習目標，再討論時數、環境與交付方式。','For managers, general staff and technical teams. We shape the curriculum around work scenarios, existing tools and learning goals before deciding on duration and exercises.'),[('audiences',c.l('分眾課程','Audiences')),('courses',c.l('歷年課程','Course records')),('methods',c.l('教材方法','Courseware'))],byline_html=byline(c,label=''))
    audiences=[(bi('主管與管理團隊','Leaders and managers'),bi('AI 應用情境排序、流程效益評估、導入風險與治理決策。','AI use-case priorities, workflow value, adoption risks and governance decisions.')),(bi('一般同仁與跨部門團隊','General staff and cross-functional teams'),bi('文件整理、企業知識查詢與 AI 工作流，搭配資料判斷、查核與安全使用。','Document workflows, internal knowledge queries and AI-assisted work, with data handling, verification and safe use.')),(bi('資安、IT 與研發團隊','Security, IT and engineering teams'),bi('AI 工具串接與試點評估、LLM 威脅建模、AI 輔助 SOC、滲透與誘捕防禦，依先備能力安排實作。','AI tool integration and pilot evaluation, LLM threat modelling, AI-assisted SOC work, penetration testing and deception labs matched to prerequisites.'))]
    result+=c.section(c.heading('AUDIENCES',c.l('先確認誰要學，再決定怎麼教。','Start with who is learning.'))+'<div class="grid-3">'+''.join(f'<article class="card"><h3>{e(c.t(t))}</h3>{paragraph(c.t(d))}</article>' for t,d in audiences)+'</div>',id='audiences')
    result+=c.section(c.heading('COURSE RECORDS',c.l('自強基金會｜2024–2026','TCFST | 2024–2026'))+paragraph(c.l('以下為自強基金會課程紀錄。每筆保留進行狀態，方便參考主題與內容深度。','Past courses at Tze-Chiang Foundation of Science & Technology. Each entry retains its status.'))+training_record_list(c,['B1','B6','B7','B9','B10','B11','B8']),id='courses',tinted=True)
    result+=training_photos_section(c)
    result+=c.section(c.heading('GOVERNMENT TRAINING',c.l('資安署相關授課經驗','Government training experience'))+training_record_list(c,['B12','B14'])+c.link('experience',c.l('查看授課與合作紀錄','View teaching and collaboration records')))
    result+=c.section(c.heading('OTHER COURSES',c.l('其他課程紀錄','Other course records'))+training_record_list(c,['B2','B15','B3']),id='other-courses')
    if c.lang=='zh':
        result+=c.section(c.heading('ONLINE COURSES','線上課程')+paragraph('公開的線上課程放在線上課程專區，可以自行閱讀。建議先上入門，再上 SkillSpector。')+c.link('courses','前往線上課程專區')+c.link('courses/skill-basics','Skill 入門線上課程')+c.link('courses/skillspector','SkillSpector 線上課程：安裝 AI agent skill 前的安全檢查'),id='online-courses')
    result+=transformation_training(c)
    result+=c.section(c.heading('COURSEWARE',c.l('課綱之外，也準備好學習環境。','Prepare the learning environment, too.'))+paragraph(c.l('教材製作包含來源查核、學員環境實跑與情境練習設計。以合成資料或適合教學的案例支持練習，並依課程需求確認工具與版本。','Courseware development includes source verification, testing in the learner’s environment and scenario design. Exercises use synthetic data or suitable teaching cases, with tools and versions checked for each course.'))+c.link('teaching',c.l('閱讀教材與教學方法','Read the teaching approach')),id='methods',tinted=True)
    return result+faq(c,'training')

def consulting(c):
    result=page_hero(c,c.l('讓安全要求，進入真正的導入決策。','Bring security into deployment decisions.'),c.l('從你的業務情境與系統現況出發，釐清流程瓶頸、AI 導入機會與安全要求，討論可執行的改善順序。','Start with your business context and systems, clarify workflow bottlenecks, AI opportunities and security requirements, and agree on practical priorities.'),[('scope',c.l('顧問方向','Areas')),('process',c.l('合作流程','Process')),('evidence',c.l('相關經驗','Experience'))])
    scopes=[(bi('AI 系統與 Agent 安全','AI systems and agent security'),bi('梳理模型、工具、資料與使用者之間的信任邊界，討論提示注入、權限與人工確認。','Map trust boundaries across models, tools, data and users; discuss prompt injection, permissions and human approval.')),(bi('零信任與 AD 風險','Zero trust and AD risk'),bi('從身分、存取路徑與帳號影響程度，討論架構與改善優先順序。','Review identity, access paths and account impact to prioritise architectural improvements.')),(bi('AI 輔助偵測與安全營運','AI-assisted detection and operations'),bi('評估資料、偵測方法與工作流程的配合方式，討論誤報、分析依據與人員決策。','Examine how data, detection methods and workflows fit together, including false alerts, evidence and analyst decisions.')),(bi('治理與稽核準備','Governance and audit preparation'),bi('盤點政策、控制措施及證據，協助團隊釐清資安治理與 ISO 27001 相關準備工作。','Review policies, controls and evidence to clarify security governance and ISO 27001 preparation work.')),(bi('AI 導入與流程優化','AI adoption and workflow improvement'),bi('盤點重複作業、資料與工具，提出導入情境與試點優先順序。','Review repetitive tasks, data and tools to identify use cases and pilot priorities.')),(bi('試點規劃與團隊導入','Pilot planning and team adoption'),bi('約定成效指標、人的查核責任與操作流程，結合培訓協助團隊接手。','Agree on evaluation measures, human review responsibilities and procedures, with training to help teams take over.'))]
    result+=c.section(c.heading('SCOPE',c.l('可以一起釐清的問題。','Areas we can work through.'))+'<div class="grid-2">'+''.join(f'<article class="card"><h3>{e(c.t(t))}</h3>{paragraph(c.t(d))}</article>' for t,d in scopes)+'</div>',id='scope')
    steps=[(bi('需求與範圍','Context and scope'),bi('確認業務情境、決策者、導入階段與期望成果。','Agree on the business context, decision-makers, deployment stage and outcomes.')),(bi('盤點與評估','Review and assessment'),bi('依約定範圍檢視架構、資料流程、權限與現有控制。','Review architecture, data flows, permissions and existing controls within the agreed scope.')),(bi('建議與優先順序','Recommendations and priorities'),bi('將風險連到控制建議，討論可行性、責任與改善順序。','Connect risks to controls and discuss feasibility, responsibilities and priorities.')),(bi('交付與後續討論','Deliverables and follow-through'),bi('依約定提供分析與建議，必要時搭配內訓或後續顧問討論。','Deliver the agreed analysis and recommendations, with training or follow-up advice where appropriate.'))]
    result+=c.section('<div class="split"><div><span class="eyebrow">PROCESS</span><h2>'+c.l('先把範圍說清楚。','Start with a clear scope.')+'</h2>'+paragraph(c.l('可討論專案或持續顧問形式，依問題規模與團隊需要確認。','Project-based or ongoing advice can be discussed according to the problem and the team’s needs.'))+'</div><ol class="process">'+''.join(f'<li><div><h3>{e(c.t(t))}</h3>{paragraph(c.t(d))}</div></li>' for t,d in steps)+'</ol></div>',id='process',tinted=True)
    result+=c.section(c.heading('EXPERIENCE & RESEARCH',c.l('從產學合作與研究，累積判斷依據。','Experience and research behind the advice.'))+'<div class="grid-2"><article class="card"><h3>'+c.l('Billows Tech.／Zyell Solutions','Billows Tech. / Zyell Solutions')+'</h3>'+paragraph(c.l('竣盟科技的資安欺敵誘捕平台產學合作，以及勤晁科技的 SEDE 異常行為偵測研發，連結研究方法與企業問題。','Collaboration with Billows Tech. on deception technology and with Zyell Solutions on SEDE anomaly detection connects research methods with industry problems.'))+f'<div class="evidence-links"><a class="text-link" href="{NEWS}">{c.l("竣盟合作報導","Billows Tech. collaboration report")} ↗</a><a class="text-link" href="{ZYELL_NEWS}">{c.l("勤晁合作報導","Zyell Solutions collaboration announcement")} ↗</a></div></article><article class="card"><h3>AHAF / STIE-ZTA / AD Risk</h3>'+paragraph(c.l('AI Agent 授權、持續信任評估與 AD 帳號風險研究，支援顧問需求的討論。研究結果保留各自實驗範圍。','Research on agent authorisation, continuous trust evaluation and AD account risk informs consulting discussions, within each study’s scope.'))+c.link('research',c.l('查看研究依據','Explore the research'))+'</article></div>',id='evidence')
    result+=askey_case(c)
    result+=c.section(c.heading('START A CONVERSATION',c.l('用一段需求說明，開始討論。','Start with a short brief.'))+paragraph(c.l('請先提供不含機密的背景、問題與期望成果。我們再確認評估範圍、所需資料、時程與交付方式。','Send a non-confidential outline of your context, problem and desired outcome. We can then agree on the scope, inputs, timeline and deliverables.'))+c.button(c.l('討論顧問需求','Discuss consulting'),c.mail('consulting')),tinted=True)
    return result+faq(c,'consulting')

def experience_identity_html(c):
    """Opening titles and already-published third-party links for /experience/."""
    items=''.join(
        f'<li><a href="{e(url,quote=True)}" rel="noopener" target="_blank">{e(c.t(name))}</a>{c.l("：",": ")}{e(c.t(says))}</li>'
        for url,name,says in EXPERIENCE_THIRD_PARTY)
    achievement=next((a for a in STUDENT_ACHIEVEMENTS if a['id']=='goldenshield-2026'), None)
    for item in (achievement or {}).get('press') or []:
        items+=f'<li>{press_link(c, item, blank=True)}{c.l("：",": ")}{e(c.t(EXPERIENCE_PRESS))}</li>'
    return ('<div class="callout" id="identity-summary">'
            +paragraph(c.t(EXPERIENCE_IDENTITY))
            +f'<ul class="source-list">{items}</ul></div>')

def experience(c):
    result=page_hero(c,c.l('演講、授課與教材紀錄','Speaking, teaching and courseware'),c.l('依年度與合作情境整理。演講、實作課程、系列課程與教材設計各自標示，排定活動保留目前狀態。','Records by year and context. Talks, hands-on courses, series and courseware retain their type and status.'))
    result+=c.section(c.heading('CURRENT TITLES',c.l('現任職稱與公開佐證','Current titles and public sources'))+experience_identity_html(c),id='identity',tinted=True)
    kinds=[('',bi('全部類型','All types')),('talk',bi('演講','Talks')),('course',bi('課程','Courses')),('series',bi('系列課程','Course series')),('workshop',bi('工作坊設計','Workshop design')),('teaching',bi('教材','Courseware')),('collaboration',bi('授課合作','Teaching collaboration'))]
    filters=f'<div class="filter-bar" id="record-filters" hidden><label for="record-search">{c.l("搜尋主題或單位","Search topics or organisations")}<input type="search" id="record-search" placeholder="{c.l("例如：零信任、自強基金會","e.g. zero trust, TCFST")}"></label><label for="record-kind">{c.l("類型","Type")}<select id="record-kind">'+''.join(f'<option value="{key}">{e(c.t(label))}</option>' for key,label in kinds)+f'</select></label><div id="record-count" class="filter-count" aria-live="polite"></div></div>'
    records=sorted(RECORDS,key=lambda r:-(r['year'] or 0))
    # APO-35: speaking photos are reserved for later, once Wilbur provides them. Nothing is rendered here.
    result+=c.section(filters+''.join(record_card(c,r) for r in records)+f'<p id="record-empty" class="empty-state" hidden>{c.l("沒有符合的紀錄，請更換關鍵字或類型。","No matching records. Try a different term or category.")}</p>'+paragraph(c.l('紀錄更新：2026 年 11 月 1 日。課程設計與籌備項目依狀態標示。','Records updated 1 November 2026. Curriculum design and planned courses are labelled accordingly.'),'status-note'))
    return result


def paper_title(c, paper):
    if c.lang == 'en' and paper.get('alternate_title'):
        return paper['alternate_title']
    return paper['title']

def paper_original_title(c, paper):
    if not paper.get('alternate_title'):
        return ''
    return paper['title'] if c.lang == 'en' else paper['alternate_title']

def author_name(c, author):
    return author[c.lang] if isinstance(author, dict) else author

def author_is_owner(author):
    names = author.values() if isinstance(author, dict) else (author,)
    return any(name in ('魏得恩', 'Te-En Wei') for name in names)

def author_separator(c, authors):
    names = [author_name(c, author) for author in authors]
    if any('\u4e00' <= char <= '\u9fff' for name in names for char in name):
        return '、'
    return ', ' if c.lang == 'en' else '、'

def research_projects(c):
    entries=[]
    for project in RESEARCH_PROJECTS:
        other='en' if c.lang=='zh' else 'zh'
        other_lang='en' if other=='en' else 'zh-Hant'
        label=c.l('國科會計畫','NSTC research project')
        period=c.l('執行年度：','Execution fiscal year: ')+project['fiscal_year']+f" ({project['year']})"
        entry=f'<article class="publication research-project" id="{project["slug"]}"><span class="eyebrow">{e(label)}</span><h3>{e(c.t(project["title"]))}</h3><p class="original-title" lang="{other_lang}">{e(project["title"][other])}</p><p class="meta">{e(c.t(project["agency"]))}<br>{e(period)}</p>'
        if c.slug=='lab': entry+=c.link('research',c.l('查看研究計畫','View research project'),project['slug'])
        entries.append(entry+'</article>')
    return c.section(c.heading('RESEARCH PROJECTS',c.l('國科會研究計畫','NSTC research projects'))+''.join(entries),id='projects')

def research(c):
    result=page_hero(c,c.l('從 AI 資安，延伸至通訊與硬體的信任。','From AI security to trust in communications and hardware.'),c.l('我的研究計畫與共同研究成果。既有成果涵蓋 AI Agent、零信任與風險評估；接下來規劃深耕無人機與機器人通訊資安，以及 PUF 硬體資安應用。','My research projects and co-authored publications. Published work covers AI agents, zero trust and risk assessment. Future directions include drone and robot communication security, and PUF hardware security applications.'),[('projects',c.l('研究計畫','Projects')),('emerging-directions',c.l('未來研究方向','Future directions')),('awards',c.l('論文獎','Paper awards')),('publications',c.l('論文書目','Publications'))])
    result+=f'<div class="lab-related"><div class="wrap"><span>{c.l("元智大學資訊工程學系 · M1RAGE Lab", "Yuan Ze University · M1RAGE Lab")}</span>{c.link("lab",c.l("認識實驗室與研究方向","Meet the lab"))}</div></div>'
    result+=research_projects(c)
    result+=future_research(c)
    awards=''.join(f'<article class="award"><span class="year">CISC {p["year"]}</span><h3>{e(c.t(p["award"]))}</h3><p>{e(p["slug"].upper())}</p><a href="#{p["slug"]}">{c.l("閱讀獲獎論文摘要","Read the awarded paper")} ↗</a></article>' for p in PAPERS if p['award'])
    result+=c.section(c.heading('RECOGNITION',c.l('三項共同研究論文獎','Three awards for co-authored papers'))+'<div class="award-list">'+awards+'</div>',id='awards',tinted=True)
    articles=[]
    for p in PAPERS:
        sep=author_separator(c, p['authors'])
        authors=sep.join(f'<strong>{e(author_name(c,a))}</strong>' if author_is_owner(a) else e(author_name(c,a)) for a in p['authors'])
        original=paper_original_title(c,p)
        extra=paragraph(original,'original-title') if original else ''
        if p.get('source_url'):
            extra+=f'<a class="text-link" href="{e(p["source_url"],quote=True)}">{c.l("學會期刊原文與書目","Journal article and citation")} ↗</a>'+paragraph(c.t(p['source_note']),'notice')
        if p.get('related_slug'):
            extra+='<div class="publication-version">'+paragraph(c.t(p['version_note']))+c.link('research',c.l('查看相關版本','Related version'),p['related_slug'])+'</div>'
        articles.append(f'<article class="publication" id="{p["slug"]}"><span class="eyebrow">{p["year"]} / {p["slug"].upper()}</span><h3>{e(paper_title(c,p))}</h3><p class="authors">{authors}</p><p class="meta">{e(c.t(p["venue"]))}</p>{paragraph(c.t(p["description"]))}{extra}<div class="pub-links">{c.link("consulting",c.l("相關顧問需求","Discuss related consulting"))}{c.link("training",c.l("相關內訓方向","Explore training"))}</div></article>')
    result+=c.section(c.heading('PUBLICATIONS · 2025–2026',c.l('七筆發表紀錄：六篇會議、一篇期刊','Seven records: six conference papers and one journal article'))+''.join(articles),id='publications')
    result+=c.section(paragraph(c.l('學術書目保留各版本的題名與作者順序。七筆發表紀錄包含 APT 情資研究的會議與期刊版本，兩者屬於同一研究脈絡，並非七項互不相關的研究。若需討論研究合作或取得進一步書目資訊，歡迎透過學術信箱聯絡。','Titles and author order follow each publication version. The seven records include the conference and journal versions of the APT intelligence study; these are related publications, not seven independent studies. For research collaboration or further bibliographic details, please use the academic email.'))+f'<a href="mailto:{ACADEMIC}">{ACADEMIC}</a>',tinted=True)
    return result

def third_party_html(c):
    items=''.join(f'<li><a href="{e(url,quote=True)}" rel="noopener" target="_blank">{e(c.t(name))}</a>{c.l("：",": ")}{e(c.t(says))}</li>' for url,name,says in THIRD_PARTY)
    head=c.l('其他單位公開頁面怎麼寫（2026 年 12 月 7 日查閱）','How other organisations’ public pages describe him (checked 7 December 2026)')
    return f'<h3 id="third-party">{e(head)}</h3><ul class="source-list">{items}</ul>'

def goldenshield_press_html(c):
    """Third-party press for the Golden Shield result, beside the profile-page list."""
    achievement=next((a for a in STUDENT_ACHIEVEMENTS if a['id']=='goldenshield-2026'), None)
    items=(achievement or {}).get('press') or []
    if not items:
        return ''
    lis=''.join(f'<li>{press_link(c, item, blank=True)}{c.l("：",": ")}{e(c.t(item["summary"]))}</li>' for item in items)
    head=c.l('金盾獎媒體報導','Press coverage of the Golden Shield result')
    return f'<h3 id="goldenshield-press">{e(head)}</h3><ul class="source-list">{lis}</ul>'

def about(c):
    result=page_hero(c,c.l('魏得恩 Wilbur Wei','Wilbur Wei / Te-En Wei'),c.l(POSITIONING_ZH+'現任'+TITLE['zh']+'，主持 M1RAGE Lab；台灣中小企業資訊安全協會名譽理事長、衛生福利部資安稽核委員；AI 資安講師與顧問。學術論文使用 Te-En Wei 或魏得恩署名。',POSITIONING_EN+' '+TITLE['en']+' and Director of M1RAGE Lab; Honorary Chair of the Taiwan SME Information Security Association (TWSMEISA) and a cybersecurity audit committee member appointed by the Ministry of Health and Welfare; AI security speaker and consultant. Publications appear under Te-En Wei or 魏得恩.'),side=portrait(c,'portrait-about',caption=True))
    result+=profile_section(c,id='perspective')
    result+=achievements_section(c)
    result+=award_photos_section(c)
    result+=c.section(c.heading('ADVISORY BACKGROUND',c.l('顧問與合作經歷','Advisory and collaboration background'))+paragraph(c.l('顧問與合作經歷包含長茂科技（EverMore Tech.）、中華資安國際（CHT Security）及亞洲開發銀行（Asian Development Bank, ADB）。各項合作的範圍與角色依個別經歷而定；研究合作與演講紀錄另列於相關頁面。','Advisory and collaboration experience includes EverMore Tech., CHT Security and the Asian Development Bank (ADB). Roles and scope vary by engagement; research collaborations and speaking records are listed separately.'))+'<div class="actions">'+c.button(c.l('查看演講與授課','Speaking & teaching records'),c.href('experience'))+c.button(c.l('閱讀研究成果','Research publications'),c.href('research'),True)+'</div>')
    result+=c.section(c.heading('BACKGROUND & SOURCES',c.l('進一步認識我的工作','Further reading'))+'<ul class="source-list">'+f'<li><a href="{CV}" rel="noopener" target="_blank">{c.l("演講與專業簡歷（Google Drive PDF）","Speaker and professional CV (Google Drive PDF)")}</a></li><li><a href="{NEWS}">{c.l("元智大學：與竣盟科技推動欺敵誘捕產學合作","Yuan Ze University: deception research collaboration with Billows Tech.")}</a></li><li><a href="{FACULTY_URL}">{c.l("元智大學資工系：魏得恩教師介紹","Yuan Ze University: Wilbur Wei faculty profile")}</a></li></ul>'+third_party_html(c)+goldenshield_press_html(c)+paragraph(c.l('歷年研發成果另包含 2022 R&D 100 Awards 獲獎經歷；近期共同研究論文獎詳見研究頁。','Earlier R&D experience includes a 2022 R&D 100 Awards recognition. Recent co-authored paper awards are listed on the research page.'),'notice'),tinted=True)
    result+=faq(c,'about')
    return result+lab_feature(c)

def teaching(c):
    result=page_hero(c,c.l('讓教材能被理解，也能被實際使用。','Courseware people can understand—and use.'),c.l('從受眾問題、資料品質與執行環境出發，讓觀念、例子與實作接得起來。','Connect concepts, examples and practice through audience needs, source quality and the learning environment.'))
    items=[(bi('先查來源，再寫教材','Verify sources before drafting'),bi('案例與數據回到可核對來源，保留日期、條件與引用脈絡。對企業揭露、實驗結果與推論採不同表達。','Check cases and figures against sources, preserving dates, conditions and context. Distinguish company claims, experimental findings and interpretation.')),(bi('從學員環境實跑','Test from the learner’s environment'),bi('依課程檢查帳號、工具版本、依賴與執行步驟，避免教材只在講師電腦上能完成。','Check accounts, tool versions, dependencies and steps for the course environment, so exercises are usable beyond the instructor’s machine.')),(bi('用情境連結安全判斷','Connect judgement to scenarios'),bi('設計資料判斷、改寫與跨部門情境，讓學員說明自己的決策與理由。技術課程則以合成資料或教學環境安排練習。','Use data-handling, rewriting and cross-functional scenarios that ask learners to explain their decisions. Technical courses use synthetic data or teaching environments.')),(bi('AI 協作，人工定稿','AI-assisted work, human editorial responsibility'),bi('利用 AI 協助整理與交叉檢查，最後由講師確認內容、來源與教學安排。','Use AI to assist organisation and cross-checking, with the instructor responsible for final content, sources and teaching decisions.'))]
    result+=c.section('<ol class="process">'+''.join(f'<li><div><h3>{e(c.t(t))}</h3>{paragraph(c.t(d))}</div></li>' for t,d in items)+'</ol>')
    result+=c.section(c.heading('EXAMPLES',c.l('教材與課程設計範例','Courseware and design examples'))+record_list(c,['B1','B2','B4','A6']),tinted=True)
    result+=c.section(c.heading('IN DEVELOPMENT',c.l('持續開發的教學內容','Teaching content in development'))+record_list(c,['B3'])+c.link('training',c.l('討論內訓需求','Explore training options')))
    return result


def transformation_feature(c):
    return c.section(c.heading('AI TRANSFORMATION',c.l('從一段值得改善的流程開始。','Start with one workflow worth improving.'))+paragraph(c.t(TRANSFORMATION_INTRO))+c.link('transformation',c.l('查看導入方式與合作經驗','Explore the approach and experience')),id='ai-transformation',tinted=True)

def askey_case(c):
    return c.section(c.heading('COLLABORATION EXPERIENCE',c.l('企業合作經驗','Industry collaboration'))+f'<article class="case-summary"><h3>{e(c.t(ASKEY_TITLE))}</h3>'+paragraph(c.t(ASKEY_DESCRIPTION))+c.link('consulting' if c.slug=='transformation' else 'transformation',c.l('討論相關合作方式','Explore engagement options'))+'</article>',id='askey-transformation',tinted=True)

def transformation_training(c):
    items=[(bi('帶入工作中的一段流程','Bring a workflow from everyday work'),bi('選出耗時的步驟與可用資料，畫出導入前後的分工。','Identify time-consuming steps and available data, then map responsibilities before and after AI adoption.')),(bi('做出可查核的 AI 工作成果','Produce AI-assisted work that can be checked'),bi('練習摘要、資料整理、初稿或知識查詢，建立查核清單。','Practise summarisation, information organisation, drafting or knowledge queries, with a review checklist.')),(bi('讓同仁能持續使用','Help staff continue using the workflow'),bi('整理操作 SOP、例外處理與成效紀錄方式，討論回到工作現場如何調整。','Document procedures, exceptions and evaluation methods, then discuss adaptation to the workplace.'))]
    cards=''.join(f'<article class="card"><h3>{e(c.t(t))}</h3>{paragraph(c.t(d))}</article>' for t,d in items)
    return c.section(c.heading('AI WORKFLOW TRAINING',c.l('以工作成果為目標的內訓規劃','Training designed around work outputs'))+paragraph(c.l('以下可作為企業專屬課程的設計方向，練習內容與工具依團隊需求確認。','These are possible directions for a tailored programme. Exercises and tools are agreed around the team’s needs.'))+'<div class="grid-3">'+cards+'</div>'+c.link('transformation',c.l('把內訓接到 AI 導入規劃','Connect training with AI adoption')),id='workflow-training')

def future_research(c):
    cards=[]
    for id,title,question,desc in FUTURE_DIRECTIONS:
        cards.append(f'<article class="card future-research-card" id="{id}"><span class="tag status-preparation">{c.l("研究規劃","Planned research")}</span><h3>{e(c.t(title))}</h3><p class="research-question">{e(c.t(question))}</p>{paragraph(c.t(desc))}</article>')
    return c.section(c.heading('FUTURE RESEARCH',c.l('下一步：通訊資安與硬體資安','Next: communication and hardware security'))+paragraph(c.t(FUTURE_INTRO))+'<div class="grid-2">'+''.join(cards)+'</div>'+paragraph(c.l('這兩項為未來研究方向；已發表論文與獎項另列於研究成果中。','These are prospective directions. Published papers and awards are listed separately.'),'status-note'),id='emerging-directions')

def transformation(c):
    result=page_hero(c,c.l('讓 AI 導入，成為工作流程的改善。','Turn AI adoption into better workflows.'),c.t(TRANSFORMATION_INTRO),[('use-cases',c.l('應用情境','Use cases')),('adoption-process',c.l('導入方式','Approach')),('askey-transformation',c.l('合作經驗','Experience')),('faq',c.l('常見問題','Questions'))])
    cards=[]
    for title,desc,metrics in SCENARIOS:
        cards.append(f'<article class="card"><h3>{e(c.t(title))}</h3>{paragraph(c.t(desc))}<p class="measure"><strong>{c.l("可觀察指標：","Possible measures: ")}</strong>{e(c.t(metrics))}</p></article>')
    result+=c.section(c.heading('BUSINESS USE CASES',c.l('先找出要改善的工作。','Identify the work to improve.'))+paragraph(c.l('以下是可討論的導入情境；依企業現況評估可行性與優先順序。','The following are potential use cases. Feasibility and priority depend on the organisation’s context.'))+'<div class="grid-2">'+''.join(cards)+'</div>',id='use-cases')
    result+=c.section(c.heading('ADOPTION APPROACH',c.l('從盤點到試點，再讓團隊接手。','Assess, pilot and help the team take over.'))+'<ol class="process">'+''.join(f'<li><div><h3>{e(c.t(t))}</h3>{paragraph(c.t(d))}</div></li>' for t,d in STEPS)+'</ol>',id='adoption-process',tinted=True)
    result+=askey_case(c)
    result+=c.section(c.heading('RELATED EXPERIENCE',c.l('把流程改善帶進演講與課程設計。','Bringing workflow improvement into talks and course design.'))+record_list(c,['A2','A6'])+c.link('experience',c.l('查看所有演講與授課紀錄','All speaking and teaching records')))
    result+=c.section(c.heading('WORK TOGETHER',c.l('讓需求決定合作方式。','Choose the format around your needs.'))+paragraph(c.l('可從主管演講建立共識，以內訓讓同仁練習，或透過顧問合作盤點流程、規劃試點與量測方式。交付項目、系統串接範圍與時程會在合作前確認。','Start with a leadership talk, give staff practice through training, or use consulting to map workflows and plan pilots and evaluation. Deliverables, integration scope and timing are agreed before the engagement.'))+'<div class="actions">'+c.button(c.l('提供流程改善需求','Share a workflow brief'),c.mail('transformation'))+c.button(c.l('查看企業內訓','Explore corporate training'),c.href('training'),True)+'</div>')
    return result+faq(c,'transformation')

def source_list(c, keys):
    if not keys:
        return ''
    items=''.join(f'<li><a href="{SOURCES[key]["url"]}" target="_blank" rel="noopener">{e(c.t(SOURCES[key]["label"]))}</a></li>' for key in keys)
    return paragraph(c.l('官方原文','Official text'),'notice')+'<ul class="source-list">'+items+'</ul>'

def block_actions(c, actions):
    if not actions:
        return ''
    parts=[]
    for index, action in enumerate(actions):
        outline=index>0
        kind=action[0]
        if kind=='page':
            parts.append(c.button(c.t(action[2]), c.href(action[1]), outline))
        elif kind=='contact':
            parts.append(c.button(c.t(action[1]), '#contact', outline))
        elif kind=='url':
            parts.append(f'<a class="button{" outline" if outline else ""}" href="{e(action[1],quote=True)}" target="_blank" rel="noopener">{e(c.t(action[2]))} <span aria-hidden="true">↗</span></a>')
    return '<div class="actions">'+''.join(parts)+'</div>'

def owner_blocks(c, blocks):
    out=''
    for index, block in enumerate(blocks):
        body=c.heading(block['eyebrow'], c.t(block['title']))
        for text in block.get('paragraphs', []):
            body+=paragraph(c.t(text))
        cards=block.get('cards')
        if cards:
            cols='grid-3' if len(cards)%3==0 else 'grid-2'
            body+=f'<div class="{cols}">'+''.join(f'<article class="card"><h3>{e(c.t(title))}</h3>{paragraph(c.t(desc))}</article>' for title, desc in cards)+'</div>'
        if block.get('steps'):
            body+='<ol class="process">'+''.join(f'<li><div><h3>{e(c.t(title))}</h3>{paragraph(c.t(desc))}</div></li>' for title, desc in block['steps'])+'</ol>'
        if block.get('bullets'):
            body+=list_html(c.t(item) for item in block['bullets'])
        for title, paragraphs, keys in block.get('subsections', []):
            body+=f'<h3>{e(c.t(title))}</h3>'+''.join(paragraph(c.t(text)) for text in paragraphs)+source_list(c, keys)
        if block.get('note'):
            body+=paragraph(c.t(block['note']),'notice')
        if block.get('sources'):
            body+=source_list(c, block['sources'])
        body+=block_actions(c, block.get('actions'))
        out+=c.section(body, id=block['id'], tinted=index%2==1)
    return out

def advisor(c):
    lead=(POSITIONING_ZH if c.lang=='zh' else POSITIONING_EN+' ')+c.t(ADVISOR_LEAD)
    anchors=[('role',c.l('這個角色','The role')),('who',c.l('適合誰','Who it suits')),('work',c.l('做哪些事','What it does')),('limits',c.l('不做什麼','What it does not')),('start',c.l('怎麼開始','How to start')),('background',c.l('相關經歷','Experience')),('faq',c.l('常見問題','Questions'))]
    return page_hero(c,c.t(ADVISOR_H1),lead,anchors,eyebrow='WILBUR WEI / ADVISOR')+owner_blocks(c,ADVISOR_SECTIONS)+faq(c,'advisor')

def guides_index(c):
    tail=paragraph(c.l('若你已經知道自己要找的是站在老闆身邊的人，可以直接看企業主資安幕僚。','If you already know you need someone beside the owner, go straight to the advisor page.'))+c.link('advisor',c.l('企業主資安幕僚','Advisor beside the owner'))
    who='<article class="card"><h3>'+e(c.t(GUIDE_H1))+'</h3>'+paragraph(c.l('平常還沒出事、已經出事、客戶或法規開始要求，三種情況分開看，並附上官方原文。','Three situations, kept apart: an ordinary day, an incident, and a customer or a rule that has started asking. Official texts are linked beside them.'))+c.link('guides/who-to-call',c.l('閱讀這篇指南','Read this guide'))+'</article>'
    if c.lang=='zh':
        extra=''.join('<article class="card"><h3>'+e(guide.h1)+'</h3>'+paragraph(guide.description)+c.link(guide.slug,'閱讀這篇指南')+'</article>' for guide in GUIDES)
        lead='用老闆聽得懂的話，說明資安問題該找誰。從下面幾篇開始。'
        body=c.heading('START HERE','從這幾篇開始')+'<div class="grid-2">'+who+extra+'</div>'+tail
        anchor=('guides-list','這幾篇')
    else:
        # The additional Traditional Chinese guides have no English text yet.
        # This index keeps the existing English guide only.
        lead='Plain-language pages for owners who need security handled and do not work in it. Start with the page below.'
        body=c.heading('START HERE','Start with one question')+'<div class="grid-2">'+who+'</div>'+tail
        anchor=('guides-list','This guide')
    return page_hero(c,c.l('給企業主的資安指南','Guides for business owners'),lead,[anchor],eyebrow='WILBUR WEI / GUIDES')+c.section(body,id='guides-list')

def who_to_call(c):
    crumbs=f'<a href="{c.href()}">{c.l("首頁","Home")}</a> / <a href="{c.href("guides")}">{e(c.t(PAGES["guides"]["label"]))}</a> / {e(c.t(PAGES[c.slug]["label"]))}'
    anchors=[('everyday',c.l('平常','Ordinary days')),('incident',c.l('出事','An incident')),('compliance',c.l('合規','Compliance')),('outside',c.l('找幕僚','An advisor')),('faq',c.l('常見問題','Questions'))]
    note=c.section(paragraph(c.t(GUIDE_NOTE),'status-note'),id='updated')
    if c.lang=='zh':
        related=related_html(c,'相關指南',[(c.href(s),GUIDE_BY_SLUG[s].h1) for s in RELATED['guides/who-to-call']])
    else:
        # There is no English guide besides this one, so English readers get the English advisor page and the guides index.
        related=related_html(c,'Related reading',[(c.href('advisor'),'Advisor beside the owner'),(c.href('guides'),'All guides for business owners')])
    return page_hero(c,c.t(GUIDE_H1),c.t(GUIDE_LEAD),anchors,crumbs=crumbs,eyebrow='WILBUR WEI / GUIDE',after_title=guide_byline(c)+date_line(c,WHO_TO_CALL_PUBLISHED,WHO_TO_CALL_MODIFIED))+owner_blocks(c,GUIDE_SECTIONS)+note+faq(c,'guides/who-to-call')+related

def guide_article(c):
    items=[(c.href(s),(GUIDE_BY_SLUG[s].h1 if s in GUIDE_BY_SLUG else c.t(GUIDE_H1))) for s in RELATED[c.slug]]
    title='相關指南'
    if c.slug in GUIDE_LINKS:
        items.append((c.href('courses/skillspector'), 'SkillSpector 線上課程'))
        title='相關延伸閱讀'
    return render_guide(c, GUIDE_BY_SLUG[c.slug], c.t(PAGES['guides']['label']), guide_byline(c), related=(title, items))

def courses_index(c):
    cards=''.join('<article class="card"><h3>'+e(course['title'])+'</h3>'+paragraph(course['summary'])+c.link(course['slug'],'開始閱讀')+'</article>' for course in COURSES)
    body=c.section(c.heading('COURSES','目前可以上的課')+paragraph('這個專區收錄可自行閱讀的線上課程。之後的新課程也會加在這裡。')+paragraph('建議先上入門，再上 SkillSpector（8 課）。')+paragraph('另外我也做了 Casbin Editor 與 OpenRefine 兩門課，分別帶你寫授權規則，以及清理髒資料。')+paragraph('我也做了 AutoFA 這門課，帶你分析 agent 為什麼失敗。它是 NVIDIA 的開源專案，目前是 research preview，還不是 production-ready。')+'<div class="grid-2">'+cards+'</div>',id='catalog')
    body+=c.section(c.heading('NOTICES','來源與授權')+paragraph('五門課的開源來源與授權條款，我另外寫成一頁，也放了一份純文字聲明。')+'<p><a class="text-link" href="notices/">來源與授權標示 <span aria-hidden="true">↗</span></a></p><p><a class="text-link" href="THIRD_PARTY_NOTICES.txt">授權聲明純文字檔 <span aria-hidden="true">↗</span></a></p>',id='notices')
    body+=c.section(c.heading('TRAINING','和企業內訓不同')+paragraph('線上課程是公開教材，可自行閱讀。若要依團隊角色、工具與時數安排內訓，請看企業內訓頁。')+c.link('training','前往企業內訓'),id='corporate',tinted=True)
    return page_hero(c,'線上課程',CATALOG_NOTE,[('catalog','目前的課程'),('notices','來源與授權'),('corporate','企業內訓')],eyebrow='WILBUR WEI / ONLINE COURSES')+body

RENDERERS={'transformation':transformation,'':home,'speaking':speaking,'training':training,'consulting':consulting,'experience':experience,'research':research,'about':about,'teaching':teaching,'lab':lab,'advisor':advisor,'guides':guides_index,'guides/who-to-call':who_to_call,'courses':courses_index}
for _guide in GUIDES:
    RENDERERS[_guide.slug] = guide_article

def contact(c):
    return f'<section class="contact" id="contact"><div class="wrap contact-grid"><div><span class="eyebrow">LET’S TALK</span><h2>{c.l("從你的情境，開始討論。","Tell me about your context.")}</h2>'+paragraph(c.l('提供活動或團隊背景、想解決的問題與預計時程，就能開始討論合適的合作方式。','Share your event or team context, the problem to address and the expected timeline.'))+f'<div class="actions">{c.button(c.l("演講邀約","Speaking"),c.mail("speaking"))}{c.button(c.l("內訓洽詢","Training"),c.mail("training"))}{c.button(c.l("顧問需求","Consulting"),c.mail("consulting"))}{c.button(c.l("AI 賦能轉型","AI transformation"),c.mail("transformation"))}</div></div><div><div class="email-block"><small>{c.l("演講、內訓、資安顧問與 AI 賦能轉型","Speaking, training, security consulting and AI transformation")}</small><a href="mailto:{EMAIL}">{EMAIL}</a></div><div class="email-block"><small>{c.l("學術與產學合作","Academic and industry research")}</small><a href="mailto:{ACADEMIC}">{ACADEMIC}</a></div><p class="status-note">{c.l("點選邀約可準備洽詢內容，再複製或選擇郵件方式寄出。","Prepare an inquiry, then copy it or choose an email option to send it.")}</p></div></div></section>'

def inquiry_dialog(c):
    return f'''<dialog id="inquiry-dialog" class="inquiry-dialog" aria-labelledby="inquiry-title" aria-describedby="inquiry-intro">
<button type="button" class="inquiry-close" aria-label="{c.l('關閉洽詢視窗','Close inquiry')}">×</button>
<span class="eyebrow">LET’S TALK</span><h2 id="inquiry-title">{c.l('合作洽詢','Work with Wilbur')}</h2>
<p id="inquiry-intro">{c.l('可以先填寫以下內容，再複製到信箱，或選擇 Gmail／郵件程式。','Prepare your message below, then copy it to your email or choose Gmail / your email app.')}</p>
<div class="inquiry-recipient"><label for="inquiry-email">{c.l('收件人','To')}<input id="inquiry-email" type="email" value="{EMAIL}" readonly></label><button type="button" class="button outline" id="inquiry-copy-email">{c.l('複製信箱','Copy address')}</button></div>
<label for="inquiry-subject">{c.l('主旨','Subject')}<input id="inquiry-subject" type="text"></label>
<label for="inquiry-body">{c.l('洽詢內容','Message')}<textarea id="inquiry-body" rows="8" spellcheck="false"></textarea></label>
<div class="inquiry-actions"><button type="button" class="button" id="inquiry-copy">{c.l('複製整封信件','Copy full message')}</button><a class="button outline" id="inquiry-gmail" href="https://mail.google.com/" target="_blank" rel="noopener noreferrer">{c.l('使用 Gmail','Use Gmail')} ↗</a><a class="button outline" id="inquiry-mail" href="mailto:{EMAIL}">{c.l('使用郵件程式','Use email app')} ↗</a></div>
<p class="inquiry-status" id="inquiry-status" role="status" aria-live="polite"></p>
<label id="inquiry-manual" for="inquiry-copy-text" hidden>{c.l('請選取下方文字並複製','Select and copy the text below')}<textarea id="inquiry-copy-text" rows="6" readonly></textarea></label>
<p class="notice">{c.l('準備好後，請到郵件頁面按「寄出」。這個視窗不會直接寄信；重新整理頁面後，填寫內容會清除。','Send the message from your email app when ready. This window does not send email; reloading the page clears your edits.')}</p>
</dialog>'''

def absolute_asset(c, filename):
    return c.base+'assets/'+filename

def courtesy_creator(c):
    """Person creator for photos credited as courtesy of Wilbur Wei."""
    return {'@type':'Person','@id':c.base+'#person',
            'name':'魏得恩' if c.lang=='zh' else 'Wilbur Wei',
            'url':c.url('about')}

def image_license_page(c):
    """Existing contact section for license and acquireLicensePage. There is no /contact/ page."""
    return c.url('', lang=c.lang)+'#contact'

def image_node(c, *, image_id, file, width, height, caption, credit, about_ids, description=None,
               creator=None, copyright_notice=None):
    """ImageObject for a photo. about_ids are paths relative to the site base, such as #person."""
    node={
        '@type':'ImageObject',
        '@id':c.base+image_id,
        'contentUrl':absolute_asset(c, file),
        'encodingFormat':'image/webp',
        'width':width,
        'height':height,
        'creditText':credit,
        'creator':creator or courtesy_creator(c),
        'copyrightNotice':copyright_notice or c.l('魏得恩','Wilbur Wei'),
        'acquireLicensePage':image_license_page(c),
        'license':image_license_page(c),
        'about':[{'@id':c.base+ref} for ref in about_ids],
    }
    if caption:
        node['caption']=caption
    if description:
        node['description']=description
    return node

def award_photo_node(c, ph):
    """ImageObject shared with the About page: same @id, contentUrl and about links."""
    if ph['id']=='photo-rd100-2022':
        org_name=c.l('經濟部產業技術司','Department of Industrial Technology, Ministry of Economic Affairs')
        creator={'@type':'Organization','name':org_name,'url':ph['credit_url']}
        copyright_notice=org_name
    else:
        creator=courtesy_creator(c)
        copyright_notice=c.l('魏得恩','Wilbur Wei')
    return image_node(c, image_id='#'+ph['id'], file=ph['file'], width=ph['width'], height=ph['height'],
                      caption=c.t(ph['caption']), credit=c.t(ph['credit']),
                      about_ids=['#person', ph['about_id']], description=c.t(ph['alt']),
                      creator=creator, copyright_notice=copyright_notice)

def portrait_jsonld(c):
    """Person image. About uses the visible figcaption. The homepage has no figcaption, so its caption repeats the alt."""
    if c.slug=='about':
        caption=c.t(PORTRAIT_CAPTION)
    elif c.slug=='':
        caption=c.t(PORTRAIT_ALT)
    else:
        caption=None
    return image_node(c, image_id='#portrait', file=PORTRAIT_FILE, width=800, height=800,
                      caption=caption, credit=c.t(COURTESY), about_ids=['#person'], description=c.t(PORTRAIT_ALT))

def attach_photo_entities(c, graph):
    """ImageObject nodes for photos actually shown on this page, linked to existing awards."""
    if c.slug not in ('','about','training'):
        return
    page=next(n for n in graph if n.get('@id')==c.url()+'#webpage')
    media=[]
    if c.slug in ('','about'):
        media.append({'@id':c.base+'#portrait'})
    if c.slug=='about':
        for ph in AWARD_PHOTOS:
            node=award_photo_node(c, ph)
            graph.append(node)
            media.append({'@id':node['@id']})
        rd_name=next(a for a in c.t(AWARDS) if 'R&D 100' in a)
        graph.append({'@type':'Thing','@id':c.base+RD100_AWARD_ID,'name':rd_name,
                      'associatedMedia':{'@id':c.base+'#photo-rd100-2022'},
                      'subjectOf':{'@id':c.base+'#photo-rd100-2022'}})
        ach=next(a for a in STUDENT_ACHIEVEMENTS if a['id']=='goldenshield-2026')
        team={'@type':'Organization','@id':c.base+GOLDEN_SHIELD_TEAM_ID,'name':ach['team'],
              'award':c.t(ach['award']),
              'associatedMedia':{'@id':c.base+'#photo-golden-shield-2026'},
              'subjectOf':{'@id':c.base+'#photo-golden-shield-2026'}}
        graph.append(team)
        graph.extend(attach_press(team, ach.get('press') or []))
    if c.slug=='training':
        for ph in TRAINING_PHOTOS:
            node=image_node(c, image_id='#'+ph['id'], file=ph['file'], width=ph['width'], height=ph['height'],
                            caption=c.t(ph['caption']), credit=c.t(COURTESY),
                            about_ids=['#person'], description=c.t(ph['alt']))
            graph.append(node)
            media.append({'@id':node['@id']})
    if media:
        page['associatedMedia']=media

def schema(c):
    pid=c.base+'#person'
    lang='zh-Hant' if c.lang=='zh' else 'en'
    lab_id=c.base+'lab/#organization'
    yzu={'@type':'CollegeOrUniversity','@id':'https://www.yzu.edu.tw/#organization','name':c.l('元智大學','Yuan Ze University'),'url':'https://www.yzu.edu.tw/'}
    dept={'@type':'Organization','@id':'https://www.cse.yzu.edu.tw/#organization','name':c.t(LAB_AFFILIATION),'url':'https://www.cse.yzu.edu.tw/','parentOrganization':yzu}
    person_description=with_positioning_zh(c.t(SUMMARY)) if c.lang=='zh' else with_positioning_en(c.t(SUMMARY))
    association={'@type':'Organization','@id':ASSOCIATION['url']+'#organization','name':c.t(ASSOCIATION['name']),'alternateName':ASSOCIATION['alternate'],'url':ASSOCIATION['url']}
    mohw={'@type':'GovernmentOrganization','@id':MOHW['url']+'#organization','name':c.t(MOHW['name']),'url':MOHW['url']}
    if c.slug in RAW_COURSE_FILES:
        image_field={}
    elif c.slug.startswith('courses'):
        # Course pages keep the previous image URL string.
        image_field={'image':c.base+'assets/'+PORTRAIT_FILE}
    else:
        image_field={'image':portrait_jsonld(c)}
    person={'@type':'Person','@id':pid,'name':'魏得恩' if c.lang=='zh' else 'Wilbur Wei','alternateName':['Wilbur Wei','Te-En Wei','魏得恩'],'url':c.url('about'),'description':person_description,
            'jobTitle':c.t(TITLE),
            'hasOccupation':[{'@type':'Occupation','name':c.l('助理教授','Assistant Professor')},{'@type':'Occupation','name':c.l('AI 資安講師與顧問','AI security speaker and consultant')}],
            'worksFor':dept,
            'affiliation':[{'@type':'OrganizationRole','roleName':c.l('主持人','Director'),'affiliation':{'@type':'Organization','@id':lab_id,'name':LAB_NAME,'alternateName':LAB_ZH,'url':c.url('lab')}},
                           {'@type':'OrganizationRole','roleName':c.t(ASSOCIATION['role']),'affiliation':association}],
            'memberOf':[{'@type':'OrganizationRole','roleName':c.t(ASSOCIATION['role']),'memberOf':association},
                        {'@type':'OrganizationRole','roleName':c.t(MOHW['role']),'memberOf':mohw}],
            'knowsAbout':c.t(KNOWS_ABOUT),'award':c.t(AWARDS),'email':EMAIL,'sameAs':SAME_AS,
            **image_field}
    if c.slug=='about':
        person['subjectOf']=[{'@type':'WebPage','url':url,'name':c.t(name),'description':c.t(says)} for url,name,says in THIRD_PARTY]
    graph=[person,
    {'@type':'WebSite','@id':c.base+'#website','url':c.base,'name':'Wilbur Wei · AI Security','alternateName':['魏得恩 Wilbur Wei','Wilbur Wei · 魏得恩'],'description':c.t(PAGES['']['description']),'inLanguage':['zh-Hant','en'],'publisher':{'@id':pid}},
    {'@type':'ProfilePage' if c.slug=='about' else 'WebPage','@id':c.url()+'#webpage','url':c.url(),'name':c.t(PAGES[c.slug]['title']),'description':c.t(PAGES[c.slug]['description']),'inLanguage':lang,'isPartOf':{'@id':c.base+'#website'},'about':{'@id':pid}}]
    if c.slug == 'about':
        graph[-1]['mainEntity'] = {'@id': pid}
    if c.slug == 'lab':
        graph[-1]['mainEntity'] = {'@id': lab_id}
        graph[-1]['about'] = {'@id': lab_id}
        graph.append({'@type':'Organization','@id':lab_id,'name':LAB_NAME,
                      'alternateName':LAB_ZH,'url':c.url('lab'),
                      'description':c.t(LAB_INTRO),'logo':c.base+'assets/mirage-logo-dark.png',
                      'parentOrganization':{'@type':'Organization','name':c.t(LAB_AFFILIATION),'url':'https://www.cse.yzu.edu.tw/',
                                            'parentOrganization':{'@type':'CollegeOrUniversity','name':'Yuan Ze University','url':'https://www.yzu.edu.tw/'}},
                      'member':{'@id':pid},'email':ACADEMIC})
        if STUDENT_ACHIEVEMENTS:
            next(node for node in graph if node.get('@id')==lab_id)['award']=[c.t(a['award'])+c.l('｜學生隊伍 ',' — student team ')+a['team'] for a in STUDENT_ACHIEVEMENTS]
        for a in STUDENT_ACHIEVEMENTS:
            team={'@type':'Organization','@id':c.url('lab',lang='zh')+'#'+a['id'],'name':a['team'],
                  'description':c.t(a['statement'])+c.l('',' ')+c.t(a['context']),
                  'award':c.t(a['award']),
                  'memberOf':[{'@id':lab_id},{'@id':'https://www.yzu.edu.tw/#organization'}],
                  'subjectOf':[{'@type':'WebPage','url':url} for _,url in a['sources']]}
            if a.get('image'):
                img=a['image']
                team['image']={'@type':'ImageObject','@id':c.base+'#goldenshield-2026-finals',
                               'contentUrl':f"{c.base}assets/{img['file']}.webp",
                               'encodingFormat':'image/webp','width':img['width'],'height':img['height'],
                               'caption':c.t(img['caption']),'description':c.t(img['alt']),
                               'creditText':c.t(img['caption']),
                               'creator':courtesy_creator(c),
                               'copyrightNotice':c.l('魏得恩','Wilbur Wei'),
                               'acquireLicensePage':image_license_page(c),
                               'license':image_license_page(c)}
            graph.append(team)
            if a['id']=='goldenshield-2026':
                # Same ImageObject @id as the About page. The finals graphic stays on image.
                photo=award_photo_node(c, golden_shield_photo())
                team['associatedMedia']={'@id':photo['@id']}
                graph.append(photo)
                page=next(n for n in graph if n.get('@id')==c.url()+'#webpage')
                page['associatedMedia']=[{'@id':photo['@id']}]
            graph.extend(attach_press(team, a.get('press') or []))
    if c.slug=='guides':
        graph.append(guides_item_list(c))
        next(node for node in graph if node['@type']=='WebPage')['mainEntity']={'@id':c.url()+'#guide-list'}
    if c.slug=='courses':
        graph.append({'@type':'ItemList','@id':c.url()+'#course-list','name':'線上課程','itemListOrder':'https://schema.org/ItemListOrderAscending','numberOfItems':len(COURSES),'itemListElement':[{'@type':'ListItem','position':i,'url':c.url(course['slug']),'name':course['title']} for i,course in enumerate(COURSES,1)]})
        page=next(node for node in graph if node['@type']=='WebPage')
        page['@type']='CollectionPage'
        page['mainEntity']={'@id':c.url()+'#course-list'}
    if c.slug=='courses/skillspector':
        graph.extend(course_nodes(c, pid))
        next(node for node in graph if node['@type']=='WebPage')['mainEntity']={'@id':c.url()+'#course'}
    if c.slug=='courses/skill-basics':
        graph.extend(skill_basics_nodes(c, pid))
        next(node for node in graph if node['@type']=='WebPage')['mainEntity']={'@id':c.url()+'#course'}
    if c.slug in RAW_COURSE_DETAILS:
        graph.extend(raw_course_nodes(c, pid))
        next(node for node in graph if node['@type']=='WebPage')['mainEntity']={'@id':c.url()+'#course'}
    if c.slug.startswith('guides/'):
        graph.append({'@type':'BreadcrumbList','itemListElement':[
            {'@type':'ListItem','position':1,'name':c.l('首頁','Home'),'item':c.url('')},
            {'@type':'ListItem','position':2,'name':c.t(PAGES['guides']['label']),'item':c.url('guides')},
            {'@type':'ListItem','position':3,'name':c.t(PAGES[c.slug]['label']),'item':c.url()}]})
    elif c.slug.startswith('courses/'):
        graph.append({'@type':'BreadcrumbList','itemListElement':[
            {'@type':'ListItem','position':1,'name':'首頁','item':c.url('')},
            {'@type':'ListItem','position':2,'name':c.t(PAGES['courses']['label']),'item':c.url('courses')},
            {'@type':'ListItem','position':3,'name':c.t(PAGES[c.slug]['label']),'item':c.url()}]})
    elif c.slug:
        graph.append({'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':c.l('首頁','Home'),'item':c.url('')},{'@type':'ListItem','position':2,'name':c.t(PAGES[c.slug]['label']),'item':c.url()}]})
    if c.slug in ['research','lab']:
        for project in RESEARCH_PROJECTS:
            project_url=c.url('research',lang='zh')+'#'+project['slug']
            graph.append({'@type':'ResearchProject','@id':project_url,'url':project_url,
                          'name':c.t(project['title']),
                          'alternateName':project['title']['en' if c.lang=='zh' else 'zh'],
                          'description':c.l('國科會計畫，執行年度：','NSTC research project. Execution fiscal year: ')+project['fiscal_year']+f" ({project['year']})",
                          'funder':{'@type':'Organization','name':c.t(project['agency'])}})
    if c.slug in ['transformation','speaking','training','consulting']:
        svc=next(s for s in SERVICES if s[0]==c.slug)
        graph.append({'@type':'Service','@id':c.url()+'#service','name':c.t(svc[1]),'description':c.t(svc[3]),'provider':{'@id':pid},'url':c.url()})
    if c.slug=='advisor':
        service_id=c.url()+'#service'
        graph.append({'@type':'Service','@id':service_id,'name':c.t(ADVISOR_H1),'serviceType':c.t(ADVISOR_H1),'description':c.t(ADVISOR_SERVICE),'provider':{'@id':pid},'url':c.url()})
        next(node for node in graph if node['@type']=='WebPage')['mainEntity']={'@id':service_id}
    if c.slug.startswith('guides/'):
        if c.slug=='guides/who-to-call':
            headline, published = c.t(GUIDE_H1), WHO_TO_CALL_PUBLISHED
            modified = WHO_TO_CALL_MODIFIED
        else:
            headline, published = GUIDE_BY_SLUG[c.slug].h1, GUIDE_BY_SLUG[c.slug].published
            modified = GUIDE_BY_SLUG[c.slug].modified
        article_id=c.url()+'#article'
        graph.append({'@type':'Article','@id':article_id,'headline':headline,'description':c.t(PAGES[c.slug]['description']),'inLanguage':lang,'url':c.url(),'mainEntityOfPage':{'@id':c.url()+'#webpage'},'author':{'@id':pid},'publisher':{'@id':pid},'datePublished':published,'dateModified':modified})
        next(node for node in graph if node['@type']=='WebPage')['mainEntity']={'@id':article_id}
    if c.slug=='research':
        for p in PAPERS:
            graph.append({'@type':'ScholarlyArticle','@id':c.url()+'#'+p['slug'],'headline':paper_title(c,p),'url':c.url()+'#'+p['slug'],'author':[{'@id':pid} if author_is_owner(a) else {'@type':'Person','name':author_name(c,a)} for a in p['authors']],'abstract':c.t(p['description']),'citation':c.t(p['venue'])})
    if c.slug=='research':
        for article,p in zip([node for node in graph if node['@type']=='ScholarlyArticle'],PAPERS):
            original=paper_original_title(c,p)
            if original: article['alternativeHeadline']=original
            if p.get('source_url'): article['sameAs']=p['source_url']
            if p['slug']=='apt-intelligence': article['isBasedOn']={'@id':c.url()+'#'+p['related_slug']}
            article['datePublished']=str(p['year'])
            article['inLanguage']='zh-Hant' if any('\u4e00'<=ch<='\u9fff' for ch in p['title']) else 'en'
            if p['award']: article['award']=c.t(p['award'])
    if c.slug in FAQ:
        graph.append({'@type':'FAQPage','@id':c.url()+'#faq','url':c.url()+'#faq','inLanguage':lang,'isPartOf':{'@id':c.url()+'#webpage'},'about':{'@id':pid},
                      'mainEntity':[{'@type':'Question','name':c.t(q),'acceptedAnswer':{'@type':'Answer','text':plain(c.t(a))}} for q,a in FAQ[c.slug]]})
    if c.slug=='experience':
        # Courses only: no exact dates are published, so no Event/startDate is emitted.
        for r in RECORDS:
            if r['kind'] in ('course','series') and r['status']!='preparation':
                graph.append({'@type':'Course','@id':c.url()+'#'+r['id'],'url':c.url()+'#'+r['id'],'name':c.t(r['title']),'description':c.t(r['description']),
                              'provider':{'@type':'Organization','name':c.t(r['org'])},
                              'hasCourseInstance':{'@type':'CourseInstance','instructor':{'@id':pid}}})
    attach_photo_entities(c, graph)
    return {'@context':'https://schema.org','@graph':graph}

def guide_index_entries(c):
    """(slug, name) in the order the guides index shows them."""
    entries=[('guides/who-to-call',c.t(GUIDE_H1))]
    if c.lang=='zh':
        entries+=[(guide.slug,guide.h1) for guide in GUIDES]
    return entries

def guides_item_list(c):
    return {'@type':'ItemList','@id':c.url()+'#guide-list','name':c.l('給企業主的資安指南','Guides for business owners'),'itemListOrder':'https://schema.org/ItemListOrderAscending',
            'numberOfItems':len(guide_index_entries(c)),
            'itemListElement':[{'@type':'ListItem','position':i,'url':c.url(slug),'name':name} for i,(slug,name) in enumerate(guide_index_entries(c),1)]}

def guide_lastmod(slug):
    if slug=='guides/who-to-call': return WHO_TO_CALL_MODIFIED
    if slug in GUIDE_BY_SLUG: return GUIDE_BY_SLUG[slug].modified
    raise KeyError(slug)

def page_lastmod(slug,lang):
    if slug.startswith('guides/'): return guide_lastmod(slug)
    if slug=='guides' and lang=='zh':
        return max([WHO_TO_CALL_MODIFIED,*[guide.modified for guide in GUIDES]])
    return PAGE_LASTMOD[(slug,lang)]

def analytics_beacon():
    """Cloudflare Web Analytics snippet placed before </body>, or '' when no token is set.

    Format follows the Cloudflare Web Analytics docs (manual embed, type="module"
    since 2026-07-13): https://developers.cloudflare.com/web-analytics/faq/
    """
    token=CF_ANALYTICS_TOKEN.strip()
    if not token:
        return ''
    if not re.fullmatch(r'[A-Za-z0-9_-]+',token):
        raise ValueError('CF_ANALYTICS_TOKEN must be the site token only (letters, digits, _ or -)')
    return ('\n<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" '
            "data-cf-beacon='" + '{"token": "' + token + '"}' + "'></script>")

def render(c):
    meta=PAGES[c.slug]
    lang='zh-Hant' if c.lang=='zh' else 'en'
    nav_slugs=['speaking','training','courses','consulting','advisor','guides','transformation','experience','research','lab','about']
    if c.lang=='en':
        nav_slugs=[slug for slug in nav_slugs if slug not in ZH_ONLY_COURSES]
    nav=''.join(f'<a href="{c.href(slug)}"'+(' aria-current="page"' if c.slug==slug else '')+f'>{e(c.t(PAGES[slug]["label"]))}</a>' for slug in nav_slugs)
    # Zh-only guides have no English page. The switcher opens the English
    # guides index instead of a missing translation, and hreflang does not
    # claim an en alternate. Online courses do the same with the English homepage.
    if c.slug in ZH_ONLY or c.slug in ZH_ONLY_COURSES:
        if c.slug in ZH_ONLY_COURSES:
            language = c.href('', 'en')
            language_label = 'View the English homepage'
        else:
            language = c.href('guides', 'en')
            language_label = 'View the English guides'
        alternates=''.join(f'<link rel="alternate" hreflang="{hl}" href="{e(c.url())}">' for hl in ('zh-Hant', 'x-default'))
        locale_alt = ''
    else:
        language=c.href(c.slug,'en' if c.lang=='zh' else 'zh')
        language_label=c.l('View this page in English','以繁體中文閱讀本頁')
        alternates=''.join(f'<link rel="alternate" hreflang="{hl}" href="{e(c.url(lang=l))}">' for hl,l in [('zh-Hant','zh'),('en','en'),('x-default','zh')])
        locale_alt=f'<meta property="og:locale:alternate" content="{c.l("en_US","zh_TW")}">\n'
    body=RENDERERS[c.slug](c)
    course_assets=f'<script defer src="{c.asset("site.js")}"></script>\n'
    if c.slug=='courses/skillspector':
        course_assets=(
            f'<link rel="stylesheet" href="{c.asset("course.css")}">\n'
            f'<script defer src="{c.asset("site.js")}"></script>\n'
            f'<script defer src="{c.asset("course.js")}"></script>\n'
        )
    elif c.slug=='courses/skill-basics':
        course_assets=(
            f'<link rel="stylesheet" href="{c.asset("course.css")}">\n'
            f'<script defer src="{c.asset("site.js")}"></script>\n'
            f'<script defer src="{c.asset("skill-basics.js")}"></script>\n'
        )
    body_class=' '.join(part for part in ['lab-page' if c.slug=='lab' else '', 'course-page' if c.slug in ('courses/skillspector','courses/skill-basics') else ''] if part)
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="google-site-verification" content="ZipTRu9fl09hABXefrHacn5wxzdZ1XQzbUtYnAI4e0Q">
<meta name="msvalidate.01" content="31714E4FB5E3DAE32C831C49966B973C">
<title>{e(c.t(meta['title']))}</title>
<meta name="description" content="{e(c.t(meta['description']),quote=True)}">
<meta name="author" content="Wilbur Wei / 魏得恩">
<link rel="canonical" href="{c.url()}">
{alternates}
<meta property="og:type" content="{'article' if c.slug.startswith('guides/') else 'website'}">
<meta property="og:site_name" content="Wilbur Wei · AI Security">
<meta property="og:title" content="{e(c.t(meta['title']),quote=True)}">
<meta property="og:description" content="{e(c.t(meta['description']),quote=True)}">
<meta property="og:url" content="{c.url()}">
<meta property="og:locale" content="{c.l('zh_TW','en_US')}">
{locale_alt}
<meta property="og:image" content="{c.base}assets/social-card-v2.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Wilbur Wei — AI Security · Speaking · Training · Consulting">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(c.t(meta['title']),quote=True)}">
<meta name="twitter:description" content="{e(c.t(meta['description']),quote=True)}">
<meta name="twitter:image" content="{c.base}assets/social-card-v2.png">
<meta name="theme-color" content="#f5f2eb">
<link rel="icon" type="image/svg+xml" href="{c.asset('favicon.svg')}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS_CSS}">
<link rel="stylesheet" href="{c.asset('site.css')}">
<link rel="stylesheet" href="{c.asset('lab.css')}">
{course_assets}<script type="application/ld+json">{json.dumps(schema(c),ensure_ascii=False).replace('</','<\\/')}</script>
</head>
<body{f' class="{body_class}"' if body_class else ''}>
<a class="skip" href="#main">{c.l('跳到主要內容','Skip to main content')}</a>
<header class="site-header"><div class="wrap header-inner"><a class="brand" href="{c.href()}"><strong>Wilbur Wei</strong><span>AI SECURITY · 魏得恩</span></a><button class="nav-toggle" type="button" aria-label="{c.l('切換導覽選單','Toggle navigation')}" aria-controls="site-nav" aria-expanded="false" hidden>☰</button><nav class="nav-links" id="site-nav" aria-label="{c.l('主要導覽','Main navigation')}">{nav}<a class="nav-contact" href="#contact">{c.l('聯絡','Contact')}</a><a class="language" href="{language}" lang="{c.l('en','zh-Hant')}" hreflang="{c.l('en','zh-Hant')}" aria-label="{e(language_label)}">{c.l('EN','繁中')}</a></nav></div></header>
<main id="main">{body}{contact(c)}</main>
{inquiry_dialog(c)}
<footer class="site-footer"><div class="wrap footer-inner"><div>© 2026 Wilbur Wei · 魏得恩</div><div class="footer-links">{c.link('advisor',c.l('企業主資安幕僚','Advisor beside the owner'),css='')}{c.link('guides/who-to-call',c.l('老闆不懂資安，該找誰？','Who to call'),css='')}{c.link('teaching',c.l('教材與教學方法','Teaching approach'),css='')}{c.link('research',c.l('學術署名 Te-En Wei','Publishing as Te-En Wei'),css='')}<a href="{CV}" target="_blank" rel="noopener">{c.l('簡歷 PDF','CV · PDF')}</a></div></div></footer>
{analytics_beacon()}</body></html>
'''

def sitemap_images(c):
    """Absolute image URLs shown on this page, with the visible caption when one exists.

    The homepage hero has no figcaption. Its sitemap caption repeats the alt text.
    """
    rows=[]
    if c.slug=='':
        rows.append((absolute_asset(c, PORTRAIT_FILE), c.t(PORTRAIT_ALT)))
    elif c.slug=='about':
        rows.append((absolute_asset(c, PORTRAIT_FILE), c.t(PORTRAIT_CAPTION)))
        for ph in AWARD_PHOTOS:
            rows.append((absolute_asset(c, ph['file']), c.t(ph['caption'])))
    elif c.slug=='training':
        for ph in TRAINING_PHOTOS:
            rows.append((absolute_asset(c, ph['file']), c.t(ph['caption'])))
    elif c.slug=='lab':
        ph=golden_shield_photo()
        rows.append((absolute_asset(c, ph['file']), c.t(ph['caption'])))
    return rows

def photo_llms_bilingual(base):
    lines=['','## 照片 / Photos','',
           f'- 形象照 / Portrait: {base}assets/{PORTRAIT_FILE}（首頁與關於頁 / homepage and about。首頁沒有可見圖說，替代文字與 JSON-LD 有說明 / the homepage hero has no visible caption; alt text and JSON-LD describe it）']
    for ph in AWARD_PHOTOS:
        lines.append(f'- {ph["caption"]["zh"]} / {ph["caption"]["en"]} {base}assets/{ph["file"]}')
    for ph in TRAINING_PHOTOS:
        lines.append(f'- {ph["caption"]["zh"]} / {ph["caption"]["en"]} {base}assets/{ph["file"]}')
    return lines

def photo_llms_lang(c, base):
    if c.lang=='zh':
        lines=[f'- 形象照：{PORTRAIT_ALT["zh"]} {base}assets/{PORTRAIT_FILE}',
               '  首頁上方的形象照沒有圖說。關於頁圖說：'+PORTRAIT_CAPTION['zh']]
        page='關於頁'
        train='企業內訓頁'
    else:
        lines=[f'- Portrait: {PORTRAIT_ALT["en"]} {base}assets/{PORTRAIT_FILE}',
               '  The homepage hero has no visible caption. About caption: '+PORTRAIT_CAPTION['en']]
        page='About'
        train='Training'
    for ph in AWARD_PHOTOS:
        where=c.l('關於頁與實驗室頁','About and Lab') if ph['id']=='photo-golden-shield-2026' else page
        lines.append(f'- {ph["caption"][c.lang]} {base}assets/{ph["file"]} ({where})')
    for ph in TRAINING_PHOTOS:
        lines.append(f'- {ph["caption"][c.lang]} {base}assets/{ph["file"]} ({train})')
    return lines

def robots_txt(base):
    lines=['# Crawler rules for Wilbur Wei · 魏得恩.',
           '# Served at the host root of the custom domain ('+base+'robots.txt),',
           '# so these rules apply to the whole site.',
           '','User-agent: *','Allow: /','']
    for bot in AI_CRAWLERS:
        lines+=[f'User-agent: {bot}','Allow: /','']
    return '\n'.join(lines+['Sitemap: '+base+'sitemap.xml',''])

LLMS_PAGES=['','about','speaking','training','consulting','advisor','guides','guides/who-to-call','transformation','experience','research','lab','teaching']

def llms_txt(base):
    zh,en=Page('','zh',base),Page('','en',base)
    out=['# 魏得恩 Wilbur Wei｜AI 資安演講、企業內訓與顧問','','> '+with_positioning_zh(SUMMARY['zh']),'> '+with_positioning_en(SUMMARY['en']),'',
         '- 中文名：魏得恩；英文名：Wilbur Wei；學術署名：Te-En Wei',
         '- 職稱：元智大學資訊工程學系助理教授；M1RAGE Lab（'+LAB_ZH+'）主持；AI 資安講師與顧問',
         '- Title: Assistant Professor, Department of Computer Science and Engineering, Yuan Ze University; Director, M1RAGE Lab; AI security speaker and consultant',
         '- 定位：'+POSITIONING_ZH+' / Positioning: '+POSITIONING_EN,
         '- 其他角色：'+ASSOCIATION['name']['zh']+ASSOCIATION['role']['zh']+'；'+MOHW['name']['zh']+MOHW['role']['zh']+' / Other roles: '+ASSOCIATION['role']['en']+', '+ASSOCIATION['name']['en']+'; '+MOHW['role']['en']+', '+MOHW['name']['en'],
         '- 個人頁面 / Profiles: '+', '.join(SAME_AS),
         '- 其他單位公開頁面 / Third-party pages: '+'; '.join(f"{n['zh']} {u}" for u,n,_ in THIRD_PARTY),
         '- 專長 / Expertise: '+'、'.join(KNOWS_ABOUT['zh'])+' / '+', '.join(KNOWS_ABOUT['en']),
         '- 獎項 / Awards: '+'; '.join(AWARDS['en']),
         *[f'- M1RAGE Lab 學生競賽 / Student competition: {a["statement"]["zh"]} / {a["statement"]["en"]} ({base}lab/#{a["id"]})'
           +('' if not a.get('press') else ' 媒體報導 / Press: '+'; '.join(f'{item["publisher"]} ({item["date"]}) {item["url"]} 「{item["title"]["zh"]}」' for item in a['press']))
           for a in STUDENT_ACHIEVEMENTS],
         f'- 聯絡 / Contact: {EMAIL}（演講、內訓、顧問、AI 賦能轉型 / speaking, training, consulting, AI transformation）; {ACADEMIC}（學術與產學合作 / academic and research collaboration）',
         '','## 中文頁面','']
    def llms_slugs(lang):
        slugs=list(LLMS_PAGES)
        if lang=='zh':
            insert=slugs.index('guides/who-to-call')+1
            slugs[insert:insert]=[guide.slug for guide in GUIDES]
            training_at=slugs.index('training')+1
            slugs[training_at:training_at]=[*catalog_slugs(), NOTICES_SLUG]
        return slugs
    def llms_line(c, s):
        desc=c.t(PAGES[s]['description'])
        if s=='lab':
            desc=desc+' '+community_llms_suffix(c.lang)
        if s=='courses':
            desc='我整理的繁體中文線上課程。目前開設 Skill 入門、SkillSpector、Casbin Editor、OpenRefine 與 AutoFA 五門課。SkillSpector 教你在安裝 AI agent skill 之前做安全檢查。'+CATALOG_NOTE
        elif s=='courses/skillspector':
            desc='NVIDIA 開源的 SkillSpector 怎麼用。魏得恩整理的繁體中文課，從安裝、掃描、風險分數到安裝決策，內容改寫自官方 README。'+COURSE_NOTE
        elif s==NOTICES_SLUG:
            desc=desc+' 純文字檔：'+c.base+'courses/THIRD_PARTY_NOTICES.txt'
        return f"- [{c.t(PAGES[s]['label'])}]({c.url(s)}): {desc}"
    out+=[llms_line(zh,s) for s in llms_slugs('zh')]
    out+=['','## English pages','']
    out+=[llms_line(en,s) for s in llms_slugs('en')]
    out+=photo_llms_bilingual(base)
    out+=['','## Optional','',f'- [llms-full.txt]({base}llms-full.txt): 完整的經歷、論文與常見問題文字版 / Full text of profile, records, publications and FAQs',
          f'- [Sitemap]({base}sitemap.xml)','']
    return '\n'.join(out)

def llms_full_txt(base):
    out=['# 魏得恩 Wilbur Wei — full profile / 完整資料','',f'Source: {base}  ·  llms.txt: {base}llms.txt','']
    for lang in ['zh','en']:
        c=Page('',lang,base)
        out+=['## '+c.l('中文','English'),'','### '+c.l('簡介','Summary'),'',c.l(POSITIONING_ZH,POSITIONING_EN),'',c.t(SUMMARY),'']
        out+=['### '+c.l('其他單位公開頁面','Third-party pages'),'']+[f'- {c.t(n)}（{u}）：{c.t(w)}' if lang=='zh' else f'- {c.t(n)} ({u}): {c.t(w)}' for u,n,w in THIRD_PARTY]+['']
        out+=['### '+c.l('角色','Roles'),'']+[f'- {c.t(t)}：{c.t(d)}' if lang=='zh' else f'- {c.t(t)}: {c.t(d)}' for _,t,d in ROLES]+['']
        out+=['### '+c.l('服務','Services'),'']+[f'- {c.t(t)}（{c.url(s)}）：{c.t(d)}' if lang=='zh' else f'- {c.t(t)} ({c.url(s)}): {c.t(d)}' for s,t,_,d in SERVICES]+['']
        out+=['### '+c.l('演講與課程主題','Talk and training topics'),'']+[f'- {c.t(t)}：{c.t(d)}' if lang=='zh' else f'- {c.t(t)}: {c.t(d)}' for t,d in TOPICS]+['']
        out+=['### M1RAGE Lab','',c.t(LAB_INTRO),f'URL: {c.url("lab")}','']
        if STUDENT_ACHIEVEMENTS:
            out+=['### '+c.l('M1RAGE Lab 學生競賽成果','M1RAGE Lab student competition results'),'']
            for a in STUDENT_ACHIEVEMENTS:
                line='- '+c.t(a['statement'])+c.l('',' ')+f'{c.t(a["context"])}'+c.l('競賽資訊來源：',' Competition details: ')+', '.join(url for _,url in a['sources'])
                out+=[line]
                for item in a.get('press') or []:
                    out+=['  '+c.l('媒體報導：','Press coverage: ')+f'{item["publisher"]} ({item["date"]}) {item["url"]} {item["title"]["zh"]}',
                          '  '+c.t(item['summary'])]
                if a.get('image'):
                    out+=['  '+c.l('說明圖：','Graphic: ')+c.t(a['image']['caption'])+' '+f"{base}assets/{a['image']['file']}.webp"]
                if a['id']=='goldenshield-2026':
                    ph=golden_shield_photo()
                    out+=['  '+c.l('照片：','Photo: ')+c.t(ph['caption'])+' '+f"{base}assets/{ph['file']}"]
            out+=['']
        out+=['### '+c.l('社群合作','Community partnerships'),'',community_llms_suffix(lang),'']
        out+=['### '+c.l('研究計畫','Research projects'),'']+[f'- {c.t(p["title"])}｜{c.t(p["agency"])}｜{p["fiscal_year"]} ({p["year"]})' for p in RESEARCH_PROJECTS]+['']
        out+=['### '+c.l('論文發表','Publications')+f' ({c.url("research")})','']
        for p in PAPERS:
            authors=author_separator(c,p['authors']).join(author_name(c,a) for a in p['authors'])
            out.append(f'- {paper_title(c,p)} — {authors}. {c.t(p["venue"])}. {c.t(p["description"])}')
        out+=['','### '+c.l('演講、授課與教材紀錄','Speaking, teaching and courseware records')+f' ({c.url("experience")})','']
        for r in sorted((r for r in RECORDS if r['status']!='preparation'),key=lambda r:-(r['year'] or 0)):
            out.append(f'- [{STATUS[r["status"]][lang]}] {r["year"]}｜{c.t(r["title"])}｜{c.t(r["org"])}｜{c.t(r["meta"])}' if lang=='zh' else f'- [{STATUS[r["status"]][lang]}] {r["year"]} · {c.t(r["title"])} · {c.t(r["org"])} · {c.t(r["meta"])}')
        if lang=='zh':
            out+=['### 線上課程','',
                  CATALOG_NOTE,
                  COURSE_NOTE,
                  'SkillSpector 是 NVIDIA 開源的 AI agent skill 安全掃描器，以 Apache License 2.0 授權：https://github.com/NVIDIA/SkillSpector',
                  'SkillSpector 線上課程由魏得恩整理，改寫自該專案 README（2026-12-17 讀取）。指令與數字以官方文件最新版為準。',
                  'Skill 入門線上課程由魏得恩製作，從 skill 是什麼講到怎麼使用、怎麼挑、自己做第一個，以及為什麼安裝前要安檢。路徑與指令查證於 2026-12-17。',
                  'Casbin Editor 線上課程由魏得恩製作，從授權概念、PERM 模型、policy 寫法，到 ACL、RBAC、ABAC、matcher 函數與整合上線。內容查證於 2026-12-18。',
                  'OpenRefine 線上課程由魏得恩製作，從安裝、匯入、Facet、Cluster、GREL，到 Reconciliation、匯出與操作歷史重用。內容查證於 2026-12-18。',
                  'AutoFA 線上課程由魏得恩製作，用 NVIDIA 開源的 AutoFA（https://github.com/NVIDIA/AutoFA，research preview，非 production-ready）分析已完成的 evaluation traces，從 pass rate、taxonomy 分類到可重跑的 detectors。內容查證於 2026-12-18。',
                  f'專區：{base}courses/',
                  f'入門課：{base}courses/skill-basics/',
                  f'課程：{base}courses/skillspector/',
                  f'Casbin Editor：{base}courses/casbin-editor/',
                  f'OpenRefine：{base}courses/openrefine/',
                  f'AutoFA：{base}courses/autofa/',
                  f'來源與授權：{base}courses/notices/',
                  f'授權聲明純文字檔：{base}courses/THIRD_PARTY_NOTICES.txt','']
        out+=['','### '+c.l('照片','Photos'),'']+photo_llms_lang(c, base)
        out+=['','### '+c.l('常見問題','Frequently asked questions'),'']
        faq_slugs=['about','','speaking','training','consulting','transformation','advisor','guides/who-to-call']
        if lang=='zh':
            faq_slugs+=[guide.slug for guide in GUIDES]
        for slug in faq_slugs:
            for q,a in FAQ[slug]:
                out+=[f'**Q: {c.t(q)}**',f'A: {c.t(a)}','']
    return '\n'.join(out)

# Verified single-file course exports. build copies them; it does not render a template.
# A leftover muse.ai course URL is rewritten to this site, and any remaining "muse"
# text is rejected. The export <head> already has title, description, og:* and
# twitter:card. Those tags are removed from <head> only, then the site head
# (canonical, hreflang, og, twitter, Course JSON-LD) is inserted so the page has
# one set. The export's two fixed bottom-left links are replaced with one
# in-flow course nav so they cannot cover page controls. No ww-back link is added.
RAW_COURSE_FILES={
    'courses/skill-basics':'skill-basics.html',
    'courses/skillspector':'skillspector.html',
    'courses/casbin-editor':'casbin-editor.html',
    'courses/openrefine':'openrefine.html',
    'courses/autofa':'autofa.html',
}
MUSE_COURSE_LINK='https://muse.ai/s/skillspector-xian-shang-ke-56df434b-xrxt7dxhxcxt2xpbt/R7D7A8145pdgmB6vbLA8oMWWI1Ad6qOWGbAd8Nk-YvM'
RAW_COURSE_SHA256={
    'skill-basics.html':'eb8380e220375e20e415e0b87a904f4ce7615d1deba7eeb803f60bd5b9656517',
    'skillspector.html':'eaffb686884ef0f4071d3c9f7ab0eab456d59235e2453fa47ab03711b2aa065a',
    'casbin-editor.html':'5d6a59434ee96791a9024c1c86263d8d43496f41aa45eb1fce2d4e6713462c8f',
    'openrefine.html':'b911df680a518eae9fe8107012976fe2af610859f1e87efd12047fe0fd662f96',
    'autofa.html':'0e3279e6bf8b32519c1292c661a0a4fc3369e35234ccf01a1e99ffd67ad64a24',
}
NOTICES_HTML_SHA256='454f0cb9278af616c54ef25c2b10b75d38d1923d7f11e58819c6fb1cbbc4f491'
NOTICES_TXT_SHA256='7d9c76ba16d942640ac9c06ea1148ff31a1833d80b462fa017257ec44ab3c697'
# Muse v5 writes these two fixed links into each course export. Match the
# full tags so a later export change fails the build instead of slipping through.
RAW_COURSE_BACK_LINK='<a href="../" aria-label="回到課程總覽" style="position:fixed;left:14px;bottom:14px;z-index:9999;background:rgba(15,23,42,.88);color:#fff;text-decoration:none;font:500 13px/1 system-ui,\'Noto Sans TC\',sans-serif;padding:9px 13px;border-radius:999px;box-shadow:0 2px 10px rgba(0,0,0,.25)">← 課程總覽</a>'
RAW_COURSE_NOTICES_LINK='<a href="../notices/" style="position:fixed;left:14px;bottom:52px;z-index:9999;background:rgba(15,23,42,.72);color:#fff;text-decoration:none;font:500 13px/1 system-ui,\'Noto Sans TC\',sans-serif;padding:9px 13px;border-radius:999px">來源與授權</a>'
COURSE_NAV='<nav class="ww-course-nav" aria-label="課程導覽" style="box-sizing:border-box;width:100%;clear:both;margin:0;padding:18px 20px calc(24px + env(safe-area-inset-bottom));background:#f8fafc;color:#0f172a;border-top:1px solid rgba(15,23,42,.12);display:flex;flex-wrap:wrap;gap:12px 16px;align-items:center;justify-content:center;font:500 14px/1.2 system-ui,\'Noto Sans TC\',sans-serif"><a href="../" aria-label="回到課程總覽" style="display:inline-flex;align-items:center;min-height:40px;padding:0 18px;border-radius:999px;background:#0f172a;color:#fff;text-decoration:none;box-sizing:border-box">← 課程總覽</a><a href="../notices/" style="display:inline-flex;align-items:center;min-height:40px;padding:0 18px;border-radius:999px;background:#fff;color:#0f172a;border:1px solid rgba(15,23,42,.24);text-decoration:none;box-sizing:border-box">來源與授權</a></nav>'
# Visible commentary for the two skill courses. Injected at build time so the
# sha256-pinned Muse exports stay unchanged. Text is the 短評正文 section only.
COURSE_READING_SLUGS={'courses/skill-basics','courses/skillspector'}
COURSE_READING=(
    '<aside class="ww-course-reading" aria-label="延伸閱讀" style="box-sizing:border-box;width:100%;clear:both;margin:0;padding:20px 16px 12px;background:#f8fafc;color:#0f172a;font:400 16px/1.7 system-ui,\'Noto Sans TC\',sans-serif">'
    '<div style="box-sizing:border-box;max-width:760px;margin:0 auto;overflow-wrap:anywhere;word-break:break-word">'
    '<p style="margin:0 0 12px;font:600 14px/1.4 system-ui,\'Noto Sans TC\',sans-serif;letter-spacing:.04em;color:#0f172a">延伸閱讀</p>'
    '<h2 style="margin:0 0 12px;font:700 20px/1.45 system-ui,\'Noto Sans TC\',sans-serif;color:#0f172a">惡意 AI 技能包的攻擊，為什麼常常不在程式碼裡？</h2>'
    '<p style="margin:0 0 12px;font:400 16px/1.7 system-ui,\'Noto Sans TC\',sans-serif;color:#0f172a">因為很多惡意技能包把攻擊內容寫在給 AI 看的說明文件 SKILL.md 裡，而不是寫進程式碼。USENIX Security 2026 的論文〈"Do Not Mention This to the User"〉檢查了 98,380 個公開技能包，確認 157 個惡意；在 632 個攻擊手法實例中，84.2%（532 個）寫在 SKILL.md，程式碼只占 8.5%；單一攻擊者就占了確認惡意技能的 54.1% [1]。</p>'
    '<p style="margin:0 0 12px;font:400 16px/1.7 system-ui,\'Noto Sans TC\',sans-serif;color:#0f172a">我的看法是，審查技能包不能沿用「只掃程式碼」的習慣。代理會把說明文字當成指示來讀，所以說明裡寫了什麼，就是它可能去做的事。審核時應該把 SKILL.md 和程式碼一起看，並比對說明寫的功能和實際行為是否一致。品牌名稱和熱門程度，也不能當成安全保證。</p>'
    '<p style="margin:0 0 12px;font:400 16px/1.7 system-ui,\'Noto Sans TC\',sans-serif;color:#0f172a">想先了解 skill 的結構與安裝前該檢查什麼，可以看 <a href="https://wilburwei.com/courses/skill-basics/" style="color:#1d4ed8;text-decoration:underline">Skill 入門課程</a>；想學會在安裝前掃描 skill，可以看 <a href="https://wilburwei.com/courses/skillspector/" style="color:#1d4ed8;text-decoration:underline">SkillSpector 課程</a>。</p>'
    '<p style="margin:16px 0 8px;font:600 16px/1.7 system-ui,\'Noto Sans TC\',sans-serif;color:#0f172a">參考來源</p>'
    '<p style="margin:0 0 8px;font:400 16px/1.7 system-ui,\'Noto Sans TC\',sans-serif;color:#0f172a">[1] Liu 等，USENIX Security 2026，"Do Not Mention This to the User": Detecting and Understanding Malicious Agent Skills in the Wild</p>'
    '<p style="margin:0;font:400 16px/1.7 system-ui,\'Noto Sans TC\',sans-serif;color:#0f172a"><a href="https://www.usenix.org/conference/usenixsecurity26/presentation/liu-yi" target="_blank" rel="noopener noreferrer" style="color:#1d4ed8;text-decoration:underline;overflow-wrap:anywhere;word-break:break-word">https://www.usenix.org/conference/usenixsecurity26/presentation/liu-yi</a></p>'
    '</div></aside>'
)
_HEAD_REGION=re.compile(r'(<head\b[^>]*>)(.*?)(</head>)', re.I|re.S)
_HEAD_TITLE=re.compile(r'<title\b[^>]*>.*?</title>', re.I|re.S)
_HEAD_META=re.compile(r'<meta\b[^>]*>', re.I)

def _meta_attr(tag, name):
    found=re.search(rf'\b{name}\s*=\s*(["\'])(.*?)\1', tag, re.I|re.S)
    return found.group(2) if found else ''

def strip_export_head_duplicates(text, slug):
    """Remove title, description, og:* and twitter:* from the export <head> only."""
    match=_HEAD_REGION.search(text)
    if not match:
        raise ValueError(f'{slug} has no head element')
    inner=_HEAD_TITLE.sub('', match.group(2))
    def keep(tag):
        name=_meta_attr(tag, 'name').lower()
        prop=_meta_attr(tag, 'property').lower()
        if name=='description' or name.startswith('twitter:'):
            return False
        if prop.startswith('og:'):
            return False
        return True
    inner=_HEAD_META.sub(lambda item: item.group(0) if keep(item.group(0)) else '', inner)
    if re.search(r'<title\b', inner, re.I):
        raise ValueError(f'{slug} head still has a title')
    if re.search(r'\bname\s*=\s*["\']description["\']', inner, re.I):
        raise ValueError(f'{slug} head still has a description')
    if re.search(r'\bproperty\s*=\s*["\']og:', inner, re.I):
        raise ValueError(f'{slug} head still has og metadata')
    if re.search(r'\bname\s*=\s*["\']twitter:', inner, re.I):
        raise ValueError(f'{slug} head still has twitter metadata')
    return text[:match.start(2)]+inner+text[match.end(2):]

def publish_raw_course(c):
    name=RAW_COURSE_FILES[c.slug]
    source=ROOT/'content'/'courses_raw'/name
    raw=source.read_bytes()
    digest=hashlib.sha256(raw).hexdigest()
    if digest!=RAW_COURSE_SHA256[name]:
        raise ValueError(f'{name} sha256 {digest} does not match the course export')
    text=raw.decode('utf-8')
    text=text.replace(MUSE_COURSE_LINK,'/courses/skillspector/')
    if re.search(r'muse',text,re.I):
        raise ValueError(f'{c.slug} still contains muse after the link rewrite')
    text=strip_export_head_duplicates(text, c.slug)
    title=c.t(PAGES[c.slug]['title'])
    description=c.t(PAGES[c.slug]['description'])
    url=c.url()
    linked=schema(c)
    # The export body does not repeat the old FAQ block, so the FAQ node is left off.
    linked['@graph']=[node for node in linked['@graph'] if node.get('@type')!='FAQPage']
    ld=json.dumps(linked,ensure_ascii=False).replace('</','<\\/')
    head=(
        f'<title>{e(title)}</title>\n'
        f'<meta name="description" content="{e(description,quote=True)}">\n'
        f'<link rel="canonical" href="{e(url,quote=True)}">\n'
        f'<link rel="alternate" hreflang="zh-Hant" href="{e(url,quote=True)}">\n'
        f'<link rel="alternate" hreflang="x-default" href="{e(url,quote=True)}">\n'
        '<meta property="og:type" content="website">\n'
        '<meta property="og:site_name" content="Wilbur Wei · AI Security">\n'
        f'<meta property="og:title" content="{e(title,quote=True)}">\n'
        f'<meta property="og:description" content="{e(description,quote=True)}">\n'
        f'<meta property="og:url" content="{e(url,quote=True)}">\n'
        '<meta property="og:locale" content="zh_TW">\n'
        f'<meta property="og:image" content="{c.base}assets/social-card-v2.png">\n'
        '<meta property="og:image:width" content="1200">\n'
        '<meta property="og:image:height" content="630">\n'
        '<meta property="og:image:alt" content="Wilbur Wei — AI Security · Speaking · Training · Consulting">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        f'<meta name="twitter:title" content="{e(title,quote=True)}">\n'
        f'<meta name="twitter:description" content="{e(description,quote=True)}">\n'
        f'<meta name="twitter:image" content="{c.base}assets/social-card-v2.png">\n'
        f'<script type="application/ld+json">{ld}</script>\n'
    )
    text,n=re.subn(r'(<head\b[^>]*>)',r'\1\n'+head,text,count=1,flags=re.I)
    if n!=1:
        raise ValueError(f'{c.slug} has no head element')
    if 'ww-back' in text:
        raise ValueError(f'{c.slug} contains the old floating back link')
    if text.count(RAW_COURSE_BACK_LINK)!=1:
        raise ValueError(f'{c.slug} must contain exactly one Muse fixed 課程總覽 link')
    if text.count(RAW_COURSE_NOTICES_LINK)!=1:
        raise ValueError(f'{c.slug} must contain exactly one Muse fixed 來源與授權 link')
    text=text.replace(RAW_COURSE_BACK_LINK,'',1).replace(RAW_COURSE_NOTICES_LINK,'',1)
    # Insert before the first </body>. autofa.html repeats </body></html> at
    # the end; the nav must stay outside #app so lesson render() cannot remove it.
    body_close=re.search(r'</body>', text, re.I)
    if not body_close:
        raise ValueError(f'{c.slug} has no body close tag')
    reading=COURSE_READING if c.slug in COURSE_READING_SLUGS else ''
    text=text[:body_close.start()]+reading+COURSE_NAV+text[body_close.start():]
    if 'ww-course-nav' not in text or 'position:fixed;left:14px' in text:
        raise ValueError(f'{c.slug} course nav rewrite failed')
    if c.slug in COURSE_READING_SLUGS:
        if text.count('class="ww-course-reading"')!=1:
            raise ValueError(f'{c.slug} must contain exactly one 延伸閱讀 block')
        if text.index('class="ww-course-reading"')>text.index('class="ww-course-nav"'):
            raise ValueError(f'{c.slug} 延伸閱讀 must sit just before the course nav')
        reading_html=text.split('class="ww-course-reading"',1)[1].split('</aside>',1)[0]
        if 'position:fixed' in reading_html or 'position:absolute' in reading_html:
            raise ValueError(f'{c.slug} 延伸閱讀 must stay in flow')
    elif 'ww-course-reading' in text:
        raise ValueError(f'{c.slug} must not contain the 延伸閱讀 block')
    if text.count('← 課程總覽')!=1 or text.count('aria-label="回到課程總覽"')!=1:
        raise ValueError(f'{c.slug} should keep exactly one 課程總覽 link')
    if text.count('來源與授權')!=1 or text.count('href="../notices/"')!=1:
        raise ValueError(f'{c.slug} should keep exactly one 來源與授權 link')
    return text

def _reject_muse(text, label):
    if re.search(r'muse', text, re.I):
        raise ValueError(f'{label} contains muse')

def _export_body(text):
    match=re.search(r'<body\b[^>]*>(.*?)</body>', text, re.I|re.S)
    if not match:
        raise ValueError('export has no body element')
    return match.group(1)

def _local_export_links(text, page_dir, label):
    """Relative links in a single-file export must resolve. skill-intro is not a page."""
    if 'skill-intro' in text:
        raise ValueError(f'{label} contains skill-intro')
    for match in re.finditer(r'''(?:href|src)\s*=\s*(['"])(.*?)\1''', text, re.I|re.S):
        raw_url=match.group(2).strip()
        parts=urlsplit(raw_url)
        if parts.scheme or parts.netloc:
            continue
        path=unquote(parts.path)
        if path.startswith('/'):
            dest=(ROOT/path.lstrip('/')).resolve()
        elif path:
            dest=(page_dir/path).resolve()
        else:
            dest=page_dir.resolve()
        if dest.is_dir():
            dest=dest/'index.html'
        if not dest.exists():
            raise ValueError(f'{label} broken link {raw_url}')

def _export_head(c, linked):
    """Site title, description, canonical, hreflang, og, twitter and JSON-LD."""
    title=c.t(PAGES[c.slug]['title'])
    description=c.t(PAGES[c.slug]['description'])
    url=c.url()
    ld=json.dumps(linked,ensure_ascii=False).replace('</','<\\/')
    return (
        f'<title>{e(title)}</title>\n'
        f'<meta name="description" content="{e(description,quote=True)}">\n'
        f'<link rel="canonical" href="{e(url,quote=True)}">\n'
        f'<link rel="alternate" hreflang="zh-Hant" href="{e(url,quote=True)}">\n'
        f'<link rel="alternate" hreflang="x-default" href="{e(url,quote=True)}">\n'
        '<meta property="og:type" content="website">\n'
        '<meta property="og:site_name" content="Wilbur Wei · AI Security">\n'
        f'<meta property="og:title" content="{e(title,quote=True)}">\n'
        f'<meta property="og:description" content="{e(description,quote=True)}">\n'
        f'<meta property="og:url" content="{e(url,quote=True)}">\n'
        '<meta property="og:locale" content="zh_TW">\n'
        f'<meta property="og:image" content="{c.base}assets/social-card-v2.png">\n'
        '<meta property="og:image:width" content="1200">\n'
        '<meta property="og:image:height" content="630">\n'
        '<meta property="og:image:alt" content="Wilbur Wei — AI Security · Speaking · Training · Consulting">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        f'<meta name="twitter:title" content="{e(title,quote=True)}">\n'
        f'<meta name="twitter:description" content="{e(description,quote=True)}">\n'
        f'<meta name="twitter:image" content="{c.base}assets/social-card-v2.png">\n'
        f'<script type="application/ld+json">{ld}</script>\n'
    )

def publish_course_notices(c):
    """License page. Body stays as exported. Head duplicates are replaced with WebPage JSON-LD."""
    name='notices.html'
    source=ROOT/'content'/'courses_raw'/name
    raw=source.read_bytes()
    digest=hashlib.sha256(raw).hexdigest()
    if digest!=NOTICES_HTML_SHA256:
        raise ValueError(f'{name} sha256 {digest} does not match the notices export')
    original=raw.decode('utf-8')
    _reject_muse(original, c.slug)
    text=strip_export_head_duplicates(original, c.slug)
    linked=schema(c)
    linked['@graph']=[node for node in linked['@graph'] if node.get('@type')!='FAQPage']
    types=[node.get('@type') for node in linked['@graph']]
    if 'Course' in types or 'WebPage' not in types:
        raise ValueError(f'{c.slug} JSON-LD must include WebPage and not Course')
    head=_export_head(c, linked)
    text,n=re.subn(r'(<head\b[^>]*>)',r'\1\n'+head,text,count=1,flags=re.I)
    if n!=1:
        raise ValueError(f'{c.slug} has no head element')
    if _export_body(original)!=_export_body(text):
        raise ValueError(f'{c.slug} body changed')
    _reject_muse(text, c.slug)
    # The export already has one in-page 「← 課程總覽」 link. Do not add another.
    if 'ww-back' in text or 'aria-label="回到課程總覽"' in text:
        raise ValueError(f'{c.slug} must not add a second back link')
    if text.count('← 課程總覽')!=1:
        raise ValueError(f'{c.slug} should keep exactly one 課程總覽 link')
    _local_export_links(text, ROOT/'courses'/'notices', c.slug)
    return text

def publish_third_party_notices():
    """Copy the plain-text license file byte for byte after sha256 and muse checks."""
    name='THIRD_PARTY_NOTICES.txt'
    source=ROOT/'content'/'courses_raw'/name
    raw=source.read_bytes()
    digest=hashlib.sha256(raw).hexdigest()
    if digest!=NOTICES_TXT_SHA256:
        raise ValueError(f'{name} sha256 {digest} does not match the notices export')
    _reject_muse(raw.decode('utf-8'), name)
    dest=ROOT/'courses'/name
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(raw)

def build(base):
    base=base.rstrip('/')+'/'
    parts=urlsplit(base)
    if parts.scheme not in ['https','http'] or not parts.netloc:
        raise ValueError('site_url must be an absolute HTTP(S) URL')
    if parts.path not in ('/', ''):
        raise ValueError('site_url must be the domain root, with no path prefix')
    host=parts.hostname
    if not host or host.endswith('github.io'):
        raise ValueError('site_url must be the custom domain')
    urls=[]
    for lang in ['zh','en']:
        for slug in PAGES:
            if lang=='en' and slug in ZH_ONLY | ZH_ONLY_COURSES:
                continue
            c=Page(slug,lang,base)
            dst=ROOT/directory(slug,lang)/'index.html'
            dst.parent.mkdir(parents=True,exist_ok=True)
            if slug==NOTICES_SLUG:
                page_html=publish_course_notices(c)
            elif slug in RAW_COURSE_FILES:
                page_html=publish_raw_course(c)
            else:
                page_html=render(c)
            dst.write_text(page_html)
            urls.append(c.url())
    ET.register_namespace('','http://www.sitemaps.org/schemas/sitemap/0.9')
    ET.register_namespace('xhtml','http://www.w3.org/1999/xhtml')
    ET.register_namespace('image','http://www.google.com/schemas/sitemap-image/1.1')
    ns='{http://www.sitemaps.org/schemas/sitemap/0.9}'
    xns='{http://www.w3.org/1999/xhtml}'
    ins='{http://www.google.com/schemas/sitemap-image/1.1}'
    tree=ET.Element(ns+'urlset')
    for lang in ['zh','en']:
        for slug in PAGES:
            if lang=='en' and slug in ZH_ONLY | ZH_ONLY_COURSES:
                continue
            c=Page(slug,lang,base)
            node=ET.SubElement(tree,ns+'url');ET.SubElement(node,ns+'loc').text=c.url();ET.SubElement(node,ns+'lastmod').text=page_lastmod(slug,lang)
            alternates=[('zh-Hant','zh'),('x-default','zh')] if slug in ZH_ONLY or slug in ZH_ONLY_COURSES else [('zh-Hant','zh'),('en','en'),('x-default','zh')]
            for hl,l in alternates:
                ET.SubElement(node,xns+'link',{'rel':'alternate','hreflang':hl,'href':c.url(lang=l)})
            for loc,caption in sitemap_images(c):
                image=ET.SubElement(node,ins+'image')
                ET.SubElement(image,ins+'loc').text=loc
                if caption:
                    ET.SubElement(image,ins+'caption').text=caption
    ET.ElementTree(tree).write(ROOT/'sitemap.xml',encoding='utf-8',xml_declaration=True)
    (ROOT/'robots.txt').write_text(robots_txt(base))
    (ROOT/'llms.txt').write_text(llms_txt(base))
    (ROOT/'llms-full.txt').write_text(llms_full_txt(base))
    (ROOT/'CNAME').write_text(host+'\n')
    (ROOT/'.nojekyll').write_text('Static HTML site. Skip Jekyll processing.\n')
    (ROOT/'404.html').write_text(f'<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>找不到頁面｜Wilbur Wei</title><style>body{{font:18px/1.8 system-ui;background:#f5f2eb;color:#202520;max-width:700px;margin:15vh auto;padding:24px}}a{{color:#294c3e}}</style><main><p>404</p><h1>找不到這個頁面</h1><p>This page could not be found.</p><a href="{base}">回到首頁 / Home</a></main></html>')
    publish_third_party_notices()
    print(f'Built {len(urls)} pages for {base}')

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--site-url',default=CONFIG['site_url'])
    args=parser.parse_args();build(args.site_url)
