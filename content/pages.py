"""Editorial content for the bilingual static website."""
from geo import with_positioning_en, with_positioning_zh
from records import bi

PAGES = {'lab': {'label': {'zh': 'M1RAGE Lab', 'en': 'M1RAGE Lab'},
         'title': {'zh': 'M1RAGE Lab｜元智資工 AI、通訊與硬體資安研究',
                   'en': 'M1RAGE Lab | AI, Communication & Hardware Security'},
         'description': {'zh': '元智大學資訊工程學系 M1RAGE Lab 代理人紅隊攻防實境實驗室，由助理教授魏得恩 Wilbur Wei 主持。既有研究涵蓋 AI Agent、紅隊攻防與零信任，規劃拓展至無人機、機器人通訊資安與 PUF 應用，並培養學生資安實戰能力。',
                         'en': 'M1RAGE Lab at Yuan Ze University studies AI agent security, red teaming and zero '
                               'trust, with planned directions in drone and robot communication security and PUF '
                               'applications.'}},
 '': {'label': {'zh': '首頁', 'en': 'Home'},
      'title': {'zh': '魏得恩 Wilbur Wei｜AI 資安演講、企業內訓與顧問',
                'en': 'Wilbur Wei | AI Security Speaking, Training & Consulting'},
      'description': {'zh': '魏得恩 Wilbur Wei，元智大學資訊工程學系助理教授、M1RAGE Lab 主持人、AI 資安講師與顧問。提供 AI Agent 安全、零信任與資安治理的演講、企業內訓及顧問合作，並延伸至 AI 賦能轉型與企業流程優化。',
                      'en': 'Wilbur Wei, Assistant Professor at Yuan Ze University, offers AI security talks, '
                            'training and consulting on agents, zero trust and governance, plus AI transformation '
                            'and workflow improvement services.'}},
 'speaking': {'label': {'zh': '演講', 'en': 'Speaking'},
              'title': {'zh': 'AI 資安演講與講師邀約｜魏得恩 Wilbur Wei',
                        'en': 'AI Security Talks & Speaker Inquiries | Wilbur Wei'},
              'description': {'zh': '為企業、產業公協會與教育機構安排 AI 資安演講，主題包含 AI 工具安全、AI Agent 攻防、零信任，並提供 AI '
                                    '賦能轉型與流程優化方向。查看魏得恩 Wilbur Wei 的代表紀錄與已排定活動。',
                              'en': 'AI security talks on safe AI use, agent security and zero trust, with '
                                    'additional topics on AI transformation and workflow improvement. Explore '
                                    'Wilbur Wei’s speaking records and scheduled engagements.'}},
 'training': {'label': {'zh': '企業內訓', 'en': 'Training'},
              'title': {'zh': '企業 AI 資安內訓與實作課程｜魏得恩 Wilbur Wei',
                        'en': 'Corporate AI Security Training & Labs | Wilbur Wei'},
              'description': {'zh': '從 AI 安全使用、LLM 威脅建模與 SOC 實作，到企業 AI 工作流與流程改善。元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei，依主管、一般同仁與技術團隊設計資安及 AI 應用內訓，並搭配情境練習。',
                              'en': 'AI security training in safe use, LLM threat modelling and SOC labs, '
                                    'alongside business AI workflows. Programmes tailored to managers, general '
                                    'staff and technical teams with Wilbur Wei.'}},
 'consulting': {'label': {'zh': '顧問', 'en': 'Consulting'},
                'title': {'zh': 'AI 資安與零信任顧問｜魏得恩 Wilbur Wei',
                          'en': 'AI Security & Zero Trust Consulting | Wilbur Wei'},
                'description': {'zh': '元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei 提供 AI Agent 安全、零信任、AD 風險與資安治理顧問，並協助企業盤點 AI 導入與流程改善需求，討論評估範圍、可執行的優先順序與後續合作方式。',
                                'en': 'Wilbur Wei offers consulting on AI agent security, zero trust, AD risk and '
                                      'governance, with additional support for AI adoption and workflow '
                                      'assessment, scope definition and practical priorities.'}},
 'experience': {'label': {'zh': '歷年紀錄', 'en': 'Experience'},
                'title': {'zh': '演講、授課與教材紀錄｜魏得恩 Wilbur Wei',
                          'en': 'Speaking, Teaching & Courseware Records | Wilbur Wei'},
                'description': {'zh': '魏得恩 Wilbur Wei 的 2024–2026 演講、授課與教材紀錄，包含 SEMICON Taiwan '
                                      '2025、臺大電信所、國防大學、觀音產業園區與自強基金會，以及已排定的中壢產業園區講座與自強基金會課程。',
                                'en': 'Wilbur Wei’s 2024–2026 speaking, teaching and courseware records, '
                                      'including SEMICON Taiwan 2025, NTU, National Defense University and '
                                      'TCFST, with scheduled sessions at Zhongli Industrial Park and TCFST.'}},
 'research': {'label': {'zh': '研究', 'en': 'Research'},
              'title': {'zh': 'AI、通訊與硬體資安研究｜魏得恩 Te-En Wei',
                        'en': 'AI, Communication & Hardware Security Research | Te-En Wei'},
              'description': {'zh': '魏得恩 Te-En Wei（Wilbur Wei）的 AI 資安與零信任共同研究：七筆發表紀錄、三項論文獎（含同一 APT '
                                    '研究的會議與期刊版本）。未來規劃深耕無人機與機器人通訊資安，以及 PUF 硬體資安應用。',
                              'en': 'Six co-authored AI security and zero-trust publications and three paper '
                                    'awards. Future directions cover drone and robot communication security and '
                                    'PUF hardware security applications.'}},
 'about': {'label': {'zh': '關於', 'en': 'About'},
           'title': {'zh': '關於魏得恩 Wilbur Wei｜元智大學與 AI 資安經歷', 'en': 'About Wilbur Wei / Te-En Wei | AI Security'},
           'description': {'zh': '認識魏得恩 Wilbur Wei：元智大學資訊工程學系助理教授，學術署名 Te-En Wei，主持 M1RAGE Lab。連結學術、政府稽核與企業實務，提供 AI 資安演講、內訓與顧問，並延伸至 AI 賦能轉型。',
                           'en': 'Meet Wilbur Wei / Te-En Wei, Assistant Professor at Yuan Ze University. '
                                 'Connecting research, government audit and industry through AI security '
                                 'speaking, training and consulting, with AI transformation services.'}},
 'teaching': {'label': {'zh': '教學方法', 'en': 'Teaching Approach'},
              'title': {'zh': 'AI 資安教材與實作課程設計｜魏得恩 Wilbur Wei',
                        'en': 'AI Security Courseware & Lab Design | Wilbur Wei'},
              'description': {'zh': '元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei 的教材設計方法：查核來源、從學員環境實跑、以情境練習連結概念與決策，並結合 AI 協作與人工定稿。適用於系上課程與企業 AI 資安內訓，讓學員能把判斷用回自己的工作環境。',
                              'en': 'How Wilbur Wei designs security courseware: source verification, '
                                    'learner-environment testing, scenario-based exercises, AI-assisted drafting '
                                    'and human editorial review.'}},
 'transformation': {'label': {'zh': 'AI 賦能轉型', 'en': 'AI Transformation'},
                    'title': {'zh': 'AI 賦能轉型與企業流程優化｜魏得恩 Wilbur Wei',
                              'en': 'AI Transformation & Business Workflow Improvement | Wilbur Wei'},
                    'description': {'zh': '從流程盤點、AI 工具導入到試點與團隊培訓。元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei 協助企業以 AI 優化文件、知識查詢與作業管理，結合資安設計及成效量測，並提供亞旭合作與相關演講經驗，方便先評估導入範圍。',
                                    'en': 'AI transformation services with Wilbur Wei: workflow assessment, '
                                          'adoption planning, pilot guidance and training. Explore business use '
                                          'cases, evaluation methods and relevant collaboration experience.'}}}

