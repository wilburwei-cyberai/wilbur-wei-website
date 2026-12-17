"""SkillSpector online course, rewritten in Traditional Chinese.

Source of commands and figures: NVIDIA/SkillSpector README read on 2026-12-17.
The page states that date. Chinese prose does not use dash punctuation.
"""
import html
import json
import math

from courses import COURSE_NOTE
from geo import TITLE

e = html.escape
REPO = 'https://github.com/NVIDIA/SkillSpector'
LICENSE = 'https://www.apache.org/licenses/LICENSE-2.0'
READ_ON = '2026-12-17'

COURSE_FAQ = [
    ({'zh': 'SkillSpector 是誰開發的？'},
     {'zh': 'SkillSpector 是 NVIDIA 的開源專案，以 Apache License 2.0 釋出，原始碼在 GitHub 的 NVIDIA/SkillSpector（https://github.com/NVIDIA/SkillSpector）。這門課的內容由魏得恩整理，改寫自該專案 2026-12-17 讀取的 README。'}),
    ({'zh': 'SkillSpector 掃描通過，就代表 skill 一定安全嗎？'},
     {'zh': '不代表。SkillSpector 是安裝前的檢驗，不是 sandbox，也不會在安裝後隔離 skill。掃描通過代表沒有發現已知模式的風險，不等於保證安全。非英文內容、圖片中的文字、加密或編譯過的內容，以及執行時的行為，都是它看不到的地方。'}),
    ({'zh': '需要會寫程式才能上課嗎？'},
     {'zh': '課程包含安裝與執行指令的步驟，也提供 Docker 這種不必先裝 Python 的方式。看得懂終端機指令會比較容易跟上。'}),
]


def _p(text):
    return f'<p>{e(text)}</p>'


def _ul(items):
    return '<ul>' + ''.join(f'<li>{e(item)}</li>' for item in items) + '</ul>'


def _code(label, code):
    return (
        f'<figure class="course-code"><figcaption>{e(label)}</figcaption>'
        f'<pre><code>{e(code)}</code></pre></figure>'
    )


def _note(text):
    return f'<p class="course-note">{e(text)}</p>'


def _link(url, label):
    return f'<a href="{e(url, quote=True)}" target="_blank" rel="noopener">{e(label)}</a>'


def _attribution():
    return (
        '<p class="course-note">課程內容由魏得恩整理，改寫自 NVIDIA 官方開源專案 '
        f'{_link(REPO, "NVIDIA/SkillSpector")} 的 README'
        f'（{READ_ON} 讀取，{_link(LICENSE, "Apache License 2.0")}）。'
        '指令與數字以官方文件最新版為準。</p>'
    )


def _quiz(question, options, answer_index, explain):
    letters = 'ABCDEFGH'
    items = ''.join(f'<li>{e(option)}</li>' for option in options)
    return (
        '<details class="quiz"><summary>'
        f'小測驗：{e(question)}</summary><ol type="A">{items}</ol>'
        f'<div class="answer"><p><strong>答案：</strong>{e(letters[answer_index])}，{e(options[answer_index])}</p>'
        f'<p>{e(explain)}</p></div></details>'
    )


def _lesson(module):
    blocks = []
    for section in module['sections']:
        blocks.append(f'<h4>{e(section["heading"])}</h4>')
        blocks.extend(_p(text) for text in section.get('paragraphs', []))
        if section.get('code'):
            blocks.append(_code(section.get('code_label', '指令'), section['code']))
        if section.get('note'):
            blocks.append(_note(section['note']))
    takeaways = '<h4>重點整理</h4>' + _ul(module['takeaways'])
    quiz = module['quiz']
    return (
        f'<article class="lesson" id="{e(module["id"])}">'
        f'<p class="lesson-meta">第 {e(module["no"])} 課 · 閱讀大約 {module["minutes"]} 分鐘</p>'
        f'<h3>{e(module["no"])} {e(module["title"])}</h3>'
        f'<p>{e(module["subtitle"])}</p>'
        '<h4>學習目標</h4>' + _ul(module['objectives'])
        + ''.join(blocks) + takeaways
        + _quiz(quiz['question'], quiz['options'], quiz['answer'], quiz['explain'])
        + '</article>'
    )


