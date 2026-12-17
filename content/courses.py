"""Traditional Chinese online courses.

The public catalog is /courses/. Each course is a child page such as
/courses/skillspector/. To add a course:

1. Append an entry here (slug, title, summary).
2. Add its PAGES title and description in content/pages.py.
3. Register a renderer in scripts/build.py, or add a single-file export under
   content/courses_raw/ for build.py to copy.
4. Add a sitemap lastmod in content/lastmod.py.

Slugs listed here are Chinese only. The index page is Chinese only too.
"""

# First person. Mention Muse by name. Never link to muse.ai, and do not
# say the course body lives on wilburwei.com.
CATALOG_NOTE = 'GitHub 上有很多好用的資安工具，但不熟 GitHub 的人常常卡在第一步。所以我用 Muse 把這些工具整理成繁體中文線上課程，從安裝到實際操作一步一步帶，讓沒碰過 GitHub 的人也能上手。'
COURSE_NOTE = '這門課是我用 Muse 把 GitHub 上的 SkillSpector 做成線上課程，方便不熟 GitHub 的人也能上手使用。'

COURSES = [
    {
        'slug': 'courses/skill-basics',
        'title': 'Skill 入門線上課程',
        'summary': '從 skill 是什麼、長什麼樣、怎麼使用、怎麼挑，到自己做第一個簡單 skill，最後說明為什麼安裝前要先安檢。',
    },
    {
        'slug': 'courses/skillspector',
        'title': 'SkillSpector 線上課程',
        'summary': '安裝 AI agent skill 之前，用 NVIDIA 開源的 SkillSpector 做安全檢查，並學會看懂報告與安裝決定。',
    },
]

# Guides that should offer this course in their related-reading list.
GUIDE_LINKS = (
    'guides/ai-agent-security-assessment',
    'guides/who-assesses-ai-agent',
)


def catalog_slugs():
    """Index plus every course, in catalog order."""
    return ['courses', *[course['slug'] for course in COURSES]]