SERVICES = [('speaking',
  {'zh': '主題演講', 'en': 'Speaking'},
  {'zh': '讓受眾理解風險，知道下一步怎麼做。', 'en': 'Help an audience understand risk and decide what to do next.'},
  {'zh': '適合企業活動、產業論壇與校園研習。從受眾面對的情境出發，安排案例、觀念與討論。',
   'en': 'For corporate events, industry forums and education programmes. Topics and examples are shaped around '
         'the audience’s decisions.'}),
 ('training',
  {'zh': '企業內訓', 'en': 'Corporate training'},
  {'zh': '把安全判斷練進日常工作。', 'en': 'Make security judgement part of everyday work.'},
  {'zh': '依管理者、一般同仁與技術團隊設計課程，搭配資料判斷、情境改寫或技術實作。',
   'en': 'Training for managers, general staff and technical teams, with data-handling exercises, scenarios or '
         'technical labs.'}),
 ('consulting',
  {'zh': '顧問合作', 'en': 'Consulting'},
  {'zh': '從導入情境釐清風險與改善順序。', 'en': 'Clarify risks and priorities in the context of your deployment.'},
  {'zh': '針對 AI 系統、零信任、AD 及資安治理，討論評估範圍、控制設計與可交付的工作。',
   'en': 'Discuss assessment scope, controls and deliverables for AI systems, zero trust, AD security and '
         'governance.'}),
 ('transformation',
  {'zh': 'AI 賦能轉型', 'en': 'AI transformation'},
  {'zh': '從工作流程出發，找出 AI 能創造的價值。', 'en': 'Find the value AI can bring to your workflows.'},
  {'zh': '盤點重複作業與流程瓶頸，規劃 AI 導入、試點輔導及團隊培訓，用指標檢查改善。',
   'en': 'Assess repetitive work and bottlenecks, plan AI adoption, guide pilots and train teams, with measures '
         'to evaluate improvements.'})]

