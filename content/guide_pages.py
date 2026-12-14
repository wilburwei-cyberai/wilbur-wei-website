"""Traditional Chinese owner guides.

Source files in content/guides/ are the approved pages. English copies are not
generated: the language switcher on these pages points at /en/guides/.
"""
import html
import re
from pathlib import Path

GUIDE_DIR = Path(__file__).resolve().parent / 'guides'
PUBLISHED = '2026-11-16'

# Related guides shown at the foot of each guide. Chinese pages link to
# Chinese pages; every target is a guide that exists in this build.
RELATED = {
    'guides/who-to-call': ['guides/ransomware-first-24-hours', 'guides/ransomware-prevention-basics', 'guides/ai-agent-security-assessment'],
    'guides/how-to-choose-advisor': ['guides/advisor-vs-internal-roles', 'guides/who-to-call', 'guides/who-assesses-ai-agent'],
    'guides/advisor-vs-internal-roles': ['guides/how-to-choose-advisor', 'guides/who-to-call', 'guides/listed-company-cybersecurity-rules'],
    'guides/ransomware-first-24-hours': ['guides/ransomware-prevention-basics', 'guides/active-directory-compromise', 'guides/who-to-call'],
    'guides/listed-company-cybersecurity-rules': ['guides/ransomware-first-24-hours', 'guides/advisor-vs-internal-roles', 'guides/who-to-call'],
    'guides/semi-e187': ['guides/who-to-call', 'guides/listed-company-cybersecurity-rules', 'guides/how-to-choose-advisor'],
    'guides/ai-agent-security-assessment': ['guides/who-assesses-ai-agent', 'guides/staff-ai-tools-company-data', 'guides/how-to-choose-advisor'],
    'guides/staff-ai-tools-company-data': ['guides/ai-agent-security-assessment', 'guides/who-assesses-ai-agent', 'guides/who-to-call'],
    'guides/who-assesses-ai-agent': ['guides/ai-agent-security-assessment', 'guides/staff-ai-tools-company-data', 'guides/how-to-choose-advisor'],
    'guides/ransomware-prevention-basics': ['guides/ransomware-first-24-hours', 'guides/active-directory-compromise', 'guides/who-to-call'],
    'guides/active-directory-compromise': ['guides/ransomware-prevention-basics', 'guides/ransomware-first-24-hours', 'guides/who-to-call'],
}

# Stable anchors. Shared headings reuse one id; each page still has unique ids.
SECTION_IDS = {
    '先想清楚：你要解決的是哪一種事': 'situation',
    '選人時建議看的五件事': 'criteria',
    '顧問、廠商、內部人員，不要混成同一個人': 'separate-roles',
    '用一張表看差別': 'compare',
    '官方怎麼寫這兩個內部職務': 'official',
    '幕僚能幫什麼、不能代替什麼': 'limits',
    '老闆前 24 小時可以照這個順序看': 'first-day',
    '若你是上市櫃公司：對客戶與市場的溝通，另外有規定': 'listed',
    '先分清：哪一些是令或處理程序，哪一些是指引': 'which-rules',
    '資訊安全長和專責人員：看你落在哪一款': 'staffing',
    '管控指引：用來對照實務，但要先看第 41 條': 'guideline',
    '出事時：重大訊息與年報': 'disclosure',
    '它是什麼、目前是哪一版': 'what',
    '誰會被要求、哪些設備算進去': 'scope',
    '老闆要先準備什麼': 'prepare',
    '什麼時候該找外面的資安幕僚': 'outside',
    '為什麼導入前要先看資安': 'why',
    '上線前建議先核對的幾件事': 'checks',
    '問資訊人員或廠商的清單': 'checklist',
    '找誰評估': 'who-assess',
    '魏得恩的相關經歷': 'background',
    '一張表看風險：會發生什麼、對公司的影響、上線前要確認什麼': 'risk-table',
    '一張表看前 24 小時：做什麼、誰來做': 'first-day-table',
    '員工把客戶資料貼進 AI 工具，風險在哪裡': 'data-risk',
    '個資法與合約：只能點到為止的幾件事': 'law',
    '免費版和公司付費版，差在哪裡': 'free-vs-business',
    '員工用自己的私人 AI 帳號辦公事，有什麼風險': 'personal-accounts',
    'AI 產生的內容，能不能直接當正式報告或對外文件': 'ai-output',
    '老闆這週可以先做的幾件事': 'this-week',
    '上線前要先弄清楚的四個問題': 'four-questions',
    '評估怎麼進行：從試點到上線': 'assessment-steps',
    '評估結果至少要回答的問題': 'report-checklist',
    '最低限度先做的幾件事': 'minimum',
    '為什麼網域帳號（AD）也要一起看': 'why-ad',
    '找誰協助': 'who-help',
    'AD 是什麼，為什麼攻擊者鎖定它': 'what-ad',
    '被拿下時會發生什麼': 'impact',
    '為什麼清除和復原特別費工': 'recovery',
    '平時先做的幾件事': 'prevent',
    '常見問題': 'faq',
    '本頁來源': 'sources',
}
EYEBROW = {
    'faq': 'QUESTIONS',
    'sources': 'SOURCES',
    'outside': 'AN OUTSIDE ADVISOR',
    'background': 'BACKGROUND',
}

