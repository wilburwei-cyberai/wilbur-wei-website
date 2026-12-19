"""Traditional Chinese online courses.

The public catalog is /courses/. Each course is a child page such as
/courses/skillspector/. To add a course:

1. Append an entry here (slug, title, summary).
2. Add its PAGES title and description in content/pages.py.
3. Register a renderer in scripts/build.py, or add a single-file export under
   content/courses_raw/ for build.py to copy.
4. Add a sitemap lastmod in content/lastmod.py.

Slugs listed here are Chinese only. The index page is Chinese only too.

/courses/notices/ is the license page (NOTICES_SLUG). It is not a course,
so it is not listed in COURSES.
"""

# License page. Chinese only. Not a course, so it stays out of COURSES.
NOTICES_SLUG = 'courses/notices'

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
    {
        'slug': 'courses/casbin-editor',
        'title': 'Casbin Editor 線上課程',
        'summary': '我帶你在瀏覽器裡寫 Casbin 的授權模型與政策，從 PERM、policy、ACL、RBAC 走到 ABAC、matcher 函數與整合上線。',
    },
    {
        'slug': 'courses/openrefine',
        'title': 'OpenRefine 線上課程',
        'summary': '我帶你用 OpenRefine 把髒資料整理成能用的資料，從安裝、匯入、Facet、Cluster、GREL 走到對照、匯出與操作重用。',
    },
    {
        'slug': 'courses/autofa',
        'title': 'AutoFA 線上課程',
        'summary': '我帶你用 NVIDIA 開源的 AutoFA（research preview，還不是 production-ready）分析已完成的 evaluation traces，從 pass rate 走到 failure modes 與可重跑的 detectors。',
    },
]

# JSON-LD for the single-file courses. teaches is each lesson title.
RAW_COURSE_DETAILS = {
    'courses/casbin-editor': {
        'name': 'Casbin Editor 線上課程',
        'description': '繁體中文線上課程，在瀏覽器撰寫 Casbin 授權模型與政策，從 PERM、policy、ACL、RBAC、ABAC 到整合上線。課程由元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩製作。',
        'teaches': [
            'Casbin 與 Casbin Editor 是什麼、解決什麼授權問題',
            'Model 概念：PERM 與 model.conf 結構',
            'Policy 寫法：p、g 規則與 policy.csv',
            '用 Editor 建立並測試 ACL／RBAC 範例',
            'ABAC、matcher 與常用函數',
            '匯出並整合到應用程式、常見錯誤與安全注意事項',
        ],
    },
    'courses/openrefine': {
        'name': 'OpenRefine 線上課程',
        'description': '繁體中文線上課程，用 OpenRefine 把髒資料整理成能用的資料，從安裝、匯入、Facet、Cluster、GREL 到對照、匯出與操作重用。課程由元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩製作。',
        'teaches': [
            'OpenRefine 是什麼？安裝與啟動',
            '匯入資料與建立專案',
            '用 Facet 與 Filter 探索資料',
            '用 Cluster 清理不一致的文字值',
            '用 GREL 做欄位轉換',
            'Reconciliation、匯出與操作歷史重用',
        ],
    },
    'courses/autofa': {
        'name': 'AutoFA 線上課程',
        'description': '繁體中文線上課程，用 NVIDIA 開源的 AutoFA（https://github.com/NVIDIA/AutoFA，research preview，非 production-ready）分析已完成的 evaluation traces，從 pass rate 到 failure modes 與可重跑的 detectors。課程由元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩製作。',
        'teaches': [
            '為什麼只看 pass rate 不夠：AutoFA 是什麼',
            '輸入資料：completed evaluation runs 與 agent traces',
            '安裝與前置條件：uv、coding agent、LLM endpoint 與成本',
            'Top-down taxonomy classification：用已知 failure modes 分類',
            'Bottom-up discovery：發現新 failure modes 與可重跑的 detectors',
            '讀懂分析結果、做 targeted improvement、重跑驗證',
            '風險與限制：sandbox、敏感資料、共享 token 與授權',
        ],
    },
}


def raw_course_nodes(c, pid):
    detail = RAW_COURSE_DETAILS[c.slug]
    url = c.url()
    return [{
        '@type': 'Course',
        '@id': url + '#course',
        'name': detail['name'],
        'description': detail['description'],
        'url': url,
        'inLanguage': 'zh-Hant',
        'provider': {'@id': pid},
        'author': {'@id': pid},
        'teaches': list(detail['teaches']),
        'hasCourseInstance': {
            '@type': 'CourseInstance',
            'courseMode': 'online',
            'inLanguage': 'zh-Hant',
            'instructor': {'@id': pid},
        },
    }]

# Guides that should offer this course in their related-reading list.
GUIDE_LINKS = (
    'guides/ai-agent-security-assessment',
    'guides/who-assesses-ai-agent',
)


def catalog_slugs():
    """Index plus every course, in catalog order."""
    return ['courses', *[course['slug'] for course in COURSES]]