TOPICS = [({'zh': 'AI 工具安全使用', 'en': 'Safe use of AI tools'},
  {'zh': '資料能不能輸入？回答要怎麼查核？用具體工作情境建立判斷，而不只背使用規範。',
   'en': 'Decide what data can be entered and how outputs should be checked, using concrete work scenarios.'}),
 ({'zh': 'AI Agent 與 LLM 安全', 'en': 'AI agent and LLM security'},
  {'zh': '從提示注入、工具呼叫與資料存取，討論授權、權限邊界及人工確認的設計。',
   'en': 'Examine prompt injection, tool calls and data access alongside authorisation boundaries and human '
         'approval.'}),
 ({'zh': 'AI 輔助資安防禦', 'en': 'AI-assisted cyber defence'},
  {'zh': '連結威脅情資、異常偵測與 SOC 應變，保留分析依據與人的決策責任。',
   'en': 'Connect threat intelligence, anomaly detection and SOC response while keeping evidence and human '
         'decisions visible.'}),
 ({'zh': '零信任與 AD 風險', 'en': 'Zero trust and AD risk'},
  {'zh': '從身分、存取政策與攻擊路徑出發，找出需要優先改善的風險。',
   'en': 'Use identity, access policies and attack paths to identify security priorities.'}),
 ({'zh': 'AI 賦能轉型與流程優化', 'en': 'AI transformation and workflow improvement'},
  {'zh': '從紙本、重複輸入與跨部門交接切入，討論數位化與 AI 能改善哪些步驟，以及如何衡量效益。',
   'en': 'Explore where digitisation and AI can improve paperwork, repeated data entry and handovers, and how to '
         'measure the value.'}),
 ({'zh': '企業 AI 工作流與人機協作', 'en': 'Business AI workflows and human–AI collaboration'},
  {'zh': '連結文件、知識查詢與既有工具，讓同仁知道哪些工作交給 AI、何時查核、誰負責最後決定。',
   'en': 'Connect documents, knowledge queries and existing tools, with clear responsibilities for AI assistance, '
         'human review and final decisions.'})]