_e = html.escape
_TOKEN = re.compile(r'\*\*|\[([^\]]+)\]\(([^)]+)\)|https?://[^\s<>\]]+')


def plain(text):
    """Visible wording of a markdown fragment, without link targets or bold markers."""
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    return text.replace('**', '')


def _anchor(c, label, url):
    label_html = _e(label) if label == url else render_inline(c, label)
    if url.startswith('/'):
        href = c.href(url.strip('/'))
        return f'<a href="{_e(href, quote=True)}">{label_html}</a>'
    return f'<a href="{_e(url, quote=True)}" target="_blank" rel="noopener">{label_html}</a>'


def render_inline(c, text):
    out = []
    pos = 0
    while pos < len(text):
        match = _TOKEN.search(text, pos)
        if not match:
            out.append(_e(text[pos:]))
            break
        out.append(_e(text[pos:match.start()]))
        token = match.group(0)
        if token == '**':
            end = text.find('**', match.end())
            if end < 0:
                out.append(_e(text[match.start():]))
                break
            out.append('<strong>' + render_inline(c, text[match.end():end]) + '</strong>')
            pos = end + 2
        elif match.group(1) is not None:
            out.append(_anchor(c, match.group(1), match.group(2)))
            pos = match.end()
        else:
            out.append(_anchor(c, token, token))
            pos = match.end()
    return ''.join(out)


def _rich_p(inner, css=''):
    return f'<p{f" class=\"{css}\"" if css else ""}>{inner}</p>'


def _split_row(line):
    raw = line.strip()
    if raw.startswith('|'):
        raw = raw[1:]
    if raw.endswith('|'):
        raw = raw[:-1]
    return [cell.strip() for cell in raw.split('|')]


def _is_rule(cells):
    return bool(cells) and all(re.fullmatch(r':?-{3,}:?', cell) for cell in cells)


def parse_blocks(text):
    lines = text.splitlines()
    blocks = []
    index = 0
    while index < len(lines):
        line = lines[index]
        if not line.strip():
            index += 1
            continue
        if line.startswith('### '):
            blocks.append(('h3', line[4:].strip()))
            index += 1
        elif line.startswith('|'):
            rows = []
            while index < len(lines) and lines[index].startswith('|'):
                rows.append(lines[index])
                index += 1
            blocks.append(('table', rows))
        elif line.startswith('- '):
            items = []
            while index < len(lines) and lines[index].startswith('- '):
                items.append(lines[index][2:].strip())
                index += 1
            blocks.append(('ul', items))
        elif re.match(r'\d+\. ', line):
            items = []
            while index < len(lines) and re.match(r'\d+\. ', lines[index]):
                items.append(re.sub(r'^\d+\. ', '', lines[index]).strip())
                index += 1
            blocks.append(('ol', items))
        else:
            parts = [line.strip()]
            index += 1
            while index < len(lines) and lines[index].strip() and not lines[index].startswith(('### ', '|', '- ')) and not re.match(r'\d+\. ', lines[index]):
                parts.append(lines[index].strip())
                index += 1
            blocks.append(('p', ' '.join(parts)))
    return blocks