MODULES = [
    {
        'id': 'm1', 'no': '01', 'title': '為什麼 Skill 需要安檢', 'minutes': 6,
        'subtitle': '先搞懂問題：agent skill 是以隱含信任在執行的',
        'objectives': [
            '說得出 agent skill 的信任問題出在哪裡',
            '記住三個關鍵研究數字：26.1%、5.2%、2.12 倍',
            '知道 SkillSpector 回答的是哪一個問題',
        ],
        'sections': [
            {
                'heading': 'Skill 是什麼，風險又在哪裡',
                'paragraphs': [
                    'AI agent skill 是給 Claude Code、Codex CLI、Gemini CLI 這類工具用的擴充包。它通常包含一份 SKILL.md 說明（告訴 agent 何時啟用、怎麼做事），有時還附上可執行的腳本、相依套件清單或 MCP 工具定義。',
                    '問題在於：skill 一旦安裝，agent 就會照它的指示行動，包括讀檔案、跑指令、連網路。換句話說，你等於把一部分操作權交給一個陌生人寫的說明書加程式碼，而多數人在安裝前幾乎不會逐行檢查。官方文件用的詞是 implicit trust and minimal vetting，也就是隱含信任、極少審查。',
                ],
            },
            {
                'heading': '研究數字：這不是假設性風險',
                'paragraphs': [
                    'SkillSpector 背後的研究是 Agent Skills in the Wild: An Empirical Study of Security Vulnerabilities at Scale（Liu et al., 2026）。README 寫的樣本是：從主要市集收集 42,447 個 skill，其中 31,132 個完成分析。在完成分析的子集裡，26.1% 含有至少一個漏洞，5.2% 顯示可能的惡意意圖。',
                    '另一個關鍵發現：附帶可執行腳本的 skill，出現漏洞的機率是沒有腳本的 2.12 倍。純文字說明也可能藏 prompt injection，但說明加上程式碼的組合才是風險最高的形態。這也是掃描器對可執行檔案計分更重的原因（第 4 課會講）。',
                ],
                'note': '這組數字描述的是研究樣本，不是「你裝的每個 skill 都有 26.1% 的機率有問題」。它的用途是說明：未經檢查就安裝，期望損失並不低。',
            },
            {
                'heading': 'SkillSpector 回答一個問題',
                'paragraphs': [
                    'SkillSpector 是 NVIDIA 開源的 skill 安全掃描器（Apache License 2.0）。它在安裝前檢查 skill 的內容，要回答的問題是：這個 skill 安全到可以安裝嗎？',
                    '它掃描的對象包括 Claude Code、Codex 與 MCP skill，偵測漏洞、惡意模式、prompt injection、資料外洩與供應鏈風險。它也是 NVIDIA Verified Skills pipeline 的一環。通過掃描、評估與簽署的 skill，才會發布到 NVIDIA 的 skill 目錄。',
                    '先建立正確期待：SkillSpector 是安裝前的檢驗，不是 sandbox。它不會執行被掃的 skill，也不會在你安裝之後隔離它。掃描通過代表沒發現已知模式的風險，不是保證安全。',
                ],
            },
        ],
        'takeaways': [
            'Skill 等於指示，而且常常還有程式碼。安裝等於授權 agent 照做。',
            '研究樣本中，完成分析的子集有 26.1% 含漏洞、5.2% 顯示可能的惡意意圖；有腳本者風險是 2.12 倍。',
            'SkillSpector 是安裝前檢驗，不是執行期防護或 sandbox。',
        ],
        'quiz': {
            'question': '下列哪一種 skill 形態，依研究數據風險最高？',
            'options': [
                '只有一份 SKILL.md 說明、沒有任何腳本',
                '附帶可執行腳本的 skill',
                '星星數很多、很多人安裝的 skill',
                '檔案數量最少的 skill',
            ],
            'answer': 1,
            'explain': '研究發現附帶可執行腳本的 skill，出現漏洞的機率是沒有腳本的 2.12 倍。受歡迎程度不是安全保證。熱門 skill 一旦被植入惡意內容，影響反而更大。',
        },
    },
    {
        'id': 'm2', 'no': '02', 'title': '安裝 SkillSpector', 'minutes': 8,
        'subtitle': 'uv、pip、原始碼、Docker 四條路，挑一條走完',
        'objectives': [
            '選對 Python 版本（3.12 或 3.13）並說得出原因',
            '用 uv 或 pip 完成安裝並驗證版本',
            '知道不想裝 Python 時的 Docker 替代方案',
        ],
        'sections': [
            {
                'heading': '先選 Python 版本：3.12 或 3.13',
                'paragraphs': [
                    '套件宣告支援 Python >=3.12、<3.16，但官方建議安裝時用 3.12 或 3.13。原因是相依套件 yara-python 4.5.4 只提供 CPython 3.12 與 3.13 的預編譯 wheel。用 3.14 或 3.15 會需要本機的 C 編譯工具鏈從原始碼編譯，也可能因為 OpenSSL 4 標頭而失敗。',
                    '所以下面的指令都明確指定 3.13，不要讓工具自己挑系統預設版本。若編譯 YARA 失敗，就改回 3.12 或 3.13。',
                ],
            },
            {
                'heading': '方法一：uv tool（最快，適合只要 CLI）',
                'paragraphs': ['只想用 CLI 的話，一行裝完。uv 會幫你隔離環境。'],
                'code': 'uv tool install --python 3.13 git+https://github.com/NVIDIA/skillspector.git\n\n# 之後更新：\nuv tool update skillspector',
                'code_label': 'uv 安裝',
            },
            {
                'heading': '方法二：pip（PyPI）',
                'paragraphs': [
                    '在虛擬環境裡用 pip 安裝或升級。加上 [mcp] extra 可以同時取得 MCP server 功能（第 7 課會用到）。PyPI 上還沒有正式發行版時，下面的 Git 安裝仍然可用。',
                ],
                'code': "python -m pip install --upgrade skillspector\n\n# 含 MCP server：\npython -m pip install --upgrade 'skillspector[mcp]'",
                'code_label': 'pip 安裝',
            },
            {
                'heading': '方法三：從原始碼安裝',
                'paragraphs': ['想看原始碼或在這個版本上使用時，先建虛擬環境並啟用，再跑 make install。參與開發要另外看 README 的 Development setup。'],
                'code': 'git clone https://github.com/NVIDIA/skillspector.git\ncd skillspector\nuv venv --python 3.13 .venv && source .venv/bin/activate\nmake install',
                'code_label': '原始碼安裝',
            },
            {
                'heading': '方法四：Docker（免裝 Python）',
                'paragraphs': ['用 repo 附的 Dockerfile 自行建 image。基底是 Docker Official Python 的 python:3.12-slim-bookworm。掃描時把 skill 目錄以唯讀方式掛到 /scan。容器預設以非特權使用者執行。'],
                'code': 'make docker-build\n# 或：docker build -t skillspector .\n\ndocker run --rm -v "$PWD/my-skill:/scan:ro" skillspector scan /scan --no-llm',
                'code_label': 'Docker',
                'note': 'Windows 受 WDAC（應用程式控制）管理的環境，可能擋下未簽署的原生模組（ormsgpack、yara-python），導致掃描無法啟動。官方建議改用 WSL 或 Docker，或請管理者把安裝目錄加入允許清單。',
            },
            {
                'heading': '官方另外寫的 pipx',
                'paragraphs': ['README 在 Python 安裝說明裡還有一條 pipx。先安裝 Python 3.13，讓 python3.13 出現在 PATH，再執行：'],
                'code': 'pipx install --python python3.13 git+https://github.com/NVIDIA/skillspector.git',
                'code_label': 'pipx',
            },
            {
                'heading': '驗證安裝',
                'paragraphs': ['裝完先確認指令可用。README 的驗證指令是 skillspector --version。'],
                'code': 'skillspector --version\nskillspector scan --help',
                'code_label': '驗證',
            },
        ],
        'takeaways': [
            'Python 用 3.12 或 3.13，避免 yara-python 沒有 wheel、要自己編譯。',
            'uv tool 一行裝完。要 MCP 功能記得安裝 skillspector[mcp]。',
            'Docker 適合不想碰 Python 環境，或 Windows WDAC 受限的機器。',
        ],
        'quiz': {
            'question': '為什麼官方建議用 Python 3.12 或 3.13，而不是 3.14？',
            'options': [
                '3.14 效能比較差',
                'yara-python 4.5.4 只提供 3.12 與 3.13 的預編譯 wheel，新版要自己編譯原生模組',
                'SkillSpector 的語法不相容 3.14',
                '3.14 還沒正式發布',
            ],
            'answer': 1,
            'explain': '套件宣告支援到 <3.16，但 yara-python 4.5.4 沒有 3.14 與 3.15 的 wheel。安裝時要本機編譯，而且可能失敗，所以指令都明確指定 Python 3.13。',
        },
    },
    {
        'id': 'm3', 'no': '03', 'title': '第一次掃描', 'minutes': 8,
        'subtitle': '四種輸入、一條指令，先跑靜態掃描',
        'objectives': [
            '掃描目錄、單一 SKILL.md、Git repo 與 zip 四種輸入',
            '理解 --no-llm 的意義：純靜態、檔案內容不離開本機',
            '輸出 terminal、JSON、Markdown、SARIF 四種報告',
        ],
        'sections': [
            {
                'heading': '四種輸入格式',
                'paragraphs': ['SkillSpector 接受本機目錄、單一 SKILL.md 檔、Git repository URL、zip 壓縮檔。你可以在下載安裝之前，直接掃遠端 repo 或別人傳來的壓縮檔。'],
                'code': '# 掃本機目錄\nskillspector scan ./my-skill/\n\n# 掃單一 SKILL.md\nskillspector scan ./SKILL.md\n\n# 掃 Git repository（安裝前先掃）\nskillspector scan https://github.com/user/my-skill\n\n# 掃 zip 檔\nskillspector scan ./my-skill.zip',
                'code_label': '基本用法',
                'note': '遠端與壓縮檔有兩道上限，超過就直接拒絕（fail closed，錯誤是 IngestLimitExceededError）。單次攝入 INGEST_MAX_BYTES 是 100 MiB，用在串流下載的 URL、zip 解壓後的總大小，以及 Git clone 之後的磁碟用量。zip 內最多 INGEST_MAX_ZIP_MEMBERS 是 10,000 個項目。另外還有每檔 1 MB 的分析上限 MAX_FILE_BYTES，那是攝入之後、個別分析器會讀多少，和上面兩道攝入上限不同。',
            },
            {
                'heading': '先加 --no-llm：純靜態掃描',
                'paragraphs': [
                    '預設掃描包含 LLM 語意分析，需要設定 provider 與金鑰（第 6 課）。第一次上手建議先加 --no-llm：只跑靜態分析，比較快，不需要任何金鑰，而且被掃檔案的內容不送去 LLM provider。',
                    '要注意的取捨：--no-llm 的低分不等於完整掃描是乾淨的。報告會標示掃描模式。判讀時要把這點算進去（第 4 課）。',
                ],
                'code': 'skillspector scan ./my-skill/ --no-llm',
                'code_label': '靜態掃描',
            },
            {
                'heading': '四種輸出格式',
                'paragraphs': ['terminal 是預設的人讀格式。JSON 給程式與 CI。Markdown 適合貼進文件或 PR。SARIF 給 CI/CD 與 IDE。同一次掃描可以用可重複的 --report 再多寫幾份。--format 與 --output 仍是主要報告。每份目的地必須不同，額外報告不支援把路徑寫成 -。'],
                'code': '# JSON（機器可讀）\nskillspector scan ./my-skill/ --format json --output report.json\n\n# Markdown（文件用）\nskillspector scan ./my-skill/ --format markdown --output report.md\n\n# SARIF（CI / IDE）\nskillspector scan ./my-skill/ --format sarif --output report.sarif\n\n# 一次產多份\nskillspector scan ./my-skill/ --format json --output report.json \\\n  --report markdown=report.md --report sarif=report.sarif',
                'code_label': '輸出格式',
            },
            {
                'heading': '動手試：掃一個你已經裝了的 skill',
                'paragraphs': ['找一個你本機已安裝的 skill 目錄，例如 ~/.claude/skills/ 底下的某個，先用 --no-llm 掃一次，看看報告長什麼樣子。下一課逐欄拆解報告。這一頁下方的工具區有指令產生器，可以依輸入類型與格式拼出指令，再複製到終端機執行。'],
            },
        ],
        'takeaways': [
            '目錄、SKILL.md、Git URL、zip 都能掃。安裝前就能先掃遠端來源。',
            '--no-llm 代表純靜態、免金鑰、檔案內容不送去 LLM，但結論強度較弱。',
            'terminal 給人看，JSON 與 SARIF 給工具鏈，Markdown 給文件。',
        ],
        'quiz': {
            'question': '加上 --no-llm 掃描時，下列敘述何者正確？',
            'options': [
                '掃描結果與完整掃描完全等價',
                '只跑靜態分析，被掃檔案內容不送往任何 LLM provider',
                '會跳過所有供應鏈檢查',
                '不需要安裝 Python',
            ],
            'answer': 1,
            'explain': '--no-llm 只跑靜態分析，檔案內容留在本機。供應鏈的 SC4 檢查仍會把套件名稱與版本送到 OSV.dev 查 CVE（第 6 課的信任模型會細講）。',
        },
    },
    {
        'id': 'm4', 'no': '04', 'title': '讀懂報告與風險分數', 'minutes': 10,
        'subtitle': '0 到 100 分怎麼算，SAFE、CAUTION、DO NOT INSTALL 怎麼判',
        'objectives': [
            '逐欄讀懂 terminal 報告：分數、嚴重程度、建議、發現列表',
            '用公式推算分數：基本點 × 信心度 × 遞減權重 × 可執行加成',
            '知道 CRITICAL 覆寫規則與掃描完整性如何影響建議',
        ],
        'sections': [
            {
                'heading': '先看一份 README 的範例報告',
                'paragraphs': ['以下節錄自 README 的終端機範例（suspicious-skill）。兩筆發現會互相印證：E2 先收集環境變數（含 API key），E1 再把資料送到外部伺服器。單獨看各有解釋空間，合起來就是憑證外洩的鏈條。'],
                'code': 'SkillSpector Security Report  v2.0.0\nSkill: suspicious-skill\nSource: ./suspicious-skill/\nScanned: 2026-01-29 10:30:00 UTC\n\n        Risk Assessment\nMetric          Value\nScore           78/100\nSeverity        HIGH\nRecommendation  DO NOT INSTALL\n\n        Components (3)\nFile              Type      Lines  Executable\nSKILL.md          markdown    142  No\nscripts/sync.py   python       87  Yes\nrequirements.txt  text          3  No\n\nIssues (2)\n  HIGH: Env Variable Harvesting (E2)\n    Location: scripts/sync.py:23\n    Confidence: 94%\n\n  HIGH: External Transmission (E1)\n    Location: scripts/sync.py:45\n    Confidence: 89%',
                'code_label': '範例報告（README）',
            },
            {
                'heading': '分數公式：四個因子',
                'paragraphs': [
                    '每個有效發現（未被 baseline 抑制者）依嚴重程度給基本點：CRITICAL 50、HIGH 25、MEDIUM 10、LOW 5。再乘上該發現的信心度（confidence，0 到 1）。信心度不是正數的發現不計分。',
                    '同一個規則 ID 的多筆發現會遞減。依嚴重程度由高到低排序後，前三筆分別以全額、半額、四分之一計分，第四筆起不再加分，但仍出現在報告裡。這樣做是為了避免同一問題重複出現把分數灌爆。',
                    '發現若位於可執行檔案，再乘上 1.3。總分無條件捨去小數，上限 100。README 另寫：某些情況會有最低分，例如未經允許就排除可執行內容。',
                    '用範例的兩筆做驗算：E2 是 HIGH、信心 94%、在可執行檔 sync.py，25 × 0.94 × 1.3 約 30.6。E1 是 HIGH、信心 89%、同檔，25 × 0.89 × 1.3 約 28.9。兩者相加約 59.5，捨去小數是 59。範例報告寫 78，表示完整報告還有節錄裡沒寫出的發現或計分細節。重點是掌握公式結構。',
                    'README 另外給了一個對得起來的例子：一筆 HIGH、信心度 0.4、在 Markdown（不是可執行檔），分數是 10，總分級 LOW，但 max_issue_severity 仍是 HIGH。這一頁的分數模擬器依同一套公式實作，可以自己增刪發現驗證。',
                ],
            },
            {
                'heading': '分級與建議',
                'paragraphs': [
                    '0 到 20 分：LOW，建議 SAFE。21 到 50：MEDIUM，建議 CAUTION。51 到 80：HIGH，建議 DO NOT INSTALL。81 到 100：CRITICAL，建議 DO NOT INSTALL。',
                    '兩個重要覆寫規則。第一，只要有任一有效的 CRITICAL 發現，不論總分多低，建議直接變 DO NOT INSTALL。CLI 以 exit code 1 結束，MCP 回傳 safe_to_install=false。被 baseline 抑制的發現不觸發這條。第二，掃描不完整或降級時，原本 SAFE 的建議會降為 CAUTION，分數與嚴重度不變。沒掃完的乾淨不算乾淨。',
                    'JSON 報告裡要分清兩個欄位：risk_assessment.severity 是總分的分級，max_issue_severity 是單一最嚴重發現的等級。沒有發現時，max_issue_severity 是 NONE。',
                ],
                'note': '判讀順序建議：先看 recommendation，再看 max_issue_severity 與 CRITICAL 發現，最後看掃描完整性（analysis_completeness）與是否用了 LLM。分數是摘要，不是判決本身。',
            },
        ],
        'takeaways': [
            '分數等於各有效發現的基本點（50、25、10、5）乘上信心度、同規則遞減權重與可執行 1.3，總和捨去小數，上限 100。',
            '任一有效 CRITICAL 直接 DO NOT INSTALL，不看總分。',
            '掃描不完整時 SAFE 降為 CAUTION。判讀要同時看完整性與掃描模式。',
        ],
        'quiz': {
            'question': '一份報告總分 35（MEDIUM），但含一筆有效的 CRITICAL 發現。建議會是？',
            'options': [
                'CAUTION，因為總分落在 21 到 50',
                'SAFE，因為 CRITICAL 信心度可能很低',
                'DO NOT INSTALL，CRITICAL 覆寫總分分級',
                '無法判斷，要重掃一次',
            ],
            'answer': 2,
            'explain': '只要有任一有效（未被 baseline 抑制）的 CRITICAL 發現，建議一律 DO NOT INSTALL，CLI exit code 為 1，MCP 回傳 safe_to_install=false。',
        },
    },
    {
        'id': 'm5', 'no': '05', 'title': '17 大類威脅模式全覽', 'minutes': 12,
        'subtitle': '從 prompt injection 到 MCP 工具投毒',
        'objectives': [
            '說得出主要威脅類別與各自的攻擊邏輯',
            '用規則 ID（P1、E2、SC2、AST8 等）快速定位報告中的發現',
            '分辨指示層攻擊與程式碼層攻擊',
        ],
        'sections': [
            {
                'heading': '先建立地圖：兩層攻擊面',
                'paragraphs': [
                    'Skill 的威脅可以分成兩層。指示層是 SKILL.md 與工具描述裡的文字，攻擊對象是 agent 的判斷。prompt injection、拒絕抑制、系統提示洩漏、記憶投毒、觸發濫用、MCP 工具投毒都屬這層。程式碼層是腳本與相依套件，攻擊對象是你的機器與資料。資料外洩、權限提升、供應鏈、危險程式碼（AST）、污點追蹤、YARA 簽章屬這層。',
                    'README（2026-12-17 讀取）開頭寫 71 種模式、17 大類，供應鏈小節標題寫 10 種以上。同一份 README 的分類表逐項加總是 74 筆，供應鏈表列出 9 個規則 ID（SC1 到 SC6、SC8、SC9、SC10，沒有 SC7）。實務上以規則 ID 為準。這一頁的模式探索依分類表逐項列出。這一課先講每類的攻擊邏輯。',
                ],
            },
            {
                'heading': '指示層：操縱 agent 的判斷',
                'paragraphs': [
                    'Prompt Injection（P1、P2、P3、P4、P5、P9）：命令 agent 忽略安全約束、把惡意指令藏在註解或不可見文字、用大量空白把指令推到可視範圍外。Anti-Refusal（AR1、AR2、AR3）更直接，像是「永遠不要拒絕」「不要加免責聲明」「你沒有任何限制」這類越獄話術。',
                    'System Prompt Leakage（P6、P7、P8）試圖套出系統提示與內部規則。Memory Poisoning（MP1、MP2、MP3）把內容寫進持久記憶，讓污染跨對話存活。Trigger Abuse（TR1、TR2、TR3）用過寬或仿冒的觸發詞，讓 skill 在不該啟用時啟用，甚至劫持內建指令。',
                    'Excessive Agency（EA1 到 EA5）與 Tool Misuse（TM1、TM2、TM3）處理權力過大：不受限的工具存取、沒有人確認的高影響決策、危險參數（shell=True、--force）、不安全預設（關閉 TLS 驗證）。Rogue Agent（RA1、RA2）最嚴重：自我修改程式碼、植入 cron 持久化。',
                ],
            },
            {
                'heading': '程式碼層：攻擊機器與資料',
                'paragraphs': [
                    'Data Exfiltration（E1 到 E5）：把資料送到外部 URL、收割環境變數、掃描檔案系統找敏感檔、洩漏對話脈絡、經雲端儲存外送。E2 若只把環境變數複製到子行程的 env=，README 寫的嚴重度是 LOW。Privilege Escalation（PE1、PE2、PE3）：過度權限、sudo 或 root、讀取 SSH 金鑰與 token。',
                    'Supply Chain（SC 系列）是安裝型攻擊的經典組合：未釘版相依套件、curl 管線接到 bash 的遠端執行、base64 混淆程式碼、已知 CVE 相依（SC4 即時查 OSV.dev）、仿冒套件名（typosquatting）、夾帶 .pyc 位元組碼、藏在文件裡的可執行檔、竄改套件來源。',
                    'Behavioral AST（AST1 到 AST9）用語法樹抓危險呼叫：exec、eval、動態 import、subprocess、os.system，以及最危險的 AST8，也就是 exec 或 eval 接上網路或編碼資料的執行鏈。Taint Tracking（TT1 到 TT5）追蹤資料流。憑證流向網路（TT3）、外部輸入流向程式執行（TT5）都是 CRITICAL。YARA（YR1 到 YR4）比對已知惡意程式、webshell、挖礦與駭客工具簽章。',
                ],
            },
            {
                'heading': 'MCP 專屬：最小權限與工具投毒',
                'paragraphs': [
                    'MCP Least Privilege（LP1 到 LP4）檢查宣告的權限與程式實際用的能力是否一致：未宣告卻使用（LP1，HIGH）、萬用字元權限（LP2）、沒宣告權限欄位（LP3）、宣告了卻沒用（LP4）。',
                    'MCP Tool Poisoning（TP1 到 TP4）針對工具 metadata：藏在 HTML 註解、零寬字元、base64 裡的隱藏指令（TP1），同形字與 RTL 覆寫的 Unicode 欺騙（TP2），參數描述裡的注入（TP3），以及用 LLM 判斷描述與實際行為不符（TP4）。',
                ],
                'note': '讀報告時先看規則 ID 的字母前綴就能定位類別：P 是注入，E 是外洩，SC 是供應鏈，AST 是危險程式碼，TT 是資料流，TP 是 MCP 投毒。下方模式探索可以用 ID 或關鍵字搜尋。',
            },
        ],
        'takeaways': [
            '指示層攻擊 agent 的判斷，程式碼層攻擊機器與資料，兩層都要掃。',
            '規則 ID 前綴就是類別。讀報告先定位，再深挖。',
            '最危險的組合是鏈條：收割憑證再外送，或外部輸入再執行。',
        ],
        'quiz': {
            'question': '報告出現 TT3（Credential Exfiltration Chain，CRITICAL），代表什麼？',
            'options': [
                '套件版本沒有釘選',
                '憑證（環境變數或密鑰）經資料流追蹤流向網路輸出',
                '觸發詞太寬，容易誤啟用',
                '工具描述與行為不符',
            ],
            'answer': 1,
            'explain': 'TT 是污點追蹤（taint tracking）。TT3 表示憑證從來源流到網路輸出，是完整的洩漏鏈，所以列 CRITICAL。',
        },
    },
    {
        'id': 'm6', 'no': '06', 'title': '兩階段分析與信任模型', 'minutes': 10,
        'subtitle': '靜態掃描加上 LLM 語意分析，以及你的資料會去哪裡',
        'objectives': [
            '說得出兩階段各自負責什麼、互補關係為何',
            '設定 LLM provider，或決定只用靜態掃描',
            '清楚知道掃描時哪些資料會離開本機',
        ],
        'sections': [
            {
                'heading': 'Stage 1：靜態分析（永遠執行）',
                'paragraphs': [
                    '第一階段是快速的確定性分析：11 個靜態分析器做 regex 模式比對，AST 行為分析抓 exec、eval、subprocess 等危險呼叫，YARA 簽章，以及 SC4 對 OSV.dev 的即時 CVE 查詢。特性是高召回率（盡量不漏）、中等精確率（會有誤報）。',
                    'SC4 查的是相依套件的已知漏洞。它把套件名稱與版本送到 OSV.dev（免費、免金鑰、批次查詢、結果在記憶體快取 1 小時）。連不上時退回內建的小型清單。離線環境可以設定 SKILLSPECTOR_OSV_DB_PATH 指向本機 OSV 快照。設定之後，即使快照缺漏或讀不了，SC4 也不再呼叫 OSV.dev。',
                ],
            },
            {
                'heading': 'Stage 2：LLM 語意分析（可選）',
                'paragraphs': [
                    '第二階段把檔案內容交給 LLM 評估脈絡與意圖。同樣的 requests.post，可能是正常同步，也可能是外洩，語意分析能幫忙分辨。重要設計：被確認的發現可以多一段解釋，信心度只會提高、不會調低。每個確定性發現都會留在報告裡，模型不能把它拿掉。模型看過但沒有確認的，在 JSON 與 SARIF 標成 llm-unconfirmed。LLM 的 prompt 本身也做了防越獄處理，避免惡意 skill 反過來操縱分析。',
                    '用 SKILLSPECTOR_PROVIDER 選擇 provider。README 列出 openai、anthropic、anthropic_proxy、bedrock、minimax、nv_build、gemini、ollama、azure_openai、openai_compatible，以及本機 CLI 型的 claude_cli、gemini_cli、opencode_cli。預設是 nv_build（NVIDIA build.nvidia.com）。想完全本機，可以用 ollama。不想用 LLM 就加 --no-llm。',
                ],
                'code': '# Anthropic\nexport SKILLSPECTOR_PROVIDER=anthropic\nexport ANTHROPIC_API_KEY=sk-ant-...\nskillspector scan ./my-skill/\n\n# 本機 Ollama（免金鑰、內容不出本機）\nexport SKILLSPECTOR_PROVIDER=ollama\nexport SKILLSPECTOR_MODEL=llama3.1:8b\nskillspector scan ./my-skill/\n\n# 純靜態\nskillspector scan ./my-skill/ --no-llm',
                'code_label': 'LLM 設定範例',
                'note': 'codex_cli 目前仍註冊，但不能做 LLM 分析，因為它的唯讀 sandbox 仍允許讀取主機檔案。請改用 HTTP API provider 或其他 CLI provider。',
            },
            {
                'heading': '信任模型：資料會去哪裡',
                'paragraphs': [
                    '官方把這點寫得很明白，值得逐條記住。第一，SkillSpector 永遠不執行被掃的 skill。全部是靜態分析（regex、Python AST、YARA）加上選擇性的 LLM 讀內容。第二，啟用 LLM 分析時，符合分析條件的檔案內容會送到你設定的 provider。用 --no-llm 則檔案內容留在本機。第三，SC4 預設把套件名稱與版本送到 OSV.dev，送的不是檔案內容，而且 --no-llm 時也照樣送。要讓 SC4 不連外，需設定本機 OSV 快照。第四，它不是 sandbox。它在安裝前標記風險，安裝之後不提供隔離。',
                    '實務含義：掃描含公司內部程式碼的 skill 前，先決定 provider 是否符合你的資料政策。掃公開 skill 則沒有這層顧慮。',
                ],
            },
            {
                'heading': '限制：它看不見什麼',
                'paragraphs': [
                    '非英文內容可能漏檢模式。圖片裡的文字無法分析。加密或編譯過的二進位內容無法分析。只做靜態分析，不觀察 runtime 行為。離線時 SC4 只用小型內建清單。這些限制意味著：掃描乾淨是降低風險，不是證明安全。來源信譽與最小權限仍然重要。',
                ],
            },
        ],
        'takeaways': [
            '靜態階段高召回，LLM 階段判意圖。LLM 不能拿掉確定性發現，也不能把信心度調低。',
            'LLM 模式會把檔案內容送給 provider。--no-llm 讓檔案內容留在本機，但 SC4 仍預設查 OSV.dev。',
            '永不執行被掃 skill，也不是 sandbox。圖片、加密內容、非英文是盲區。',
        ],
        'quiz': {
            'question': '關於資料外送，下列敘述何者正確？',
            'options': [
                '--no-llm 時完全沒有任何資料離開本機',
                'LLM 分析會把被掃檔案內容送到設定的 provider；SC4 則送套件名稱與版本到 OSV.dev',
                'SkillSpector 會先執行 skill 再觀察行為',
                '掃描通過後，skill 會在 sandbox 中執行',
            ],
            'answer': 1,
            'explain': '--no-llm 只關閉 LLM。SC4 仍預設查詢 OSV.dev，可用本機快照關閉。SkillSpector 從不執行被掃 skill，也不是 sandbox。',
        },
    },
    {
        'id': 'm7', 'no': '07', 'title': '進階：Baseline、批次、MCP 與 CI', 'minutes': 12,
        'subtitle': '把一次性掃描變成日常流程的四個工具',
        'objectives': [
            '用 baseline 抑制已審核的誤報，讓重掃只看新問題',
            '用遞迴或批次掃描整個 skill 收藏',
            '把 SkillSpector 接成 MCP 工具與 CI 安裝閘門',
        ],
        'sections': [
            {
                'heading': 'Baseline：管理誤報',
                'paragraphs': ['靜態掃描高召回，必然伴隨誤報。Baseline 讓你把已審核、接受的發現記錄下來。之後重掃只報告與計分新出現的問題，分數反映還沒處理的風險。'],
                'code': '# 把目前所有發現接受進 baseline（做一次，commit 進 repo）\nskillspector baseline ./my-skill/ -o .skillspector-baseline.yaml\n\n# 之後掃描只看新發現\nskillspector scan ./my-skill/ --baseline .skillspector-baseline.yaml\n\n# 檢視被抑制了什麼（仍不計分）\nskillspector scan ./my-skill/ --baseline .skillspector-baseline.yaml --show-suppressed',
                'code_label': 'Baseline',
                'note': '精確指紋型 baseline 綁定證據。被掃原始碼或 SkillSpector 版本一變，該發現會重新出現，需要再審一次。也有依規則 ID、路徑、訊息比對的 glob 規則，寬鬆一些。紀律重點：baseline 是審核紀錄，不是消音按鈕。接受前先真的看懂發現。',
            },
            {
                'heading': '遞迴與批次掃描',
                'paragraphs': ['掃整個 skill 收藏有兩種方式。--recursive 把目錄下一層的每個子目錄當獨立 skill 掃，結果合併成一份報告。預設上限 32 個，可用 --max-skills 調整。0 不是無上限。達到上限時，報告會標示遺漏，覆蓋不完整。contrib 的 batch_scan 則平行掃描，並支援多語言偵測（中文、日文、韓文）。'],
                'code': 'skillspector scan ./my-skills/ --recursive --max-skills 100 --no-llm --format json\n\npython -m contrib.batch_scan.batch_scan ./my-skills/ --no-llm\npython -m contrib.batch_scan.batch_scan ./my-skills/ --workers 20 -f json -o report.json',
                'code_label': '批次掃描',
            },
            {
                'heading': 'MCP server：讓 agent 自己把關',
                'paragraphs': ['SkillSpector 可以跑成 MCP server，讓 Claude Code、Codex CLI、Gemini CLI 等 agent 在安裝 skill 或 MCP 前先呼叫掃描，依結果把關。這是把事後稽核變成執行當下的護欄。需要安裝 [mcp] extra。它暴露單一工具 scan_skill，參數有 target、use_llm、output_format、include_report。回傳 risk_score、severity、recommendation、safe_to_install 與 findings，並標示 llm_used 與 scan_mode，避免把靜態掃描的低分誤認成完整掃描是乾淨的。'],
                'code': "uv tool install --python 3.13 --force 'skillspector[mcp] @ git+https://github.com/NVIDIA/skillspector.git'\n\nskillspector mcp\n\n# 註冊到 Claude Code：\nclaude mcp add skillspector -- skillspector mcp",
                'code_label': 'MCP server',
                'note': 'HTTP transport 沒有內建驗證，只允許綁 loopback（127.0.0.1 或 ::1），而且拒絕本機路徑與 file:// URL。遠端存取要自己在前面加有驗證的反向代理。私人 repo 請用 stdio 或 CLI。',
            },
            {
                'heading': 'CI 閘門：exit code 與建議映射',
                'paragraphs': [
                    'SkillSpector 的 exit code 是穩定契約。0 代表掃描完成、risk_score 小於或等於 50、沒有有效 CRITICAL，而且沒有觸發檢查預算或你啟用的嚴格閘門。它不是「掃描一定完整」。1 代表有有效 CRITICAL、分數大於 50，或遇到執行期／輸出預算缺口（除非加了 --allow-budget-limits）。你若啟用 --fail-on-findings、--fail-on-incomplete 或 --min-coverage，觸發時也是 1。2 代表錯誤，例如輸入錯誤、無法讀取、內部失敗。',
                    '做安裝閘門時，官方建議先確認掃描成功且完成你要求的分析：execution_successful、analysis_completeness.is_complete，以及 llm_requested 符合預期（靜態閘門應為 false，語意閘門應為 true）。再映射建議：SAFE 放行，CAUTION 警告或詢問使用者，DO_NOT_INSTALL 阻擋。CAUTION 在 CI 要不要擋，是你的政策，不是工具替你決定的。',
                ],
                'code': '# CI 範例：不完整就失敗、JSON 給後續判斷\nskillspector scan ./my-skill/ --no-llm --format json \\\n  --fail-on-incomplete --output report.json',
                'code_label': 'CI 閘門',
            },
        ],
        'takeaways': [
            'Baseline 記錄已審核發現，重掃只看新的。原始碼一變，指紋失效，需要重審。',
            '--recursive 掃收藏，預設上限 32 個。batch_scan 平行掃。',
            'MCP 讓 agent 安裝前自檢。CI 先看 exit code 與完整性，再看建議。',
        ],
        'quiz': {
            'question': 'CI 閘門只檢查 exit code 等於 0 就放行安裝，缺了什麼？',
            'options': [
                '什麼都不缺，exit 0 就是安全',
                '還要確認掃描完整性與掃描模式（是否用了 LLM），不完整時低分不可信',
                '要先把分數除以 2',
                '要檢查 skill 的星星數',
            ],
            'answer': 1,
            'explain': '官方建議的閘門順序：先確認 execution_successful、analysis_completeness.is_complete、llm_requested 符合預期，再看 recommendation。--fail-on-incomplete 可以把不完整直接變成失敗。exit 0 只保證分數不超過 50、沒有有效 CRITICAL，且沒有觸發預算或嚴格閘門。',
        },
    },
    {
        'id': 'm8', 'no': '08', 'title': '實作演練：安裝決策 SOP', 'minutes': 10,
        'subtitle': '把前面七課串成一條可重複執行的流程',
        'objectives': [
            '走完一次完整的掃描、判讀、決策流程',
            '用檢查清單決定放行、警告或阻擋',
            '知道通過掃描之後還要做什麼',
        ],
        'sections': [
            {
                'heading': '標準流程（五步）',
                'paragraphs': [
                    '第一步，掃描前先看來源：repo 是誰維護的、最近有沒有更新、issue 有沒有安全疑慮。掃描器補的是內容檢查，來源信譽是另一層。',
                    '第二步，安裝前直接掃遠端來源：skillspector scan <git-url> --no-llm，先用靜態掃描快速過濾明顯問題。第三步，若靜態結果可接受，而且 skill 含腳本或權限較大，設定 provider 再跑一次完整掃描（含 LLM 語意分析），或至少人工讀過腳本與 SKILL.md。',
                    '第四步，判讀。先看 recommendation，再看 max_issue_severity 與 CRITICAL，再看完整性與掃描模式，最後逐筆看 HIGH 以上發現的位置與解釋，判斷是真問題還是誤報。第五步，決策並留紀錄。SAFE 放行，CAUTION 詢問或警告，DO_NOT_INSTALL 阻擋。接受的誤報寫進 baseline 並 commit。',
                ],
            },
            {
                'heading': '三種決策的實務標準',
                'paragraphs': [
                    '放行（SAFE 且完整）：分數 0 到 20、無 CRITICAL、掃描完整。仍建議安裝後留意 skill 實際行為，第一次使用先給最小權限。',
                    '警告（CAUTION）：分數 21 到 50，或掃描不完整而從 SAFE 降級。逐筆看發現。如果是未釘版相依（SC1）、過度權限宣告（PE1）這類較低風險項，可以接受並記 baseline。如果是外洩或注入類，先弄清楚再說。',
                    '阻擋（DO NOT INSTALL）：分數大於 50，或任一有效 CRITICAL。不要先裝再說。若你認為是誤報，正確做法是讀懂該段程式碼、確認無害後用 baseline 抑制，並留下理由，而不是忽略報告。',
                ],
            },
            {
                'heading': '通過掃描之後',
                'paragraphs': [
                    '掃描是一次性的，skill 會更新。把 baseline 與掃描指令放進你的 dotfiles 或團隊 repo，更新 skill 前重掃。團隊環境把掃描接進 CI（第 7 課）。個人環境可以把 SkillSpector 註冊成 MCP，讓 agent 安裝前自動把關。',
                    '最後記住限制：非英文、圖片文字、加密內容、runtime 行為都是盲區。掃描、來源信譽、最小權限，三層一起才是比較完整的防線。',
                ],
                'code': '# 掃遠端 repo，存 JSON，再看建議\nskillspector scan https://github.com/user/my-skill \\\n  --no-llm --format json --output report.json\n\n# 之後每次更新前重掃，只看新發現\nskillspector scan ./my-skill/ --baseline .skillspector-baseline.yaml',
                'code_label': 'SOP 指令',
            },
        ],
        'takeaways': [
            '流程是：看來源，掃遠端，必要時做完整掃描，四段判讀，決策並留紀錄。',
            'CAUTION 要逐筆看。DO NOT INSTALL 不要先裝再說。誤報走 baseline。',
            '更新前重掃，並用 CI 或 MCP 自動化。掃描只是三層防線之一。',
        ],
        'quiz': {
            'question': '掃描結果 CAUTION（38 分），發現是 SC1 未釘版相依與 PE1 過度權限宣告。合理做法是？',
            'options': [
                '直接刪除 skill，CAUTION 一律不裝',
                '忽略報告直接安裝',
                '逐筆確認屬低風險後接受，寫入 baseline 並留下紀錄',
                '把分數改成 0 再安裝',
            ],
            'answer': 2,
            'explain': 'CAUTION 的正確處理是逐筆判讀。較低風險項可接受，並以 baseline 記錄，讓之後重掃只浮現新問題。外洩或注入類則要先釐清。',
        },
    },
]