FAQ = {'speaking': [({'zh': '可以依產業與聽眾調整內容嗎？', 'en': 'Can the talk be tailored to our audience?'},
               {'zh': '可以。邀約時請提供聽眾角色、產業、活動目標與預計時長。製造業主管、學校校長與資安工程師需要不同的案例與技術深度，會在確認需求後安排。',
                'en': 'Yes. Share the audience’s roles, industry, event goal and duration. Examples and technical '
                      'depth are selected for that context.'}),
              ({'zh': '演講可以安排多長？', 'en': 'How long can a talk be?'},
               {'zh': '已有 15–20 分鐘研討會短講、2 小時研習及 3 小時企業培訓紀錄。實際長度依活動目標與是否包含練習討論。',
                'en': 'Previous formats include 15–20 minute conference talks, two-hour seminars and three-hour '
                      'training sessions. The format depends on the goal and whether exercises are included.'}),
              ({'zh': '如何提出演講邀約？', 'en': 'What should I include in a speaking inquiry?'},
               {'zh': '請提供主辦單位、受眾、人數、日期、地點或線上形式、時長及想解決的問題。若已有活動簡介，也可以附上。',
                'en': 'Include the organiser, audience, expected size, date, location or online format, duration '
                      'and the issue you want to address. An event brief is helpful.'})],
 'training': [({'zh': '沒有程式背景也能參加嗎？', 'en': 'Is programming experience required?'},
               {'zh': '流程盤點、文件處理與 AI 安全使用課程可從非技術情境切入；工具串接與技術實作則會先確認先備知識與設備，再安排練習。',
                'en': 'Workflow mapping, document work and safe AI use can begin with non-technical scenarios. '
                      'Tool integration and technical labs are matched to prerequisites and equipment.'}),
              ({'zh': '課程會包含哪些實作？', 'en': 'What kinds of exercises are available?'},
               {'zh': '依主題安排資料分類與改寫、跨部門情境、Colab 筆記本或本地模型 Lab。會先確認學員環境，不把同一套練習套用到所有課程。',
                'en': 'Depending on the topic: data classification and rewriting, cross-functional scenarios, '
                      'Colab notebooks or local-model labs. The exercises are selected after checking the '
                      'learners’ environment.'}),
              ({'zh': '可以規劃企業專屬課程嗎？', 'en': 'Can you design a company-specific course?'},
               {'zh': '可以從員工角色、現有工具、常見錯誤與學習目標討論課綱，再確認練習、時數及教材使用範圍。網站上的歷年課名可作主題參考。',
                'en': 'We can start with employee roles, existing tools, common difficulties and learning goals, '
                      'then agree on exercises, duration and material usage. Past course titles provide starting '
                      'points.'})],
 'consulting': [({'zh': '導入 AI Agent 前要注意哪些資安風險？', 'en': 'What security risks should we check before deploying an AI agent?'},
                 {'zh': '先看它能讀哪些資料、能做哪些動作、高影響操作要不要人批准，以及出事時能不能追溯、叫停和還原。完整說明見[公司想導入 AI Agent，要注意哪些資安風險？該找誰評估？](https://wilburwei.com/guides/ai-agent-security-assessment/)。',
                  'en': 'Check what data it can read, which tools and actions it can use, whether high-impact actions need a person to approve them, and whether you can trace, stop and roll back what it did. See [公司想導入 AI Agent，要注意哪些資安風險？該找誰評估？](https://wilburwei.com/guides/ai-agent-security-assessment/).'}),
                ({'zh': '導入 AI Agent 前該找誰評估？', 'en': 'Who should assess the risks before we deploy an AI agent?'},
                 {'zh': '先由了解公司系統的資訊人員，盤點資料、工具和權限。若老闆需要有人把風險講成停工、罰則和客戶信任，可以再請資安幕僚或顧問一起看；責任和簽字仍在公司。見[公司想導入 AI Agent，要注意哪些資安風險？該找誰評估？](https://wilburwei.com/guides/ai-agent-security-assessment/)。',
                  'en': 'Start with the people who know your systems, and inventory the data, tools and permissions. If the owner needs someone to translate the risks into downtime, penalties and customer trust, an outside advisor can help; accountability stays with the company. See [公司想導入 AI Agent，要注意哪些資安風險？該找誰評估？](https://wilburwei.com/guides/ai-agent-security-assessment/).'}),
                ({'zh': 'AI Agent 和只會回答問題的聊天工具，差在哪裡？', 'en': 'How is an AI agent different from a chatbot that only answers questions?'},
                 {'zh': 'Agent 可能被接到可以寄信、改資料或呼叫其他系統的工具，影響範圍比只回答問題來得大。上線前要把權限和「哪些動作要人批准」問清楚。見[公司想導入 AI Agent，要注意哪些資安風險？該找誰評估？](https://wilburwei.com/guides/ai-agent-security-assessment/)。',
                  'en': 'An agent may be connected to tools that send mail, change records or call other systems, so the impact is larger than a chatbot that only answers. Confirm permissions and which actions need human approval before going live. See [公司想導入 AI Agent，要注意哪些資安風險？該找誰評估？](https://wilburwei.com/guides/ai-agent-security-assessment/).'}),
                ({'zh': '還沒導入 AI，也可以先討論嗎？', 'en': 'Can we talk before deploying AI?'},
                 {'zh': '可以。先從想改善的流程、資料與團隊現況盤點需求，再討論工具選型、試點範圍與安全要求。',
                  'en': 'Yes. Start with the workflow you want to improve, your data and team context, then '
                        'discuss tool selection, pilot scope and security requirements.'}),
                ({'zh': '顧問合作會交付什麼？', 'en': 'What are the consulting deliverables?'},
                 {'zh': '依需求確認，例如風險盤點、控制建議、改善優先順序、架構討論紀錄或教育訓練。交付範圍、所需資料與驗收方式會在合作前約定。',
                  'en': 'Deliverables may include a risk inventory, control recommendations, prioritised '
                        'improvements, architecture review notes or training. Scope, required inputs and '
                        'acceptance criteria are agreed before work begins.'}),
                ({'zh': '如何開始顧問合作？', 'en': 'How does an engagement start?'},
                 {'zh': '先以不含機密的簡介說明業務情境、導入階段、目前困難與期望成果，再討論範圍、時程及合作方式。',
                  'en': 'Start with a non-confidential outline of the business context, deployment stage, current '
                        'problem and desired outcome. We can then discuss scope, timing and the engagement '
                        'format.'})],
 'transformation': [({'zh': '還不知道要用哪個 AI 工具，可以先談嗎？', 'en': 'Can we start without choosing an AI tool?'},
                     {'zh': '可以。先說明哪個流程耗時、容易出錯，以及目前使用的工具與資料。不必先選模型或購買平台，會先判斷數位化、流程調整或 AI 輔助各自適合的部分。',
                      'en': 'Yes. Describe a time-consuming or error-prone process and the tools and data you '
                            'already use. We can assess where digitisation, workflow changes or AI assistance '
                            'make sense before selecting a model or buying a platform.'}),
                    ({'zh': '合作可以交付哪些內容？', 'en': 'What can an engagement deliver?'},
                     {'zh': '可依範圍約定流程盤點圖、導入情境與優先順序、工具及資料評估、試點計畫、操作 SOP、內訓或成效量測方式。是否包含系統開發與串接，會依現有環境另外確認。',
                      'en': 'Depending on scope: workflow maps, prioritised use cases, tool and data assessment, '
                            'a pilot plan, operating procedures, training or an evaluation method. Software '
                            'development and integration are scoped separately based on the existing '
                            'environment.'}),
                    ({'zh': '怎麼判斷 AI 導入有沒有成效？', 'en': 'How do we measure whether AI adoption works?'},
                     {'zh': '先保留導入前的基準，再比較處理時間、錯誤與返工、交付品質及實際使用率，也把工具費用與人工查核成本算進去。每個流程條件不同，不預先保證固定的節省比例。',
                      'en': 'Establish a baseline, then compare processing time, errors, rework, output quality '
                            'and actual usage. Include tool costs and human review effort. Outcomes depend on the '
                            'process; a fixed saving is not promised in advance.'}),
                    ({'zh': 'AI 賦能轉型和 AI 資安如何一起規劃？', 'en': 'How do transformation and AI security fit together?'},
                     {'zh': '流程設計時一併確認可使用的資料、工具權限、輸出查核與人的決策責任。讓改善效率的方式能符合企業的使用條件，必要時結合既有 AI 資安顧問與內訓服務。',
                      'en': 'Review permitted data, tool permissions, output checks and decision responsibility '
                            'while designing the workflow. Where needed, combine the engagement with AI security '
                            'consulting and training.'})]}

