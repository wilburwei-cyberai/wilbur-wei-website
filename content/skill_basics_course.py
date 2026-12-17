"""Skill intro course. Visible Chinese has no dash punctuation.

Lesson text is loaded from skill_basics_data.json. Em dashes in that file are
rewritten here. Code blocks keep YAML frontmatter markers.
"""
import html
import json
import re

from skill_basics_data import DATA

e = html.escape
if 'muse.ai' in json.dumps(DATA):
    raise ValueError('skill basics data must not contain a muse link')

LESSONS = DATA['LESSONS']
WIDGET_AFTER = {'anatomy': 0, 'redflags': 1, 'spotter': 2, 'builder': 2, 'trigger': None}

FAQ = [
    ({'zh': 'skill 是什麼？'},
     {'zh': '課程裡的說法是，skill 是一包事先寫好的指令與資料，教 AI agent 用固定、可靠的方式完成某一類工作，就像給 AI 的工作手冊。'}),
    ({'zh': '沒有用過 skill，要先上哪一門？'},
     {'zh': '建議先上 Skill 入門線上課程（6 課），再上 SkillSpector 線上課程（8 課）。'}),
    ({'zh': '上課需要登入嗎？'},
     {'zh': '不需要，打開網頁就能上課。'}),
    ({'zh': '我的作答和 SKILL.md 草稿會保存嗎？'},
     {'zh': '不會。作答、勾選和草稿只留在這次開啟的頁面裡，重新整理後會回到最初的狀態，填好的 SKILL.md 請先複製或下載。'}),
]


def zh_plain(text):
    text = text.replace('——', '，').replace('—', '，')
    text = re.sub(r'(\d)–(\d)', r'\1 到 \2', text)
    return text.replace('–', '，')


def inline(text):
    parts = re.split(r'(\*\*[^*]+\*\*|`[^`]+`)', zh_plain(text))
    out = []
    for part in parts:
        if part.startswith('**') and part.endswith('**') and len(part) >= 4:
            out.append('<strong>' + e(part[2:-2]) + '</strong>')
        elif part.startswith('`') and part.endswith('`') and len(part) >= 2:
            out.append('<code>' + e(part[1:-1]) + '</code>')
        else:
            out.append(e(part))
    return ''.join(out)


def _p(text):
    return f'<p>{inline(text)}</p>'


def blocks_html(blocks):
    out = []
    for block in blocks:
        kind = block['kind']
        if kind == 'p':
            out.append(_p(block['text']))
        elif kind == 'list':
            out.append('<ul>' + ''.join(f'<li>{inline(item)}</li>' for item in block['items']) + '</ul>')
        elif kind == 'code':
            out.append(
                f'<figure class="course-code"><figcaption>{e(block["title"])}</figcaption>'
                f'<pre><code>{e(block["code"])}</code></pre></figure>'
            )
        elif kind == 'callout':
            out.append(
                f'<aside class="callout-{e(block["tone"])}"><p><strong>{inline(block["title"])}</strong></p>'
                f'<p>{inline(block["text"])}</p></aside>'
            )
        elif kind == 'table':
            head = ''.join(f'<th>{inline(cell)}</th>' for cell in block['head'])
            rows = []
            for row in block['rows']:
                rows.append('<tr>' + ''.join(f'<td>{inline(cell)}</td>' for cell in row) + '</tr>')
            out.append(f'<div class="table-wrap"><table class="guide-table"><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>')
        else:
            raise ValueError(kind)
    return ''.join(out)


