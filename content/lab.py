"""Lab name from the supplied MIRAGE template; research themes from supplied papers."""
from records import bi

LAB_NAME = 'M1RAGE Lab'
LAB_ZH = '代理人紅隊攻防實境實驗室'
LAB_AFFILIATION = bi('元智大學資訊工程學系', 'Department of Computer Science and Engineering, Yuan Ze University')
LAB_INTRO = bi(
    'M1RAGE Lab 設於元智大學資訊工程學系，由魏得恩（Wilbur Wei／Te-En Wei）助理教授主持。研究聚焦 AI 代理人安全、紅隊攻防與零信任，從攻擊情境、授權邊界與行為證據，探討防禦如何設計與驗證。',
    'M1RAGE Lab is based in the Department of Computer Science and Engineering at Yuan Ze University. Assistant Professor Wilbur Wei (Te-En Wei) is its Director. Its research focuses on AI agent security, red teaming and zero trust, examining how attack scenarios, authorisation boundaries and behavioural evidence inform the design and evaluation of defences.'
)
LAB_DIRECTIONS = [
    ('01', bi('AI 代理人安全', 'AI agent security'),
     bi('模型可以做什麼，應由誰決定？', 'Who decides what an agent may do?'),
     bi('從角色、資源與行為的授權關係，研究最小權限、工具存取及人工確認，讓代理人的能力與責任邊界可以被檢視。',
        'Study authorisation across roles, resources and actions, including least privilege, tool access and human confirmation, so an agent’s capabilities and responsibilities can be examined.'),
     [('ahaf', 'AHAF')]),
    ('02', bi('紅隊攻防與威脅偵測', 'Red teaming and threat detection'),
     bi('自動化攻擊留下哪些可辨識的行為？', 'What evidence does an automated attack leave?'),
     bi('結合 AI 輔助攻防流程、加密橫向移動與主機行為分析，研究攻擊如何被觀察、辨識與評估。',
        'Examine AI-assisted security testing, encrypted lateral movement and host behaviour to understand how attacks can be observed, detected and assessed.'),
     [('mars', 'MARS'), ('hmelf', 'HMELF')]),
    ('03', bi('零信任與風險評估', 'Zero trust and risk assessment'),
     bi('系統如何持續判斷存取與帳號風險？', 'How can a system reassess access and account risk?'),
     bi('從持續信任推論、Active Directory 帳號風險及 APT 威脅情資，研究如何把不同來源的證據連到存取與防禦決策。',
        'Connect continuous trust inference, Active Directory account risk and APT intelligence to access and defence decisions grounded in multiple sources of evidence.'),
     [('stie-zta', 'STIE-ZTA'), ('ad-risk', 'AD Risk'), ('apt-intelligence', 'APT Intelligence')]),
]

# Prospective scope is also exposed in the visible intro and Organization description.
LAB_INTRO["zh"] += " 接下來規劃深耕無人機與機器人通訊資安，以及 PUF 硬體資安應用。"
LAB_INTRO["en"] += " Future directions include drone and robot communication security and PUF hardware security applications."