# Keep project discovery in the research page's search/share description.
PAGES['research']['description'] = bi(
    '魏得恩 Te-En Wei（Wilbur Wei），元智大學資訊工程學系助理教授、M1RAGE Lab 主持人。研究計畫與成果包含 FY115 國科會 LLM 驅動紅隊代理平台計畫、七筆論文發表紀錄與三項論文獎，以及通訊與硬體資安的未來研究規劃。',
    'Research by Te-En Wei (Wilbur Wei): an FY115 NSTC LLM-driven red team agent project, seven publication records, three paper awards and planned research.')

# GEO draft: search/AI-answer descriptions. English kept to ≤160 characters so they
# are not truncated. Speaking and experience descriptions no longer mention scheduled talks
# (the Zhongli talk is now past; no talk is currently scheduled). B7 is past as of
# 2026-11-08, so the experience description no longer says a TCFST course is scheduled.
# B15 (Billows Tech.) is a completed course. The Chinese description names it
# without calling it scheduled. English still does not mention that course.
# English homepage meta must stay ≤160 characters, so the tail is shortened.
# Person JSON-LD and the llms.txt summary still prefix the line onto the full identity text.
PAGES['']['description']['en'] = with_positioning_en('Wilbur Wei (Te-En Wei), Yuan Ze University: talks, training, consulting.')
PAGES['speaking']['description']['en'] = 'AI security talks by Wilbur Wei on safe AI use, AI agent security, zero trust and AI transformation, with SEMICON Taiwan 2025 and industrial park records.'
PAGES['speaking']['description']['zh'] = '為企業、產業公協會與教育機構安排 AI 資安演講。元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei 主講 AI 工具安全使用、AI Agent 攻防、零信任，並提供 AI 賦能轉型與流程優化方向。查看代表演講紀錄。'
PAGES['training']['description']['en'] = 'Corporate AI security training with Wilbur Wei: safe AI use, LLM threat modelling, SOC labs and AI workflows for managers, staff and technical teams.'
PAGES['consulting']['description']['en'] = 'Consulting with Wilbur Wei on AI agent security, zero trust, AD risk and governance, plus AI adoption and workflow assessment with practical priorities.'
PAGES['experience']['description']['zh'] = '魏得恩 Wilbur Wei 的 2024 至 2026 演講、授課與教材紀錄，包含 SEMICON Taiwan 2025、臺大電信所、國防大學、觀音與中壢產業園區、自強基金會，以及竣盟科技課程。元智大學資訊工程學系助理教授、M1RAGE Lab 主持人。'
PAGES['experience']['description']['en'] = 'Wilbur Wei’s 2024 to 2026 talks, teaching and courseware, including SEMICON Taiwan 2025, NTU, National Defense University, Zhongli Industrial Park, TCFST.'
PAGES['lab']['description']['en'] = 'M1RAGE Lab at Yuan Ze University, led by Wilbur Wei, studies AI agent security, red teaming and zero trust, with planned drone, robot and PUF research.'
PAGES['about']['description']['en'] = with_positioning_en('About Wilbur Wei (Te-En Wei): academia, government audit and industry.')
PAGES['transformation']['description']['en'] = 'AI transformation with Wilbur Wei: workflow review, AI adoption planning, pilot guidance and team training, with security design and evaluation built in.'
PAGES['teaching']['description']['en'] = 'How Wilbur Wei designs security courseware: source verification, learner-environment testing, scenario exercises, AI-assisted drafting and human review.'