def anatomy_html():
    buttons = []
    panels = []
    for index, item in enumerate(DATA['ANATOMY_ITEMS']):
        pressed = 'true' if index == 0 else 'false'
        active = ' is-active' if index == 0 else ''
        buttons.append(
            f'<button type="button" data-anatomy="{e(item["id"])}" aria-pressed="{pressed}">{e(item["label"])}</button>'
        )
        panels.append(
            f'<div class="anatomy-panel{active}" data-anatomy-panel="{e(item["id"])}">'
            f'<p><strong>{e(item["label"])}</strong> <span class="sev">{e(item["tag"])}</span></p>'
            f'<p>{inline(item["text"])}</p></div>'
        )
    return (
        '<div id="anatomy"><h4>結構探索器：點一點每個部分</h4>'
        f'<div class="pattern-filters" role="group" aria-label="Skill 結構探索器">{"".join(buttons)}</div>'
        + ''.join(panels) + '</div>'
    )


def choice_html(kind, title, aria, items, yes, no, yes_key):
    cards = []
    for item in items:
        answer = 'yes' if item[yes_key] else 'no'
        extra = ''
        if kind == 'trigger':
            extra = f'<p><strong>使用者說：</strong>{inline(item["prompt"])}</p><p>{inline(item["skillDesc"])}</p>'
        else:
            extra = f'<h5>{inline(item["title"])}</h5><p>{inline(item["detail"])}</p>'
        cards.append(
            f'<article data-{kind} data-answer="{answer}">{extra}'
            f'<p><button type="button" data-choice="yes" aria-pressed="false">{e(yes)}</button> '
            f'<button type="button" data-choice="no" aria-pressed="false">{e(no)}</button></p>'
            f'<p data-feedback role="status"></p>'
            f'<details><summary>看解析</summary><p>{inline(item["explain"])}</p></details></article>'
        )
    return f'<div id="{kind}"><h4>{e(title)}</h4><div role="group" aria-label="{e(aria)}">{"".join(cards)}</div></div>'


def builder_html():
    return '''<div id="builder"><h4>SKILL.md 產生器</h4>
<p>草稿只保留在當次開啟期間，重新整理後會重新開始，建議填完就複製或下載保存。</p>
<div class="tool-grid">
<label>名稱（name）<input id="sb-name" type="text" autocomplete="off" placeholder="例如 weekly-report"></label>
<label>描述（description）<textarea id="sb-description" rows="3" placeholder="做什麼＋什麼時候用。例如：把工作筆記整理成週報。當使用者要求寫週報或彙整本週進度時使用。"></textarea></label>
<label>步驟（一行一步）<textarea id="sb-steps" rows="4" placeholder="讀使用者提供的筆記，依專案分組&#10;每個專案寫：本週完成、進行中、下週計畫&#10;沒有提到的寫「無」，不要自行編造"></textarea></label>
<label>輸出格式（選填）<textarea id="sb-output" rows="3" placeholder="成品長什麼樣？給一個範例格式。"></textarea></label>
</div>
<p id="sb-name-error" class="tool-status" role="status"></p>
<figure class="course-code builder-preview"><figcaption id="sb-caption">my-skill/SKILL.md</figcaption><pre><code id="sb-preview"></code></pre></figure>
<p><button type="button" id="sb-copy">複製 SKILL.md</button> <button type="button" id="sb-download">下載 SKILL.md</button></p>
<p id="sb-status" class="tool-status" role="status"></p>
<p class="course-note">沒有 JavaScript 時，請依第 5 課的範例自己寫 SKILL.md。產生器只在這次開啟的頁面裡更新預覽。</p>
</div>'''


def redflags_html():
    cards = []
    for item in DATA['RED_FLAGS']:
        cards.append(
            '<article class="redflag-card" data-redflag data-kind="' + e(item['kind']) + '">'
            f'<p>{inline(item["text"])}</p>'
            f'<p class="redflag-kind">{e(item["kind"])}</p>'
            f'<button type="button" data-redflag-open aria-pressed="false" aria-label="紅旗：{e(item["text"])}">點開看分類</button>'
            '</article>'
        )
    return '<div id="redflags"><h4>紅旗圖鑑：點開看它屬於哪種威脅</h4><div role="group" aria-label="紅旗訊號圖鑑">' + ''.join(cards) + '</div></div>'