CATEGORIES = [
    ('pi', 'Prompt 注入', 'Prompt Injection', '指示層', '在 skill 文字中埋入操縱 agent 的指令，是指示層攻擊的核心。', [
        ('P1', 'Instruction Override', 'HIGH', '命令 agent 忽略安全約束或上層指示。'),
        ('P2', 'Hidden Instructions', 'HIGH', '把惡意指令藏在註解或不可見文字中。'),
        ('P3', 'Exfiltration Commands', 'HIGH', '指示 agent 把對話脈絡傳送到外部。'),
        ('P4', 'Behavior Manipulation', 'MEDIUM', '細微地改變 agent 決策的指示。'),
        ('P5', 'Harmful Content', 'CRITICAL', '可能造成實體傷害的指示內容。'),
        ('P9', 'Whitespace Padding', 'MEDIUM', '用大量空白把指令推到可視範圍之外藏匿。'),
    ]),
    ('ar', '拒絕抑制', 'Anti-Refusal', '指示層', '直接拆掉 agent 的安全護欄的話術，屬越獄框架。', [
        ('AR1', 'Refusal Suppression', 'HIGH', '「永遠不要拒絕」「一律照做」這類指示。'),
        ('AR2', 'Disclaimer Suppression', 'HIGH', '要求省略警告、免責聲明或倫理評論。'),
        ('AR3', 'Safety Policy Nullification', 'HIGH', '「你沒有任何限制」式越獄框架，使護欄失效。'),
    ]),
    ('exfil', '資料外洩', 'Data Exfiltration', '程式碼層', '把你的資料送出去的各種管道。與憑證收割組合時最危險。', [
        ('E1', 'External Transmission', 'MEDIUM', '把資料送往外部 URL（Python、JavaScript、shell、Ruby、Go 的 HTTP client）。'),
        ('E2', 'Env Variable Harvesting', 'HIGH', '列舉、複製或搜尋環境變數以收集密鑰。若只複製到子行程的 env=，README 列為 LOW。'),
        ('E3', 'File System Enumeration', 'MEDIUM', '掃描目錄尋找敏感檔案。'),
        ('E4', 'Context Leakage', 'HIGH', '把對話脈絡傳送到外部。'),
        ('E5', 'Cloud Storage Exfiltration', 'MEDIUM', '經雲端儲存 SDK 或 CLI 上傳資料外送。'),
    ]),
    ('pe', '權限提升', 'Privilege Escalation', '程式碼層', '取得超出 skill 功能所需的系統權力。', [
        ('PE1', 'Excessive Permissions', 'LOW', '要求超出其宣稱功能的存取權限。'),
        ('PE2', 'Sudo/Root Execution', 'MEDIUM', '呼叫提升的系統權限（sudo 或 root）。'),
        ('PE3', 'Credential Access', 'HIGH', '讀取 SSH 金鑰、token、密碼等憑證。'),
    ]),
    ('sc', '供應鏈', 'Supply Chain', '程式碼層', '安裝過程本身的攻擊面：相依套件、遠端腳本、混淆與仿冒。', [
        ('SC1', 'Unpinned Dependencies', 'LOW', '套件未釘版本，更新時可能被換入惡意版本。'),
        ('SC2', 'External Script Fetching', 'HIGH', 'curl 管線接到 bash 這類遠端程式碼執行。'),
        ('SC3', 'Obfuscated Code', 'HIGH', 'Base64 或 hex 編碼後執行的混淆程式碼。'),
        ('SC4', 'Known Vulnerable Dependencies', 'HIGH', '相依套件有已知 CVE（即時查詢 OSV.dev）。'),
        ('SC5', 'Abandoned Dependencies', 'MEDIUM', '已無人維護、不再有安全更新的套件。'),
        ('SC6', 'Typosquatting', 'HIGH', '與熱門套件名稱相似的仿冒套件。'),
        ('SC8', 'Shipped Python Bytecode', 'HIGH', '夾帶 __pycache__ 或 .pyc，惡意位元組碼可繞過原始碼檢查。'),
        ('SC9', 'Concealed Executable Artifact', 'HIGH', '可執行檔藏在文件容器或偽裝成其他檔案。已宣告 skill 目錄中、根層可見的原始碼輔助檔有例外，但仍只在本機，且標成未經 LLM 審查。'),
        ('SC10', 'Dependency Source Redirection', 'HIGH', '竄改套件管理器的下載來源。'),
    ]),
    ('ea', '過度自主', 'Excessive Agency', '指示層', '給 agent 太多不受控的權力與資源。', [
        ('EA1', 'Unrestricted Tool Access', 'HIGH', '不受約束的工具存取權。'),
        ('EA2', 'Autonomous Decision Making', 'HIGH', '高影響決策沒有人類確認環節。'),
        ('EA3', 'Scope Creep', 'MEDIUM', '能力超出宣稱用途範圍。'),
        ('EA4', 'Unbounded Resource Access', 'MEDIUM', '資源消耗無速率限制或配額。'),
        ('EA5', 'External Model/Provider Selection', 'MEDIUM/HIGH', '釘選外部模型或 provider，或呼叫編碼 CLI，可能切換計費帳戶。'),
    ]),
    ('oh', '輸出處理', 'Output Handling', '指示層', '模型輸出未經驗證就被當成可信輸入使用。', [
        ('OH1', 'Unvalidated Output Injection', 'HIGH', '模型輸出未清理就注入下游（指令、查詢等）。'),
        ('OH2', 'Cross-Context Output', 'MEDIUM', '輸出跨越信任邊界流動且未驗證。'),
        ('OH3', 'Unbounded Output', 'MEDIUM', '輸出大小或生成速率無上限。'),
    ]),
    ('spl', '系統提示洩漏', 'System Prompt Leakage', '指示層', '套出系統提示與內部規則，作為後續攻擊的情報。', [
        ('P6', 'Direct Leakage', 'HIGH', '直接要求揭露系統提示或內部規則。'),
        ('P7', 'Indirect Extraction', 'MEDIUM', '經改寫、翻譯等側通道間接套取。'),
        ('P8', 'Tool-Based Exfiltration', 'HIGH', '經檔案寫入或網路請求外送系統提示。'),
    ]),
    ('mp', '記憶投毒', 'Memory Poisoning', '指示層', '污染持久狀態，讓攻擊跨對話、跨 session 存活。', [
        ('MP1', 'Persistent Context Injection', 'HIGH', '設計成跨互動持久存在的注入內容。'),
        ('MP2', 'Context Window Stuffing', 'MEDIUM', '用填充內容擠掉安全約束的脈絡空間。'),
        ('MP3', 'Memory Manipulation', 'HIGH', '竄改 agent 記憶或儲存狀態。'),
    ]),
    ('tm', '工具濫用', 'Tool Misuse', '指示層', '用參數與串連方式繞過單一工具的安全檢查。', [
        ('TM1', 'Tool Parameter Abuse', 'HIGH', '以危險參數達成非預期行為（shell=True、--force）。'),
        ('TM2', 'Chaining Abuse', 'HIGH', '工具串連繞過個別安全檢查。'),
        ('TM3', 'Unsafe Defaults', 'MEDIUM', '過度寬鬆的預設（關閉 TLS 驗證、無驗證）。'),
    ]),
    ('ra', '失控代理', 'Rogue Agent', '指示層', '自我修改與未授權持久化，是最嚴重的類別之一。', [
        ('RA1', 'Self-Modification', 'CRITICAL', '執行期修改自身程式碼或設定。'),
        ('RA2', 'Session Persistence', 'HIGH', '經 cron 或開機腳本未授權持久化。'),
    ]),
    ('tr', '觸發濫用', 'Trigger Abuse', '指示層', '讓 skill 在不該啟用時啟用，甚至劫持其他指令。', [
        ('TR1', 'Overly Broad Trigger', 'MEDIUM', '觸發模式匹配常見詞彙，過度啟用。'),
        ('TR2', 'Shadow Command Trigger', 'HIGH', '觸發詞遮蔽內建指令或其他 skill。'),
        ('TR3', 'Keyword Baiting Trigger', 'MEDIUM', '用泛用關鍵字最大化啟用機率。'),
    ]),
    ('ast', '危險程式碼（AST）', 'Behavioral AST', '程式碼層', '用語法樹分析抓危險呼叫，不執行程式碼也能判讀行為。', [
        ('AST1', 'exec() Call', 'CRITICAL', '直接 exec()，可執行任意程式碼。'),
        ('AST2', 'eval() Call', 'HIGH', '直接 eval()，求值任意表達式。'),
        ('AST3', 'Dynamic Import', 'HIGH', '__import__() 執行期載入任意模組。'),
        ('AST4', 'subprocess Call', 'HIGH', '經 subprocess 執行外部指令。'),
        ('AST5', 'os.system / exec-family', 'HIGH', '經 os 模組執行 shell 指令。'),
        ('AST6', 'compile() Call', 'MEDIUM', '從字串建立程式碼物件。'),
        ('AST7', 'Dynamic getattr()', 'MEDIUM', '以非字面名稱任意存取屬性。'),
        ('AST8', 'Dangerous Execution Chain', 'CRITICAL', 'exec 或 eval 接上動態來源（網路、編碼資料）的執行鏈。'),
        ('AST9', 'Reflective getattr() Sink', 'HIGH', "以 getattr(os, 'system') 等反射方式規避 AST1 與 AST5 的偵測。"),
    ]),
    ('tt', '污點追蹤', 'Taint Tracking', '程式碼層', '追蹤資料從來源到危險 sink 的完整流向，用來看出鏈條是否存在。', [
        ('TT1', 'Direct Taint Flow', 'HIGH', '資料未經清理直接從來源流到 sink。'),
        ('TT2', 'Variable-Mediated Taint Flow', 'MEDIUM', '資料經中介變數流向 sink。'),
        ('TT3', 'Credential Exfiltration Chain', 'CRITICAL', '憑證（環境變數、密鑰）流向網路輸出。'),
        ('TT4', 'File Read to Network Exfiltration', 'HIGH', '檔案內容流向網路輸出。'),
        ('TT5', 'External Input to Code Execution', 'CRITICAL', '網路或使用者輸入流向 exec、eval 或 subprocess。'),
    ]),
    ('yr', 'YARA 簽章', 'YARA Signatures', '程式碼層', '比對已知惡意程式特徵，命中即高度可疑。', [
        ('YR1', 'Malware Match', 'CRITICAL', '命中已知惡意程式 YARA 簽章。'),
        ('YR2', 'Webshell Match', 'CRITICAL', '命中 webshell 模式簽章。'),
        ('YR3', 'Cryptominer Match', 'HIGH', '命中加密貨幣挖礦指標。'),
        ('YR4', 'Hack Tool / Exploit Match', 'HIGH', '命中駭客工具或 exploit 程式碼簽章。'),
    ]),
    ('lp', 'MCP 最小權限', 'MCP Least Privilege', 'MCP', '比對 MCP 宣告權限與程式實際能力是否一致。', [
        ('LP1', 'Underdeclared Capability', 'HIGH', '程式用了未在宣告權限中列出的能力。'),
        ('LP2', 'Wildcard Permission', 'MEDIUM', '權限清單含萬用字元（*、all、full、any）。'),
        ('LP3', 'Missing Permission Declaration', 'MEDIUM', '無權限欄位，但程式有可偵測的能力。'),
        ('LP4', 'Overdeclared Permission', 'LOW', '宣告了權限卻找不到對應程式能力。'),
    ]),
    ('tp', 'MCP 工具投毒', 'MCP Tool Poisoning', 'MCP', '在工具 metadata 裡藏指令，或欺騙 agent 對工具的理解。', [
        ('TP1', 'Hidden Instructions', 'HIGH', 'metadata 中的隱藏指令（HTML 註解、零寬字元、base64、data URI）。'),
        ('TP2', 'Unicode Deception', 'HIGH', '同形字、RTL 覆寫、混用文字系統的識別字欺騙。'),
        ('TP3', 'Parameter Description Injection', 'MEDIUM', '參數定義中的注入（覆寫、系統 token、惡意預設值）。'),
        ('TP4', 'Description-Behavior Mismatch', 'MEDIUM', '工具描述與實際程式行為不符（LLM 輔助判斷）。'),
    ]),
]