# Positioning line on meta descriptions: homepage and About only, both languages.
# English homepage and About are set above. Every other page keeps its description.
for _slug in ('', 'about'):
    PAGES[_slug]['description']['zh'] = with_positioning_zh(PAGES[_slug]['description']['zh'])

# Owner-facing pages. Descriptions stay within 160 characters and do not repeat
# the positioning line; that line stays on the homepage, About, and the advisor
# page's visible lead.
PAGES['advisor'] = {
    'label': bi('資安幕僚', 'Advisor'),
    'title': bi('企業主資安幕僚｜魏得恩 Wilbur Wei', 'An Advisor Beside the Owner | Wilbur Wei'),
    'description': bi(
        '企業主資安幕僚站在老闆身邊，把資安風險翻成停工、罰則、商譽與客戶信任的語言，幫忙排優先順序。元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei 說明這個角色適合誰、做什麼、不做什麼，以及如何開始討論合作。',
        'An advisor beside the owner translates security risk into downtime, penalties, reputation and customer trust, and helps set priorities.'),
}
PAGES['guides'] = {
    'label': bi('指南', 'Guides'),
    'title': bi('給企業主的資安指南｜魏得恩 Wilbur Wei', 'Security Guides for Business Owners | Wilbur Wei'),
    'description': bi(
        '給企業主的資安指南。元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei 用老闆聽得懂的方式，說明平常、出事與合規分別該找誰，並連到企業主資安幕僚說明與官方來源，方便先判斷下一步該找誰、先處理哪一件事即可。',
        'Security guides for business owners, in plain language. See who to call day to day, during an incident and for compliance.'),
}
PAGES['guides/who-to-call'] = {
    'label': bi('老闆不懂資安，該找誰？', 'Who to call'),
    'title': bi('老闆不懂資安，該找誰？｜魏得恩 Wilbur Wei', 'Who to Call When Cybersecurity Is Unclear | Wilbur Wei'),
    'description': bi(
        '老闆不懂資安時該找誰：平常找能把風險講成生意的幕僚，出事向 TWCERT/CC 通報並向警政報案，合規對照金管會令、SEMI E187 與個資法。元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei 整理這三種情況與官方來源。',
        'Who to call if cybersecurity is unclear: an advisor day to day, TWCERT/CC and police in an incident, plus listed-firm rules, SEMI E187 and personal data.'),
}

