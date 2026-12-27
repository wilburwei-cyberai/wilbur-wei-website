"""Sitemap <lastmod> values.

Rule: a page's lastmod is the date its visible content last changed, not the
date it was rebuilt. Guide articles use the dateModified in their Article
schema (see guide_pages.py and WHO_TO_CALL_* in scripts/build.py); the guides
index uses the newest guide date. The other pages use the dates below.

How the dates below were taken (2026-12-14): for each built page, the git
history of wilburwei-cyberai/wilbur-wei-website was walked commit by commit and
the page's visible body text (head, scripts, styles, header, footer and nav
removed) was compared with its parent commit. The date is the newest commit
that changed that text. Commits that only touched markup, JSON-LD, meta tags or
asset links do not count. transformation/ pages have had no visible change
since the v4 upload (2026-09-29).

Update an entry when you change a page's visible content. Never set every
entry to the build date.
"""

PAGE_LASTMOD = {
    ('', 'zh'): '2026-12-17',
    ('', 'en'): '2026-12-17',
    ('about', 'zh'): '2026-12-18',
    ('about', 'en'): '2026-12-18',
    ('speaking', 'zh'): '2026-12-17',
    ('speaking', 'en'): '2026-12-17',
    ('training', 'zh'): '2026-12-17',
    ('training', 'en'): '2026-12-17',
    ('courses', 'zh'): '2026-12-19',
    ('courses/skill-basics', 'zh'): '2026-12-25',
    ('courses/skillspector', 'zh'): '2026-12-25',
    ('courses/casbin-editor', 'zh'): '2026-12-24',
    ('courses/openrefine', 'zh'): '2026-12-24',
    ('courses/autofa', 'zh'): '2026-12-24',
    ('courses/notices', 'zh'): '2026-12-19',
    ('consulting', 'zh'): '2026-12-17',
    ('consulting', 'en'): '2026-12-17',
    ('advisor', 'zh'): '2026-12-17',
    ('advisor', 'en'): '2026-12-17',
    ('lab', 'zh'): '2026-12-18',
    ('lab', 'en'): '2026-12-18',
    ('experience', 'zh'): '2026-12-21',
    ('experience', 'en'): '2026-12-21',
    ('teaching', 'zh'): '2026-12-14',
    ('teaching', 'en'): '2026-12-14',
    ('research', 'zh'): '2026-12-17',
    ('research', 'en'): '2026-12-17',
    ('transformation', 'zh'): '2026-09-29',
    ('transformation', 'en'): '2026-09-29',
    ('guides', 'en'): '2026-11-15',
    ('guides/ai-agent-security-assessment', 'zh'): '2026-12-28',
}