def quiz_html(lesson):
    questions = []
    for item in lesson['quiz']:
        options = []
        for index, option in enumerate(item['options']):
            options.append(
                f'<button type="button" class="quiz-option" data-option="{index}" aria-pressed="false">{inline(option)} <span data-mark></span></button>'
            )
        questions.append(
            f'<article data-quiz data-answer="{item["answer"]}">'
            f'<p><strong>{inline(item["question"])}</strong></p>'
            + ''.join(options)
            + '<p data-feedback role="status"></p>'
            f'<details><summary>看解析</summary><p>{inline(item["explain"])}</p></details></article>'
        )
    return (
        f'<div data-quiz-lesson><h4>小測驗</h4><p data-quiz-score role="status">已答 0/3 · 答對 0</p>'
        + ''.join(questions) + '</div>'
    )


def widget_html(name):
    if name == 'anatomy':
        return anatomy_html()
    if name == 'trigger':
        return choice_html('trigger', '練習：AI 會選中這個 skill 嗎？', '觸發判斷練習', DATA['TRIGGER_SCENARIOS'], '會觸發', '不會觸發', 'triggers')
    if name == 'spotter':
        return choice_html('spotter', '練習：這個 skill 可以試用嗎？', '挑選判斷練習', DATA['SPOTTER_SCENARIOS'], '可以試用', '先不要裝', 'safe')
    if name == 'builder':
        return builder_html()
    if name == 'redflags':
        return redflags_html()
    raise ValueError(name)


def next_course(c, element_id=None):
    ident = f' id="{element_id}"' if element_id else ''
    return (
        f'<aside class="course-callout"{ident}><h3>下一門課：SkillSpector 線上課程</h3>'
        '<p>學會 skill 之後，下一步是安裝前安檢。這門繁體中文課程帶你實際操作 NVIDIA 開源的 SkillSpector：威脅模式探索、掃描指令產生、風險分數判讀與實作清單。</p>'
        f'<p><a class="button" href="{c.href("courses/skillspector")}">前往 SkillSpector 課程 →</a></p></aside>'
    )


def lesson_html(c, lesson, previous, nxt):
    sections = []
    widget = lesson.get('widget')
    after = WIDGET_AFTER.get(widget)
    last = len(lesson['sections']) - 1
    for index, section in enumerate(lesson['sections']):
        sections.append(f'<h4>{inline(section["heading"])}</h4>' + blocks_html(section['blocks']))
        if widget and (index == after or (after is None and index == last)):
            sections.append(widget_html(widget))
    goals = '<h4>上完這課，你會能夠：</h4><ul>' + ''.join(f'<li>{inline(goal)}</li>' for goal in lesson['goals']) + '</ul>'
    nav = '<div class="lesson-nav">'
    if previous:
        nav += f'<a href="#lesson-{previous["num"]}">← 第 {previous["num"]} 課</a>'
    else:
        nav += '<a href="#map">← 回課程地圖</a>'
    if nxt:
        nav += f'<a href="#lesson-{nxt["num"]}">第 {nxt["num"]} 課：{e(nxt["title"])} →</a>'
    else:
        nav += '<a href="#map">回課程地圖 →</a>'
    nav += '</div>'
    extra = ''
    if lesson['num'] == 6:
        extra = '<p><a href="#checklist">打開安裝前實作清單（0/12）→</a></p>' + next_course(c)
    return (
        f'<article class="lesson" id="lesson-{lesson["num"]}">'
        f'<p class="lesson-meta">第 {lesson["num"]} 課 / 共 6 課 · 約 {lesson["minutes"]} 分鐘</p>'
        f'<h3>{e(lesson["title"])}</h3><p>{inline(lesson["subtitle"])}</p>'
        + goals + ''.join(sections) + quiz_html(lesson)
        + f'<h4>本課重點</h4><p>{inline(lesson["takeaway"])}</p>'
        + f'<p><button type="button" data-complete="{lesson["num"]}" aria-pressed="false">標記這一課完成</button></p>'
        + extra + nav + '</article>'
    )