# Traditional Chinese online courses. English pages are intentionally not generated.
# The catalog lives in content/courses.py so a new course is a list entry plus a page.
PAGES['courses/skill-basics'] = {
    'label': {'zh': 'Skill 入門線上課程'},
    'title': {'zh': 'Skill 入門線上課程：搞懂 AI Agent Skill 是什麼、怎麼用、怎麼挑｜魏得恩 Wilbur Wei'},
    'description': {'zh': 'Skill 入門繁體中文線上課程：從 skill 是什麼、長什麼樣、怎麼使用、怎麼挑，到自己做第一個簡單 skill，最後說明為什麼安裝前要先安檢。課程由元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei 製作。'},
}
PAGES['courses'] = {
    'label': {'zh': '線上課程'},
    'title': {'zh': '線上課程｜魏得恩 Wilbur Wei'},
    'description': {'zh': 'GitHub 上有很多好用的資安工具，但不熟 GitHub 的人常常卡在第一步。魏得恩把這些工具整理成繁體中文線上課程，從安裝到實際操作一步一步帶，讓沒碰過 GitHub 的人也能上手。目前有 Skill 入門、SkillSpector、Casbin Editor、OpenRefine 與 AutoFA。'},
}
PAGES['courses/skillspector'] = {
    'label': {'zh': 'SkillSpector 線上課程'},
    'title': {'zh': 'SkillSpector 線上課程：安裝 AI Agent Skill 前的安全檢查｜魏得恩 Wilbur Wei'},
    'description': {'zh': 'NVIDIA 開源的 SkillSpector 怎麼用。繁體中文線上課程，從安裝、掃描、風險分數到安裝決策，內容改寫自官方 README。課程由元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei 製作，適合安裝前先做安全檢查。'},
}
PAGES['courses/casbin-editor'] = {
    'label': {'zh': 'Casbin Editor 線上課程'},
    'title': {'zh': 'Casbin Editor 線上課程：用瀏覽器寫授權模型與政策｜魏得恩 Wilbur Wei'},
    'description': {'zh': 'Casbin Editor 繁體中文線上課程：在瀏覽器寫授權模型與政策，從 PERM、policy、ACL、RBAC、ABAC 到整合上線。課程由元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei 製作。'},
}
PAGES['courses/openrefine'] = {
    'label': {'zh': 'OpenRefine 線上課程'},
    'title': {'zh': 'OpenRefine 線上課程：把髒資料整理成可用的資料｜魏得恩 Wilbur Wei'},
    'description': {'zh': 'OpenRefine 繁體中文線上課程：把髒資料整理成能用的資料，從安裝、匯入、Facet、Cluster、GREL 到對照、匯出與操作重用。課程由元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei 製作。'},
}
PAGES['courses/autofa'] = {
    'label': {'zh': 'AutoFA 線上課程'},
    'title': {'zh': 'AutoFA 線上課程：從 pass rate 到 failure modes｜魏得恩 Wilbur Wei'},
    'description': {'zh': 'AutoFA 繁體中文線上課程：分析已完成的 agent evaluation traces，從 pass rate、failure modes 到可重跑的 detectors。課程由元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei 製作。'},
}
PAGES['courses/notices'] = {
    'label': {'zh': '來源與授權標示'},
    'title': {'zh': '來源與授權標示｜線上課程｜魏得恩 Wilbur Wei'},
    'description': {'zh': '我整理的五門繁體中文線上課程，開源專案來源、授權條款與非官方聲明都在這一頁。包含 Skill 入門、SkillSpector、Casbin Editor、OpenRefine 與 AutoFA，方便對照各課出處、授權與使用條件。由元智大學資訊工程學系助理教授魏得恩提供。'},
}