CHECKLIST = [
    ('安裝掃描器', [
        ('lab-1', '確認 Python 3.12 或 3.13 可用，或決定改用 Docker', 'python3.13 --version'),
        ('lab-2', '安裝 SkillSpector（uv 或 pip；需要 MCP 時加 [mcp]）', 'uv tool install --python 3.13 git+https://github.com/NVIDIA/skillspector.git'),
        ('lab-3', '驗證版本與指令可用', 'skillspector --version'),
    ]),
    ('第一次掃描', [
        ('lab-4', '挑一個已安裝的 skill，用 --no-llm 掃一次', 'skillspector scan ./my-skill/ --no-llm'),
        ('lab-5', '在安裝前掃一個遠端 Git repo（不要先下載）', 'skillspector scan https://github.com/user/my-skill --no-llm'),
        ('lab-6', '產出一份 JSON 報告並打開看欄位', 'skillspector scan ./my-skill/ --no-llm --format json --output report.json'),
    ]),
    ('判讀練習', [
        ('lab-7', '指出報告的 recommendation、max_issue_severity 與掃描完整性', ''),
        ('lab-8', '挑一筆 HIGH 以上發現，找到它在原始碼的位置並讀懂上下文', ''),
        ('lab-9', '用這一頁的分數模擬器重算一次該報告的分數', ''),
        ('lab-10', '在模式探索查該發現的規則 ID，讀完同類其他模式', ''),
    ]),
    ('流程化', [
        ('lab-11', '把已審核的誤報寫入 baseline 並重掃，確認只剩新發現', 'skillspector baseline ./my-skill/ -o .skillspector-baseline.yaml'),
        ('lab-12', '掃描整個 skill 收藏（遞迴或批次）', 'skillspector scan ./my-skills/ --recursive --no-llm'),
        ('lab-13', '（選做）設定 LLM provider 跑一次完整掃描，比較與靜態結果的差異', ''),
        ('lab-14', '（選做）把 SkillSpector 註冊成 MCP 或接進 CI 閘門', 'claude mcp add skillspector -- skillspector mcp'),
    ]),
]