def render_blocks(c, blocks):
    html_out = ''
    for kind, data in blocks:
        if kind == 'h3':
            html_out += f'<h3>{render_inline(c, data)}</h3>'
        elif kind == 'p':
            html_out += _rich_p(render_inline(c, data))
        elif kind == 'ul':
            html_out += '<ul>' + ''.join(f'<li>{render_inline(c, item)}</li>' for item in data) + '</ul>'
        elif kind == 'ol':
            html_out += '<ol>' + ''.join(f'<li>{render_inline(c, item)}</li>' for item in data) + '</ol>'
        elif kind == 'table':
            rows = [_split_row(row) for row in data]
            rows = [row for row in rows if not _is_rule(row)]
            if not rows:
                continue
            head = ''.join(f'<th>{render_inline(c, cell)}</th>' for cell in rows[0])
            body = ''.join('<tr>' + ''.join(f'<td>{render_inline(c, cell)}</td>' for cell in row) + '</tr>' for row in rows[1:])
            html_out += f'<div class="table-wrap"><table class="guide-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
    return html_out


def _section_id(title):
    try:
        return SECTION_IDS[title]
    except KeyError as exc:
        raise KeyError(f'no anchor id for guide heading: {title}') from exc


def _parse_faq(body):
    parts = re.split(r'^### ', body, flags=re.M)
    if parts[0].strip():
        raise ValueError('FAQ section has text before the first question')
    pairs = []
    note = ''
    for part in parts[1:]:
        title, _, rest = part.partition('\n')
        paragraphs = [p.strip() for p in rest.strip().split('\n\n') if p.strip()]
        if paragraphs and paragraphs[-1].startswith('本頁整理於'):
            if note:
                raise ValueError('more than one update note in a guide')
            note = paragraphs[-1]
            paragraphs = paragraphs[:-1]
        if not paragraphs:
            raise ValueError(f'FAQ answer is empty: {title.strip()}')
        pairs.append((title.strip(), '\n\n'.join(paragraphs)))
    if not note:
        raise ValueError('guide is missing the 本頁整理於 note')
    return pairs, note


def parse_guide(text):
    h1 = text.splitlines()[0]
    if not h1.startswith('# '):
        raise ValueError('guide must start with an H1')
    h1 = h1[2:].strip()
    slug = re.search(r'^- slug：`([^`]+)`$', text, re.M).group(1).strip('/')
    title = re.search(r'^- title：(.*)$', text, re.M).group(1).strip()
    description = re.search(r'^- meta description.*?：(.*)$', text, re.M).group(1).strip()
    if len(description) > 160:
        raise ValueError(f'{slug} description is {len(description)} characters')
    published_match = re.search(r'^- published：(\d{4}-\d{2}-\d{2})$', text, re.M)
    published = published_match.group(1) if published_match else PUBLISHED
    modified_match = re.search(r'^- modified：(\d{4}-\d{2}-\d{2})$', text, re.M)
    modified = modified_match.group(1) if modified_match else published
    summary = re.findall(r'^- 先看結論：(.+)$', text, re.M)
    if len(summary) not in (0, 3):
        raise ValueError(f'{slug} needs exactly 3 summary points, found {len(summary)}')
    body = text.split('\n---\n', 1)[1].strip()
    chunks = re.split(r'^## ', body, flags=re.M)
    intro = chunks[0].strip()
    intro_blocks = parse_blocks(intro)
    if any(kind != 'p' for kind, _ in intro_blocks):
        raise ValueError(f'{slug} intro is not paragraphs only')
    sections = []
    faq = note = None
    for chunk in chunks[1:]:
        title_line, _, rest = chunk.partition('\n')
        title_line = title_line.strip()
        section_id = _section_id(title_line)
        if section_id == 'faq':
            faq, note = _parse_faq(rest)
            sections.append({'id': section_id, 'title': title_line, 'blocks': []})
        else:
            sections.append({'id': section_id, 'title': title_line, 'blocks': parse_blocks(rest)})
    if not faq or not any(section['id'] == 'sources' for section in sections):
        raise ValueError(f'{slug} is missing FAQ or sources')
    ids = [section['id'] for section in sections]
    if len(ids) != len(set(ids)):
        raise ValueError(f'{slug} has duplicate section ids: {ids}')
    urls = []
    for match in re.finditer(r'\[([^\]]+)\]\((https?://[^)]+)\)|https?://[^\s<>\]]+', text.split('\n---\n', 1)[1]):
        url = match.group(2) or match.group(0)
        urls.append(url.rstrip(')。，、；。'))
    return {
        'slug': slug,
        'title': title,
        'description': description,
        'h1': h1,
        'intro': [block for _, block in intro_blocks],
        'sections': sections,
        'faq': faq,
        'note': note,
        'published': published,
        'modified': modified,
        'summary': [point.strip() for point in summary],
        'urls': urls,
    }


class Guide(dict):
    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError as exc:
            raise AttributeError(name) from exc