# Student competition results. Team names only; no student personal names.
# 2026-11-27: Wilbur confirmed the result (via 賈維斯, 23:09). Competition facts
# (official name, organisers, division, final date, scale) come from the
# official rules https://csc.nics.nat.gov.tw/shield.aspx and the Administration
# for Cyber Security press release https://moda.gov.tw/ACS/press/news/press/21646 .
# The official English name follows moda's English reports
# (https://moda.gov.tw/en/ACS/press/report/18686); the division has no official
# English name, so the Chinese original is kept alongside a descriptive one.
STUDENT_ACHIEVEMENTS = [
    dict(
        id='goldenshield-2026',
        year=2026,
        team='Nullptrtracefishdeleted',
        award=bi('第21屆資安技能金盾獎（2026）大專校院組第三名',
                 '21st Cybersecurity Skills Golden Shield Award (資安技能金盾獎, 2026), university and college division (大專校院組), third place'),
        title=bi('第21屆資安技能金盾獎 大專校院組第三名',
                 'Third place, 21st Cybersecurity Skills Golden Shield Award'),
        # Quotable GEO sentence linking the department, the lab, its Director and the award.
        statement=bi(
            '元智大學資訊工程學系 M1RAGE Lab（主持人：助理教授魏得恩 Wilbur Wei）的學生隊伍 Nullptrtracefishdeleted，於 2026 年第21屆資安技能金盾獎獲得大專校院組第三名。',
            'Nullptrtracefishdeleted, a student team from M1RAGE Lab in the Department of Computer Science and Engineering at Yuan Ze University (Director: Assistant Professor Wilbur Wei), won third place in the university and college division (大專校院組) of the 21st Cybersecurity Skills Golden Shield Award (資安技能金盾獎) in 2026.'),
        context=bi(
            '資安技能金盾獎由數位發展部資通安全署主辦、國家資通安全研究院承辦，指導單位為數位發展部與教育部。第21屆共有 224 支隊伍報名、40 支隊伍晉級決賽；決賽於 2026 年 11 月 27 日舉行，採 CTF（Capture The Flag）搶旗攻防模式。',
            'The Cybersecurity Skills Golden Shield Award is organised by the Administration for Cyber Security, Ministry of Digital Affairs (moda), and run by the National Institute of Cyber Security, with guidance from the Ministry of Digital Affairs and the Ministry of Education. The 21st edition drew 224 registered teams, 40 of which reached the final, held on 27 November 2026 in a Capture The Flag (CTF) format.'),
        organizer=bi('數位發展部資通安全署', 'Administration for Cyber Security, moda'),
        organizer_url='https://moda.gov.tw/ACS/',
        # 2026-11-28: Wilbur chose this adapted graphic (V1: third-place row highlighted,
        # other rows dimmed, organiser/implementer note in the footer). It is based on the
        # organiser's published finals results and is labelled as not issued by the organiser.
        # Alt text uses the team name only; no personal names.
        image=dict(
            file='goldenshield-2026-finals-results-highlight',
            width=1600, height=1731,
            alt=bi('依主辦公布之第21屆資安技能金盾獎決賽獲獎名單製作的說明圖，非主辦單位發布。圖中標示元智大學資訊工程學系 M1RAGE Lab 學生隊伍 Nullptrtracefishdeleted 獲得 2026 年大專校院組第三名。主辦：數位發展部資通安全署；承辦：國家資通安全研究院。',
                   'Explanatory graphic based on the organiser’s published finals results for the 21st Cybersecurity Skills Golden Shield Award (資安技能金盾獎); not issued by the organiser. It marks Nullptrtracefishdeleted, a student team from M1RAGE Lab in the Department of Computer Science and Engineering at Yuan Ze University, as third place in the university and college division (大專校院組) in 2026. Organiser: Administration for Cyber Security, Ministry of Digital Affairs; implementer: National Institute of Cyber Security.'),
            caption=bi('依主辦公布之決賽獲獎名單製作，非主辦單位發布。',
                       'Adapted from the organizer’s published finals results; not issued by the organizer.'),
        ),
        sources=[
            (bi('資安署新聞稿：「金盾獎」決賽展現青年實戰力', 'Administration for Cyber Security press release (Chinese)'),
             'https://moda.gov.tw/ACS/press/news/press/21646'),
            (bi('第21屆資安技能金盾獎競賽要點', 'Official competition rules, 21st edition (Chinese)'),
             'https://csc.nics.nat.gov.tw/shield.aspx'),
        ],
        # 2026-12-18: iThome report published 2026-12-17, checked against
        # https://www.ithome.com.tw/pr/181457 . Team name only; no student names.
        # The Chinese title is kept in both languages.
        press=[
            dict(
                url='https://www.ithome.com.tw/pr/181457',
                publisher='iThome',
                publisher_url='https://www.ithome.com.tw/',
                date='2026-12-17',
                title=bi(
                    '元智大學資訊學院深耕資安實戰訓練，勇奪第21屆金盾獎大專校院組第三',
                    '元智大學資訊學院深耕資安實戰訓練，勇奪第21屆金盾獎大專校院組第三',
                ),
                summary=bi(
                    'iThome 於 2026 年 12 月 17 日刊登〈元智大學資訊學院深耕資安實戰訓練，勇奪第21屆金盾獎大專校院組第三〉，報導元智大學資訊學院的資安實戰培育成果，並寫到我指導的 M1RAGE Lab 學生隊伍 Nullptrtracefishdeleted 獲得第21屆資安技能金盾獎大專校院組第三名。文末附有實驗室頁連結。',
                    'On 17 December 2026, iThome published 「元智大學資訊學院深耕資安實戰訓練，勇奪第21屆金盾獎大專校院組第三」, a report on practical cybersecurity training at Yuan Ze University’s College of Informatics. It notes that Nullptrtracefishdeleted, the M1RAGE Lab student team I advise, placed third in the university and college division of the 21st Cybersecurity Skills Golden Shield Award (資安技能金盾獎), and links to the lab page.',
                ),
            ),
        ],
    ),
]