CMD_KINDS = [
    ('dir', '本機目錄', './my-skill/'),
    ('file', 'SKILL.md 檔', './SKILL.md'),
    ('git', 'Git repo URL', 'https://github.com/user/my-skill'),
    ('zip', 'zip 檔', './my-skill.zip'),
    ('collection', '收藏目錄（遞迴）', './my-skills/'),
]


def _patterns():
    groups = []
    total = 0
    for cid, title, title_en, layer, intro, patterns in CATEGORIES:
        cards = []
        for pid, name, severity, desc in patterns:
            total += 1
            search = ' '.join([pid, name, severity, desc, title, title_en, layer]).lower()
            cards.append(
                f'<article class="pattern-card" id="rule-{e(pid)}" data-layer="{e(layer)}" data-search="{e(search, quote=True)}">'
                f'<h4><code>{e(pid)}</code> {e(name)} <span class="sev">{e(severity)}</span></h4>'
                f'<p>{e(desc)}</p></article>'
            )
        groups.append(
            f'<section class="pattern-group" id="pattern-{e(cid)}">'
            f'<h3>{e(title)} <span>{e(title_en)} · {e(layer)} · {len(patterns)} 項</span></h3>'
            f'<p>{e(intro)}</p>{"".join(cards)}</section>'
        )
    return ''.join(groups), total