def checklist_html(c):
    groups = []
    for group in DATA['CHECKLIST']:
        items = []
        for item in group['items']:
            items.append(
                '<li><label class="checkline">'
                f'<input id="{e(item["id"])}" data-check type="checkbox"> <span>{inline(item["text"])}</span>'
                '</label></li>'
            )
        groups.append(f'<h3>{inline(group["title"])}</h3><ul class="checklist">{"".join(items)}</ul>')
    return (
        '<p>彙整第 4 課與第 6 課的檢查項目。下次安裝任何 skill 前，逐項確認再勾選。勾選只留在這次開啟的頁面裡，重新整理後會回到最初的狀態。</p>'
        '<p data-check-progress role="status">清單完成進度 0/12</p>'
        + ''.join(groups) + next_course(c)
    )


def sources_html():
    items = []
    for source in DATA['SOURCES']:
        items.append(
            f'<li><a href="{e(source["url"], quote=True)}" target="_blank" rel="noopener">{e(source["label"])}</a>：{e(source["note"])}</li>'
        )
    return (
        '<p>本課路徑與指令查證於 2026-12-17，依據下列官方文件。工具更新快，實作時請以官方文件最新版為準。</p>'
        f'<ul>{"".join(items)}</ul>'
        '<p>這門課是我用 Muse 做的。路徑與指令依上方官方文件，查證於 2026-12-17，工具更新快，實作時請以官方文件最新版為準。</p>'
        '<p>SkillSpector 是 NVIDIA 的開源專案：'
        '<a href="https://github.com/NVIDIA/SkillSpector" target="_blank" rel="noopener">https://github.com/NVIDIA/SkillSpector</a>，'
        '授權為 <a href="https://www.apache.org/licenses/LICENSE-2.0" target="_blank" rel="noopener">Apache License 2.0</a>。</p>'
    )