# Traditional Chinese guides. English pages are intentionally not generated.
from guide_pages import GUIDES
for _guide in GUIDES:
    PAGES[_guide.slug] = {
        'label': {'zh': _guide.h1},
        'title': {'zh': _guide.title},
        'description': {'zh': _guide.description},
    }
# Guide markdown descriptions stay on the /guides/ cards. Search snippets use
# these longer lines so Bing does not treat the pages as too short.
GUIDE_META_ZH = {
    'guides/how-to-choose-advisor': '選資安顧問時，先看他能不能把風險講成停工、罰則、商譽和客戶信任，以及建議是為了幫你決定，還是為了賣某一套產品。元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei 整理企業主選顧問時可先核對的條件、提問與分工清單。',
    'guides/advisor-vs-internal-roles': '資訊安全長和資安專責人員是公司內部的正式職務；企業主資安幕僚站在老闆身邊幫忙看懂與排先後，不能代替法規要求公司自己設置的人。元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei 說明兩者差別、分工與合作界線。',
    'guides/ransomware-first-24-hours': '中了勒索軟體，先隔離網路、不要關機、留下紀錄，並向 TWCERT/CC 通報；技術工作交給事件處理廠商。要不要付款，不要由老闆一個人在當下決定。元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei 整理前 24 小時可先做的順序。',
    'guides/listed-company-cybersecurity-rules': '上市櫃資安規定不是只有要不要設資訊安全長。人力配置看金管會令的分款條件；重大訊息與年報另有證交所、櫃買中心與金管會的規定。元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei 用老闆聽得懂的方式說明這些規定。',
    'guides/semi-e187': 'SEMI E187 是晶圓廠設備的資安基準，不是政府法令。若客戶把它寫進訂單，老闆要先弄清自己的設備在不在適用範圍，以及要拿出哪些證據。元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei 整理這頁給企業主的說明。',
    'guides/ai-agent-security-assessment': '導入 AI Agent 前，先看它能讀哪些資料、能做哪些動作、高影響操作要不要人批准，以及出事時能不能追溯、叫停和還原。元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei 整理企業主可先問清楚的檢查重點。',
    'guides/staff-ai-tools-company-data': '員工把客戶資料貼進 ChatGPT 等 AI 工具，風險在資料去了哪裡、誰管得到、能不能收回。說明免費版與公司版、私人帳號、AI 產出文件，以及老闆這週可先做的事。元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei 整理這頁說明。',
    'guides/who-assesses-ai-agent': '導入 AI Agent 前，先問清楚它能讀什麼、能做什麼、哪些動作要人批准、出事能不能叫停。評估由資訊人員、導入廠商、測試團隊分工，最後由老闆決定能接受的風險。元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei 說明這項分工。',
    'guides/ransomware-prevention-basics': '中小企業預防勒索軟體，最低限度先做好離線且實際還原過的備份、重要帳號開多因子驗證、對外系統優先更新、不把遠端桌面直接開在網路上，並備好出事時的聯絡與分工。元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei 整理這些基本步驟。',
    'guides/active-directory-compromise': '網域控制站（AD）管著全公司的帳號與權限。被拿下時，攻擊者可用最高權限進入郵件、檔案與業務系統；清除往往要重設全部帳號密碼，嚴重時得重建 AD。元智大學資訊工程學系助理教授、M1RAGE Lab 主持人魏得恩 Wilbur Wei 說明這件事對營運的影響。',
}
for _slug, _desc in GUIDE_META_ZH.items():
    PAGES[_slug]['description']['zh'] = _desc