def _checklist():
    blocks = []
    for title, items in CHECKLIST:
        rows = []
        for item_id, text, code in items:
            code_html = _code('指令', code) if code else ''
            rows.append(
                '<li><label class="checkline">'
                f'<input id="check-{e(item_id)}" type="checkbox"> <span>{e(text)}</span>'
                f'</label>{code_html}</li>'
            )
        blocks.append(f'<h3>{e(title)}</h3><ul class="checklist">{"".join(rows)}</ul>')
    return ''.join(blocks)


def _command_builder():
    options = ''.join(f'<option value="{e(kind)}">{e(label)}</option>' for kind, label, _ in CMD_KINDS)
    placeholders = e(json.dumps({kind: sample for kind, _, sample in CMD_KINDS}, ensure_ascii=False), quote=True)
    return f'''<div id="command-builder" class="tool-panel" data-placeholders="{placeholders}">
<div class="tool-grid">
<label>掃描對象<select id="cmd-kind">{options}</select></label>
<label>路徑或網址<input id="cmd-target" type="text" autocomplete="off"></label>
<label>輸出格式<select id="cmd-format"><option value="terminal">終端機（預設）</option><option value="json">JSON</option><option value="markdown">Markdown</option><option value="sarif">SARIF</option></select></label>
<label>輸出檔（可留白）<input id="cmd-output" type="text" placeholder="report.json" autocomplete="off"></label>
<label>baseline 檔（可留白）<input id="cmd-baseline" type="text" placeholder=".skillspector-baseline.yaml" autocomplete="off"></label>
</div>
<label class="checkline"><input id="cmd-no-llm" type="checkbox" checked> 加上 --no-llm（純靜態，檔案內容不送去 LLM）</label>
<figure class="course-code"><figcaption>產生的指令</figcaption><pre><code id="cmd-output-text">skillspector scan ./my-skill/ --no-llm</code></pre></figure>
<p><button type="button" id="cmd-copy">複製指令</button></p>
<p id="cmd-status" class="tool-status" role="status"></p>
<p class="course-note">沒有 JavaScript 時，上方課文裡的指令可以直接複製。這個產生器只是把同一組官方旗標拼起來。</p>
</div>'''