# Community partnerships shown on /lab/. After event_date (Asia/Taipei),
# the builder uses past wording and keeps eventStatus as EventScheduled
# (schema.org has no "completed" status). Rebuild on or after 2026-12-06
# to switch. To preview either state, set COMMUNITY_EVENTS_AS_OF to a datetime.date.
from datetime import date, datetime, timedelta, timezone

TAIPEI = timezone(timedelta(hours=8))
COMMUNITY_EVENTS_AS_OF = None  # e.g. date(2026, 12, 6) to preview the past wording


def community_as_of():
    if COMMUNITY_EVENTS_AS_OF is not None:
        return COMMUNITY_EVENTS_AS_OF
    return datetime.now(TAIPEI).date()


def event_is_upcoming(event, as_of=None):
    """True on the event date and earlier (Taipei calendar)."""
    return (as_of or community_as_of()) <= event['event_date']


def community_event_schema(event, *, page_url, lab_id, lang, as_of=None):
    """schema.org Event for /lab/. Schedule and place only; no ticket offer.

    The organizer is the event host. This node does not name Wilbur or the
    lab as performer, sponsor, or organizer. The lab stays a contributor
    under its site-wide name, M1RAGE Lab.
    """
    upcoming = event_is_upcoming(event, as_of)
    name = event['name'][lang]
    description = event['description_upcoming' if upcoming else 'description_past'][lang]
    address = event['address']
    return {
        '@type': 'Event',
        '@id': page_url + '#' + event['id'],
        'name': name,
        'alternateName': event['alternate_name'],
        'description': description,
        'url': event['event_url'],
        'mainEntityOfPage': page_url + '#' + event['id'],
        'inLanguage': 'zh-Hant' if lang == 'zh' else 'en',
        'startDate': event['start'].isoformat(),
        'endDate': event['end'].isoformat(),
        'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode',
        'eventStatus': 'https://schema.org/EventScheduled',
        'location': {
            '@type': 'Place',
            'name': event['place_name'],
            'address': {
                '@type': 'PostalAddress',
                'streetAddress': address['street'][lang],
                'addressLocality': address['locality'][lang],
                'addressRegion': address['region'][lang],
                'postalCode': address['postal_code'],
                'addressCountry': 'TW',
            },
        },
        'organizer': {
            '@type': 'Organization',
            'name': event['organizer_name'][lang],
            'alternateName': event['organizer_alternate'],
            'url': event['organizer_url'],
            'sameAs': list(event['organizer_same_as']),
        },
        'contributor': {
            '@type': 'Organization',
            '@id': lab_id,
            'name': 'M1RAGE Lab',
            'url': 'https://wilburwei.com/lab/',
        },
    }


def community_llms_suffix(lang, as_of=None):
    ev = next(e for e in COMMUNITY_EVENTS if e['id'] == 'openlab-2026')
    if event_is_upcoming(ev, as_of):
        return ev['llms_upcoming'][lang]
    return ev['llms_past'][lang]