def load_guides():
    guides = []
    for path in sorted(GUIDE_DIR.glob('*.md')):
        guides.append(Guide(parse_guide(path.read_text())))
    if len(guides) != 10:
        raise ValueError(f'expected 10 guides, found {len(guides)}')
    return guides


GUIDES = load_guides()
GUIDE_BY_SLUG = {guide.slug: guide for guide in GUIDES}


def text_chunks(guide):
    """Plain-text pieces that must survive into the published page."""
    chunks = [guide.h1, plain(guide.note), *(plain(text) for text in guide.intro)]
    for section in guide.sections:
        chunks.append(section['title'])
        for kind, data in section['blocks']:
            if kind in ('h3', 'p'):
                chunks.append(plain(data))
            elif kind in ('ul', 'ol'):
                chunks.extend(plain(item) for item in data)
            elif kind == 'table':
                for row in data:
                    cells = _split_row(row)
                    if _is_rule(cells):
                        continue
                    chunks.extend(plain(cell) for cell in cells if cell.strip())
    for question, answer in guide.faq:
        chunks.append(question)
        chunks.append(plain(answer))
    return [re.sub(r'\s+', '', chunk) for chunk in chunks if chunk.strip()]


def date_line(c, published, modified):
    """Visible publish/update dates; the values are the ones in the Article schema."""
    def stamp(value):
        return f'<time datetime="{value}">{value}</time>'
    if c.lang == 'zh':
        inner = f'發布日期：{stamp(published)}｜最後更新：{stamp(modified)}'
    else:
        inner = f'Published: {stamp(published)} · Last updated: {stamp(modified)}'
    return f'<p class="identity byline guide-dates">{inner}</p>'


def summary_html(c, points):
    if not points:
        return ''
    items = ''.join(f'<li>{render_inline(c, point)}</li>' for point in points)
    return f'<div class="callout guide-summary"><p><strong>先看結論</strong></p><ul>{items}</ul></div>'


def related_html(c, title, items, tinted=False):
    """items: list of (href, label). A closing section of internal links."""
    links = ''.join(f'<li><a href="{_e(href, quote=True)}">{_e(label)}</a></li>' for href, label in items)
    inner = c.heading('RELATED', title) + f'<ul>{links}</ul>'
    return c.section(inner, id='related', tinted=tinted, css='guide')


def render_guide(c, guide, guides_label, byline_html='', related=None):
    anchors = [(section['id'], section['title']) for section in guide.sections]
    crumbs = (
        f'<a href="{c.href()}">首頁</a> / '
        f'<a href="{c.href("guides")}">{_e(guides_label)}</a> / {_e(guide.h1)}'
    )
    paras = ''.join(
        _rich_p(render_inline(c, text), 'lead' if index == 0 else 'hero-follow')
        for index, text in enumerate(guide.intro)
    )
    nav = '<div class="anchor-nav">' + ''.join(f'<a href="#{key}">{_e(label)}</a>' for key, label in anchors) + '</div>'
    hero = (
        '<section class="page-hero"><div class="wrap">'
        f'<div class="breadcrumbs">{crumbs}</div><span class="eyebrow">WILBUR WEI / GUIDE</span>'
        f'<h1>{_e(guide.h1)}</h1>{byline_html}{date_line(c, guide.published, guide.modified)}'
        f'{summary_html(c, guide.summary)}{paras}{nav}</div></section>'
    )
    body = ''
    for index, section in enumerate(guide.sections):
        if section['id'] == 'sources':
            note = _rich_p(render_inline(c, guide.note), 'status-note')
            body += c.section(note, id='updated', tinted=False)
        eyebrow = EYEBROW.get(section['id'], 'GUIDE')
        inner = c.heading(eyebrow, section['title'])
        if section['id'] == 'faq':
            items = ''.join(
                f'<details><summary>{_e(question)}</summary>{_rich_p(render_inline(c, answer))}</details>'
                for question, answer in guide.faq
            )
            inner += f'<div class="faq">{items}</div>'
        else:
            inner += render_blocks(c, section['blocks'])
        # The note sits between FAQ and sources, so tint from the following section.
        tinted = (index + (1 if section['id'] == 'sources' else 0)) % 2 == 1
        body += c.section(inner, id=section['id'], tinted=tinted, css='guide')
    if related:
        body += related_html(c, related[0], related[1], tinted=(len(guide.sections) + 1) % 2 == 1)
    return hero + body