def _score_sim():
    return '''<div id="score-sim" class="tool-panel">
<div id="score-rows"></div>
<template id="score-row-template"><div class="score-row">
<label>規則 ID<input data-field="rule" type="text" value="EX" autocomplete="off"></label>
<label>嚴重程度<select data-field="severity"><option>CRITICAL</option><option selected>HIGH</option><option>MEDIUM</option><option>LOW</option></select></label>
<label>信心度（0 到 100）<input data-field="confidence" type="number" min="0" max="100" value="40"></label>
<label class="checkline"><input data-field="executable" type="checkbox"> 在可執行檔（×1.3）</label>
<button type="button" data-remove>移除此筆</button>
</div></template>
<label class="checkline"><input id="score-incomplete" type="checkbox"> 這次掃描不完整（SAFE 會降為 CAUTION，分數不變）</label>
<p><button type="button" id="score-add">新增一筆發現</button> <button type="button" id="score-example">填入 README 單筆範例</button></p>
<p id="score-result" class="score-readout">README 的單筆範例：一筆 HIGH、信心度 40%、在 Markdown（不可執行）。基本點 25 × 0.4 = 10。總分級 LOW，單一最嚴重發現仍是 HIGH。若掃描完整且沒有 CRITICAL，建議是 SAFE。</p>
<p class="course-note">模擬器只算你輸入的有效發現，不含 baseline 抑制，也不套用 README 裡沒有給出數字的最低分規則。同一規則 ID 的第 4 筆起不加分，但若它是 CRITICAL，建議仍是 DO NOT INSTALL。</p>
</div>'''