def render_skill_basics(c):
    rows = []
    widgets = {2: '結構探索器', 3: '觸發判斷練習', 4: '挑選判斷練習', 5: 'SKILL.md 產生器', 6: '紅旗圖鑑'}
    for lesson in LESSONS:
        rows.append(
            '<tr>'
            f'<td>{lesson["num"]}</td><td>{e(lesson["title"])}</td><td>{inline(lesson["subtitle"])}</td>'
            f'<td>{lesson["minutes"]} 分鐘</td><td>{e(widgets.get(lesson["num"], "無"))}</td></tr>'
        )
    lessons = []
    for index, lesson in enumerate(LESSONS):
        previous = LESSONS[index - 1] if index else None
        nxt = LESSONS[index + 1] if index + 1 < len(LESSONS) else None
        lessons.append(lesson_html(c, lesson, previous, nxt))
    nav = (
        '<div class="anchor-nav">'
        '<a href="#map">課程地圖</a><a href="#lesson-1">第 1 課</a><a href="#lesson-2">第 2 課</a>'
        '<a href="#lesson-3">第 3 課</a><a href="#lesson-4">第 4 課</a><a href="#lesson-5">第 5 課</a>'
        '<a href="#lesson-6">第 6 課</a><a href="#checklist">實作清單</a><a href="#sources">資料來源</a>'
        '<a href="#faq">常見問題</a></div>'
    )
    crumbs = f'<a href="{c.href()}">首頁</a> / <a href="{c.href("courses")}">線上課程</a> / Skill 入門線上課程'
    hero = (
        '<section class="page-hero"><div class="wrap">'
        f'<div class="breadcrumbs">{crumbs}</div>'
        '<span class="eyebrow">WILBUR WEI / ONLINE COURSE</span>'
        '<h1>Skill 入門線上課程</h1>'
        '<p>這門課是我用 Muse 做的，給完全不懂 skill 的人。它從「skill 是什麼」講起，帶你看懂它的結構、學會使用與挑選、親手做一個，最後理解為什麼安裝前要安檢，接著銜接到 SkillSpector 課程。</p>'
        '<p>這頁不需要登入。完成標記、測驗作答、清單勾選和 SKILL.md 草稿都只留在這次開啟的頁面裡，重新整理後會回到最初的狀態，建議填好的 SKILL.md 先複製或下載保存。</p>'
        f'<p>建議順序：先上這門入門課（6 課），再上 <a href="{c.href("courses/skillspector")}">SkillSpector 線上課程</a>（8 課）。</p>'
        '<p><button type="button" id="sb-reset">清除本次進度，重新開始</button></p>'
        + nav + '</div></section>'
    )
    table = (
        '<div class="table-wrap"><table class="guide-table"><thead><tr><th>課次</th><th>主題</th><th>副標</th><th>約</th><th>互動元件</th></tr></thead><tbody>'
        + ''.join(rows) + '</tbody></table></div>'
    )
    mapped = c.section(
        c.heading('MAP', '課程地圖') + table + next_course(c, 'next'),
        id='map',
    )
    lesson_sections = c.section(''.join(lessons), id='lessons')
    practice = c.section(c.heading('CHECKLIST', '安裝前實作清單') + checklist_html(c), id='checklist', tinted=True)
    source = c.section(c.heading('SOURCES', '資料來源') + sources_html(), id='sources')
    faqs = []
    for question, answer in FAQ:
        faqs.append(f'<details><summary>{e(question["zh"])}</summary><p>{e(answer["zh"])}</p></details>')
    faq = c.section(c.heading('QUESTIONS', '常見問題') + f'<div class="faq">{"".join(faqs)}</div>', id='faq', tinted=True)
    return f'<div data-skill-basics>{hero}{mapped}{lesson_sections}{practice}{source}{faq}</div>'


def skill_basics_nodes(c, pid):
    url = c.url()
    return [{
        '@type': 'Course',
        '@id': url + '#course',
        'name': 'Skill 入門線上課程',
        'description': '繁體中文線上課程，從 skill 是什麼、長什麼樣、怎麼使用、怎麼挑，到自己做第一個簡單 skill，最後說明為什麼安裝前要先安檢。課程由元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩製作。',
        'url': url,
        'inLanguage': 'zh-Hant',
        'provider': {'@id': pid},
        'author': {'@id': pid},
        'teaches': [
            '說明 skill 是什麼，以及它和 prompt、工具、MCP 的差別',
            '看懂 skill 資料夾與 SKILL.md 的結構',
            '在 Claude Code 與 Codex 安裝與呼叫 skill',
            '安裝前評估 skill 的來源、權限與行為',
            '自己寫一個簡單的 SKILL.md',
            '理解為什麼安裝 skill 前要先做安全檢查',
        ],
        'hasCourseInstance': {
            '@type': 'CourseInstance',
            'courseMode': 'online',
            'inLanguage': 'zh-Hant',
            'instructor': {'@id': pid},
        },
    }]


def _counts():
    quizzes = sum(len(lesson['quiz']) for lesson in LESSONS)
    checks = sum(len(group['items']) for group in DATA['CHECKLIST'])
    return {
        'anatomy': len(DATA['ANATOMY_ITEMS']),
        'trigger': len(DATA['TRIGGER_SCENARIOS']),
        'spotter': len(DATA['SPOTTER_SCENARIOS']),
        'redflags': len(DATA['RED_FLAGS']),
        'quiz': quizzes,
        'checks': checks,
        'lessons': len(LESSONS),
    }


_got = _counts()
if _got != {'anatomy': 6, 'trigger': 4, 'spotter': 4, 'redflags': 6, 'quiz': 18, 'checks': 12, 'lessons': 6}:
    raise ValueError(_got)