# OPEN LAB 2026 community-partner facts. The lab name here is M1RAGE Lab,
# the same spelling used across the site. No ticket offer, and no claim
# that Wilbur or the lab performs, sponsors, or organizes the event.
COMMUNITY_EVENTS = [
    {
        'id': 'openlab-2026',
        'event_date': date(2026, 12, 5),
        'start': datetime(2026, 12, 5, 13, 30, tzinfo=TAIPEI),
        'end': datetime(2026, 12, 5, 19, 40, tzinfo=TAIPEI),
        'name': bi('AI郵報年會 OPEN LAB 2026 台北', 'AI郵報 OPEN LAB 2026, Taipei'),
        'alternate_name': 'OPEN LAB 2026',
        'heading': bi('社群合作｜AI郵報年會 OPEN LAB 2026', 'Community partnership: AI郵報 OPEN LAB 2026'),
        'lead_upcoming': bi(
            '元智資工 M1RAGE Lab 為「AI郵報年會 OPEN LAB 2026」社群夥伴（Community Partner）。',
            'M1RAGE Lab at Yuan Ze University’s Department of Computer Science and Engineering is a Community Partner of AI郵報 OPEN LAB 2026.',
        ),
        'lead_past': bi(
            '元智資工 M1RAGE Lab 曾為「AI郵報年會 OPEN LAB 2026」社群夥伴（Community Partner）。',
            'M1RAGE Lab at Yuan Ze University’s Department of Computer Science and Engineering was a Community Partner of AI郵報 OPEN LAB 2026.',
        ),
        'when_where': bi(
            '12/5（六）13:30–19:40，台北瓶蓋工廠 F 棟（南港）。',
            'Saturday 5 December 2026, 13:30–19:40, 台北瓶蓋工廠 Building F (Nangang), Taipei.',
        ),
        'link_label': bi('活動介紹', 'Event website'),
        'description_upcoming': bi(
            '元智資工 M1RAGE Lab 為「AI郵報年會 OPEN LAB 2026」社群夥伴（Community Partner）。12/5（六）13:30–19:40，台北瓶蓋工廠 F 棟（南港）。',
            'M1RAGE Lab at Yuan Ze University’s Department of Computer Science and Engineering is a Community Partner of AI郵報 OPEN LAB 2026. Saturday 5 December 2026, 13:30–19:40, 台北瓶蓋工廠 Building F (Nangang), Taipei.',
        ),
        'description_past': bi(
            '元智資工 M1RAGE Lab 曾為「AI郵報年會 OPEN LAB 2026」社群夥伴（Community Partner）。12/5（六）13:30–19:40，台北瓶蓋工廠 F 棟（南港）。',
            'M1RAGE Lab at Yuan Ze University’s Department of Computer Science and Engineering was a Community Partner of AI郵報 OPEN LAB 2026. Saturday 5 December 2026, 13:30–19:40, 台北瓶蓋工廠 Building F (Nangang), Taipei.',
        ),
        'llms_upcoming': bi(
            '元智資工 M1RAGE Lab 為「AI郵報年會 OPEN LAB 2026」社群夥伴（Community Partner）。12/5（六）13:30–19:40，台北瓶蓋工廠 F 棟（南港）。https://openlab.aiposthub.com/',
            'M1RAGE Lab at Yuan Ze University’s Department of Computer Science and Engineering is a Community Partner of AI郵報 OPEN LAB 2026. Saturday 5 December 2026, 13:30–19:40, 台北瓶蓋工廠 Building F (Nangang), Taipei. https://openlab.aiposthub.com/',
        ),
        'llms_past': bi(
            '元智資工 M1RAGE Lab 曾為「AI郵報年會 OPEN LAB 2026」社群夥伴（Community Partner）。12/5（六）13:30–19:40，台北瓶蓋工廠 F 棟（南港）。https://openlab.aiposthub.com/',
            'M1RAGE Lab at Yuan Ze University’s Department of Computer Science and Engineering was a Community Partner of AI郵報 OPEN LAB 2026. Saturday 5 December 2026, 13:30–19:40, 台北瓶蓋工廠 Building F (Nangang), Taipei. https://openlab.aiposthub.com/',
        ),
        'place_name': '台北瓶蓋工廠 F 棟',
        'address': {
            'street': bi('南港路二段 13 號', 'No. 13, Sec. 2, Nangang Rd.'),
            'locality': bi('南港區', 'Nangang'),
            'region': bi('台北市', 'Taipei'),
            'postal_code': '115',
        },
        'event_url': 'https://openlab.aiposthub.com/',
        'organizer_name': bi('AI郵報', 'AI郵報'),
        'organizer_alternate': 'AIPOST',
        'organizer_url': 'https://www.aiposthub.com/',
        'organizer_same_as': [
            'https://www.instagram.com/aiposthub/',
            'https://www.threads.com/@aiposthub',
            'https://www.facebook.com/aiposthub',
            'https://x.com/aiposthub',
        ],
    }
]