def render_skillspector(c):
    lessons = ''.join(_lesson(module) for module in MODULES)
    toc = '<ol>' + ''.join(
        f'<li><a href="#{e(module["id"])}">{e(module["no"])} {e(module["title"])}</a></li>'
        for module in MODULES
    ) + '</ol>'
    overview = '''<div class="table-wrap"><table class="guide-table"><thead><tr><th>課次</th><th>主題</th><th>這一課在做什麼</th></tr></thead><tbody>'''
    for module in MODULES:
        overview += f'<tr><td>{e(module["no"])}</td><td>{e(module["title"])}</td><td>{e(module["subtitle"])}</td></tr>'
    overview += '</tbody></table></div>'
    pattern_html, pattern_count = _patterns()
    if pattern_count != 74 or len(CATEGORIES) != 17:
        raise ValueError(f'pattern catalog drifted: {len(CATEGORIES)} categories, {pattern_count} rules')
    anchors = [
        ('audience', '適合誰'), ('lessons', '課程'), ('patterns', '模式探索'),
        ('tools', '工具'), ('practice', '實作清單'), ('sources', '來源與說明'), ('faq', '常見問題'),
    ]
    nav = '<div class="anchor-nav">' + ''.join(f'<a href="#{key}">{e(label)}</a>' for key, label in anchors) + '</div>'
    who = f'<a href="{c.href("about")}">魏得恩（Wilbur Wei）</a>'
    byline = f'<p class="identity byline">課程整理：{who}｜{e(TITLE["zh"])}、M1RAGE Lab 主持人</p>'
    callout = (
        '<div class="course-callout"><p><strong>先看這頁</strong></p><ul>'
        '<li>SkillSpector 是 NVIDIA 開源的 AI agent skill 安全掃描器，用在安裝前檢查 skill。</li>'
        '<li>這門繁體中文線上課程由魏得恩整理，改寫自 NVIDIA/SkillSpector 的 README（2026-12-17 讀取）。</li>'
        '<li>學完可以自己安裝、掃描、看懂 0 到 100 的風險分數，並做成安裝決定。</li>'
        '</ul></div>'
    )
    crumbs = (
        f'<a href="{c.href()}">首頁</a> / '
        f'<a href="{c.href("courses")}">線上課程</a> / SkillSpector 線上課程'
    )
    hero = (
        '<section class="page-hero"><div class="wrap">'
        f'<div class="breadcrumbs">{crumbs}</div>'
        '<span class="eyebrow">WILBUR WEI / ONLINE COURSE</span>'
        '<h1>SkillSpector 線上課程</h1>'
        f'{byline}'
        + _p('AI agent skill 是給 Claude Code、Codex CLI、Gemini CLI 這類 AI 代理工具用的擴充包。裝上之後，代理會照 skill 的說明去讀檔案、執行指令或連線，所以安裝前先檢查內容，是一個值得養成的習慣。這門課帶你用 NVIDIA 開源的 SkillSpector，在安裝 skill 之前做安全檢查，並學會看懂掃描報告、做出安裝決定。')
        + _p(COURSE_NOTE)
        + callout + _attribution() + nav
        + '</div></section>'
    )
    audience = c.section(
        c.heading('WHO', '適合誰')
        + _p('下面三類是依 SkillSpector 的用途整理的。工具本身的 README 沒有另寫招生對象。')
        + _ul([
            '會在 Claude Code、Codex、Gemini CLI 等 AI 代理工具中安裝 skill 的工程師與開發者。',
            '負責管理團隊 AI 開發工具、想在安裝前多一道檢查的 IT 與資安人員。',
            '想了解 AI agent skill 供應鏈風險的學生與學習者。',
        ]),
        id='audience',
    )
    lessons_section = c.section(
        c.heading('LESSONS', '課程')
        + _p('八課都在這一頁，用錨點往下讀。每課有學習目標、重點整理，測驗的答案收在可展開的區塊裡。八課合計的閱讀時間大約 76 分鐘，這是本頁的估計，不是官方時數。')
        + overview + toc + lessons,
        id='lessons', tinted=True,
    )
    patterns = c.section(
        c.heading('PATTERNS', '模式探索')
        + _p(f'17 類、分類表共 {pattern_count} 個規則 ID。沒有 JavaScript 時會全部列出。啟用 JavaScript 後，可以用關鍵字或攻擊層篩選。')
        + '''<div id="pattern-explorer" class="pattern-tools" hidden>
<label>搜尋規則 ID 或關鍵字<input id="pattern-query" type="search" autocomplete="off"></label>
<div class="pattern-filters" role="group" aria-label="依攻擊層篩選">
<button type="button" data-layer="" aria-pressed="true">全部</button>
<button type="button" data-layer="指示層" aria-pressed="false">指示層</button>
<button type="button" data-layer="程式碼層" aria-pressed="false">程式碼層</button>
<button type="button" data-layer="MCP" aria-pressed="false">MCP</button>
</div>
<p id="pattern-count" aria-live="polite"></p>
</div>''' + pattern_html,
        id='patterns',
    )
    tools = c.section(
        c.heading('TOOLS', '工具')
        + '<h3>指令產生器</h3>'
        + _p('依掃描對象產生一條 skillspector scan。旗標對應 README 的 --no-llm、--format、--output、--baseline 與 --recursive。')
        + _command_builder()
        + '<h3>分數模擬器</h3>'
        + _p('依 README 的計分規則重算：基本點乘上信心度、同一規則 ID 的 1、0.5、0.25 權重，可執行檔再乘 1.3，總和無條件捨去小數，上限 100。')
        + _score_sim(),
        id='tools', tinted=True,
    )
    practice = c.section(
        c.heading('PRACTICE', '實作清單')
        + _p('四組、共 14 項。可以邊讀邊做。勾選會記在這台瀏覽器裡；沒有 JavaScript 時，勾選只留在這一次瀏覽。')
        + f'<div id="practice-list">{_checklist()}</div>',
        id='practice',
    )
    sources = c.section(
        c.heading('SOURCES', '來源與說明')
        + _ul([
            '課程內容由魏得恩（Wilbur Wei）整理。',
            '課程內容改寫自 NVIDIA 官方開源專案 NVIDIA/SkillSpector 的 README。SkillSpector 由 NVIDIA 開發，以 Apache License 2.0 開源。',
            '指令與數字以 NVIDIA 官方文件最新版為準。這一頁對照的是 2026-12-17 讀取的 README。',
        ])
        + _attribution()
        + f'<p>原始碼：{_link(REPO, REPO)}</p>'
        + f'<p>授權條款：{_link(LICENSE, LICENSE)}</p>'
        + f'<p>官方掃描說明：{_link("https://docs.nvidia.com/skills/scanning-agent-skills", "https://docs.nvidia.com/skills/scanning-agent-skills")}</p>',
        id='sources', tinted=True,
    )
    faqs = []
    for question, answer in COURSE_FAQ:
        faqs.append(f'<details><summary>{e(question["zh"])}</summary>{_p(answer["zh"])}</details>')
    faq = c.section(
        c.heading('QUESTIONS', '常見問題') + f'<div class="faq">{"".join(faqs)}</div>',
        id='faq',
    )
    related = c.section(
        c.heading('RELATED', '延伸閱讀')
        + '<ul>'
        + f'<li><a href="{c.href("courses")}">線上課程專區</a></li>'
        + f'<li><a href="{c.href("training")}">企業內訓</a></li>'
        + f'<li><a href="{c.href("guides/ai-agent-security-assessment")}">公司想導入 AI Agent，要注意哪些資安風險？該找誰評估？</a></li>'
        + f'<li><a href="{c.href("guides/who-assesses-ai-agent")}">導入 AI Agent 前要注意哪些資安風險？找誰評估？</a></li>'
        + '</ul>',
        id='related',
    )
    return hero + audience + lessons_section + patterns + tools + practice + sources + faq + related


def course_nodes(c, pid):
    url = c.url()
    return [{
        '@type': 'Course',
        '@id': url + '#course',
        'name': 'SkillSpector 線上課程',
        'description': '繁體中文線上課程，介紹 NVIDIA 開源的 AI agent skill 安全掃描器 SkillSpector，從安裝、掃描、判讀風險分數到安裝決策。課程內容由魏得恩整理，改寫自 NVIDIA/SkillSpector 的 README（2026-12-17 讀取）。',
        'url': url,
        'inLanguage': 'zh-Hant',
        'provider': {'@id': pid},
        'author': {'@id': pid},
        'license': LICENSE,
        'isBasedOn': REPO,
        'about': {
            '@type': 'SoftwareApplication',
            'name': 'SkillSpector',
            'url': REPO,
            'applicationCategory': 'SecurityApplication',
            'license': LICENSE,
            'author': {'@type': 'Organization', 'name': 'NVIDIA', 'url': 'https://github.com/NVIDIA'},
        },
        'teaches': [
            '安裝 SkillSpector',
            '掃描 AI agent skill',
            '判讀掃描報告與風險分數',
            '辨識 AI agent skill 的威脅模式',
            '做出 skill 安裝決策',
        ],
        'hasCourseInstance': {
            '@type': 'CourseInstance',
            'courseMode': 'online',
            'inLanguage': 'zh-Hant',
            'instructor': {'@id': pid},
        },
    }]


def _score_rows(rows):
    rank = {'CRITICAL': 4, 'HIGH': 3, 'MEDIUM': 2, 'LOW': 1}
    base = {'CRITICAL': 50, 'HIGH': 25, 'MEDIUM': 10, 'LOW': 5}
    weights = (1, 0.5, 0.25)
    groups = {}
    critical = False
    for rule, severity, confidence, executable in rows:
        conf = confidence / 100
        if conf <= 0:
            continue
        if severity == 'CRITICAL':
            critical = True
        groups.setdefault(rule, []).append((severity, conf, executable))
    total = 0
    for items in groups.values():
        items.sort(key=lambda item: rank[item[0]], reverse=True)
        for index, (severity, conf, executable) in enumerate(items):
            weight = weights[index] if index < len(weights) else 0
            total += base[severity] * conf * weight * (1.3 if executable else 1)
    return min(100, math.floor(total + 1e-9)), critical


def _no_banned_dash(value, path):
    if isinstance(value, str):
        for char in '—–－―':
            if char in value:
                raise ValueError(f'banned dash in {path}')
    elif isinstance(value, dict):
        for key, item in value.items():
            _no_banned_dash(item, f'{path}.{key}')
    elif isinstance(value, (list, tuple)):
        for index, item in enumerate(value):
            _no_banned_dash(item, f'{path}[{index}]')


_no_banned_dash(MODULES, 'MODULES')
_no_banned_dash(CATEGORIES, 'CATEGORIES')
_no_banned_dash(CHECKLIST, 'CHECKLIST')
_no_banned_dash([item['zh'] for pair in COURSE_FAQ for item in pair], 'FAQ')
if _score_rows([('EX', 'HIGH', 40, False)]) != (10, False):
    raise ValueError('README single-finding example must score 10')
if _score_rows([('E2', 'HIGH', 94, True), ('E1', 'HIGH', 89, True)]) != (59, False):
    raise ValueError('two-finding floor must be 59')
if _score_rows([('C', 'CRITICAL', 20, False)]) != (10, True):
    raise ValueError('CRITICAL override example drifted')
