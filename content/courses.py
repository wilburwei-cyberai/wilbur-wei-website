"""Traditional Chinese online courses.

The public catalog is /courses/. Each course is a child page such as
/courses/skillspector/. To add a course:

1. Append an entry here (slug, title, summary).
2. Add its PAGES title and description in content/pages.py.
3. Register a renderer in scripts/build.py.
4. Add a sitemap lastmod in content/lastmod.py.

Slugs listed here are Chinese only. The index page is Chinese only too.
"""

# First person, on purpose: Wilbur explains how the courses were made.
# Mention Muse by name. Never link to muse.ai.
CATALOG_NOTE = '這些課程是我用 Muse 把好用的 GitHub 工具做成的線上課程，方便不熟 GitHub 的人也能上手使用。課程本體放在 wilburwei.com。'
COURSE_NOTE = '這門課是我用 Muse 把 GitHub 上的 SkillSpector 做成線上課程，方便不熟 GitHub 的人也能上手使用。課程本體放在 wilburwei.com。'

COURSES = [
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
