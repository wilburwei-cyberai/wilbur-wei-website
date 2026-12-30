# 2026-12-30（Skill 入門與 SkillSpector 延伸閱讀）

/courses/skill-basics/ 與 /courses/skillspector/ 在頁底課程導覽列上方新增「延伸閱讀」短評，說明 USENIX Security 2026 論文指出惡意技能包常把攻擊寫在 SKILL.md。Muse 原檔與 sha256 不變，區塊由建置注入。這兩頁的 sitemap lastmod 為 2026-12-30。首頁 msvalidate.01 不變。

---

# 2026-12-21（移除已結束活動的 Event 標記）

移除 /lab/ 與 /en/lab/ 已結束之 OPEN LAB 2026 活動的 Event 結構化資料標記。頁面可見文字完全保留，含 OPEN LAB 2026 的可見紀錄與卡片。其他 JSON-LD 節點不變。首頁 msvalidate.01 不變。

---

# 2026-12-21（補齊偏短的 meta description）

全站 43 頁的 meta description 重新核對字元數。中文頁原先都短於 120 字元，已補到約 120 至 155 字元；英文頁原先已在 122 至 159 字元，超過 155 的六頁略為收斂。指南索引卡片仍用原本較短的說明，避免改到可見正文。課程頁 description 由建置注入，Muse 原檔不改。可見正文與版面不變。首頁 msvalidate.01 不變。

---

# 2026-12-21（全站 ImageObject 補上 license）

全站 ImageObject 補上 license 欄位，指向各語言首頁既有的聯絡區，與 acquireLicensePage 相同：中文 https://wilburwei.com/#contact，英文 https://wilburwei.com/en/#contact。作為授權洽詢與版權聯絡網址。沒有新增授權條款頁，也沒有寫入外部授權條款。可見文案與版面不變。首頁 msvalidate.01 不變。

---

# 2026-12-21（圖片與活動結構化資料）

全站 ImageObject 補上 Google 圖片中繼資料需要的 creator、copyrightNotice 與 acquireLicensePage。形象照、金盾獎頒獎照與自強基金會上課照的 creator 為 Person 魏得恩，沿用既有「照片提供：魏得恩」。R&D 100 照片的 creator 為 Organization 經濟部產業技術司，沿用既有照片來源與產業技術司案例頁。金盾獎決賽說明圖補上 creditText、creator 與 copyrightNotice。acquireLicensePage 指向各語言首頁既有的聯絡區，沒有新增授權條款頁，也沒有寫入 license。OPEN LAB 2026 的 Event 維持既有名稱、開始與結束時間、Place 地址與主辦單位；沒有本站託管的活動圖片，因此不加入 image。課程範例裡的 my-skill 與 SKILL.md 不是連結，Muse 原檔不改。可見正文不變。首頁 msvalidate.01 不變。

---

# 2026-12-21（歷年紀錄頁職稱與第三方佐證）

中英文歷年紀錄頁在頁首導言下方新增現任職稱與公開佐證。正文以第一人稱寫出元智大學資訊工程學系助理教授、M1RAGE Lab 主持人、台灣中小企業資訊安全協會名譽理事長與衛生福利部資安稽核委員，並連到關於頁已刊出的第三方頁面與 iThome 金盾獎報導。頁面 title、description 與 JSON-LD 維持原結構。這兩頁的 sitemap lastmod 為 2026-12-21。

---

# 2026-12-19（線上課程來源與授權標示）

線上課程專區新增 /courses/notices/。正文沿用原檔，建置時核對 sha256，拿掉原檔 head 裡重複的 title 與 description，再補上全站的 title、description、canonical、hreflang、og（含 og:url 與預設 og:image）、twitter 與 WebPage JSON-LD。頁內「← 課程總覽」保留，不再另外加返回連結。純文字授權聲明原樣輸出到 /courses/THIRD_PARTY_NOTICES.txt。課程總覽頁加上這兩份文件的連結。英文站沒有線上課程專區，所以沒有對應連結。五門課正文不改。總覽頁與授權頁的 sitemap lastmod 為 2026-12-19。

---

# 2026-12-18（五門線上課程換成 v2 原檔）

五門線上課程改用新的單檔原頁：/courses/skill-basics/、/courses/skillspector/、/courses/casbin-editor/、/courses/openrefine/、/courses/autofa/。網址不變，skill-basics 沒有改成 skill-intro。正文不改。原檔 head 裡已有的 title、description、og 與 twitter 先拿掉，再補上全站的 title、description、canonical、hreflang、og（含 og:url 與預設 og:image）、twitter 與 Course JSON-LD，每頁只留一組。原檔左下角「← 課程總覽」保留，不再另外加左上角返回連結。五門課的 sitemap lastmod 為 2026-12-18。課程總覽頁維持站內既有版本。

---

# 2026-12-18（iThome 金盾獎報導）

實驗室頁與關於頁補上 iThome 2026 年 12 月 17 日報導〈元智大學資訊學院深耕資安實戰訓練，勇奪第21屆金盾獎大專校院組第三〉（https://www.ithome.com.tw/pr/181457），作為第21屆資安技能金盾獎大專校院組第三名的第三方佐證。中英文實驗室頁放在金盾獎段落，關於頁放在獲獎照片與第三方佐證。學生隊伍的 JSON-LD 以 NewsArticle 掛上 subjectOf 與 citation，含標題、iThome 與刊登日期。llms.txt 與 llms-full.txt 同步。這四頁的 sitemap lastmod 改為 2026-12-18。

---

# 2026-12-18（新增 AutoFA 線上課程）

線上課程專區新增繁體中文課 /courses/autofa/。這頁沿用單檔原頁，建置時核對 sha256，正文不改，只在 head 開頭加入 title、description、canonical、hreflang、og、twitter 與 Course JSON-LD，並在頁尾前加上回網站的小連結。左上角連結的 z-index 設為 1000，避免被頁內 sticky 目錄蓋住。列表、sitemap 與 llms 同步更新。沒有英文課程頁，也沒有 muse.ai 連結。

---

# 2026-12-18（新增 Casbin Editor 與 OpenRefine 線上課程）

線上課程專區新增兩門繁體中文課：/courses/casbin-editor/ 與 /courses/openrefine/。兩頁沿用單檔原頁，建置時核對 sha256，正文不改，只在 head 開頭加入 title、description、canonical、hreflang、og、twitter 與 Course JSON-LD，並在頁尾前加上回網站的小連結。列表、sitemap 與 llms 同步更新。沒有英文課程頁，也沒有 muse.ai 連結。

---

# 2026-12-17（實驗室頁金盾獎照片）

M1RAGE Lab 中英文頁的金盾獎段落加上 2026 年第三名頒獎照，沿用關於頁同一張檔案與圖說，並標註照片提供。決賽成績說明圖保留，兩張圖並排，窄螢幕改為上下排列。JSON-LD 使用與關於頁相同的 ImageObject。sitemap 的實驗室頁補上這張圖。

---

# 2026-12-17（照片 GEO）

形象照、2022 R&D 100 Awards 團隊合影、2026 資安技能金盾獎頒獎照，以及四張自強基金會上課照，補上含全名與情境的替代文字。除形象照外，檔名改為含 wilbur-wei 的描述性名稱。Person 的 image 改為形象照的 ImageObject。有放這些照片的頁面加入 ImageObject（絕對網址、圖說、照片提供或既有來源、寬高，about 連到 Person）。R&D 100 與金盾獎照片連到既有獎項資料。sitemap 加上 image 命名空間與 image:loc。關於頁形象照加上可見圖說。首頁形象照維持沒有圖說，也不使用 lazy。robots.txt 仍允許全站。

---

# 2026-12-17（線上課程換成 Muse 匯出原版）

/courses/skill-basics/ 與 /courses/skillspector/ 改為直接使用 Muse 匯出的單檔 HTML，不再用模板重寫。網址不變。入門課裡原本連到 muse.ai 的 SkillSpector 連結改為 /courses/skillspector/。兩頁加上與原本相同的 title、description、canonical、og、twitter、hreflang 與 Course JSON-LD，並在角落放回網站的小連結。課程正文維持原檔。列表、sitemap、導覽與 llms 描述不變。

---

# 2026-12-17（Skill 入門線上課程）

線上課程專區新增第二門課 /courses/skill-basics/。六課、結構探索器、兩組判斷練習、SKILL.md 產生器、紅旗圖鑑、18 題小測驗與 12 項清單都在同一頁。列表把入門課放在 SkillSpector 前面，並寫明建議先上入門。沒有 muse 連結。可見中文不用破折號。

---

# 2026-12-17（線上課程專區）

新增繁體中文「線上課程」專區 /courses/，以及 SkillSpector 線上課程 /courses/skillspector/。課程說明 NVIDIA 開源的 AI agent skill 安全掃描器 SkillSpector。內容改寫自 NVIDIA/SkillSpector 的 README（2026-12-17 讀取，Apache License 2.0），並附 GitHub 與授權連結。專區首頁與課程頁用第一人稱說明這些課是用 Muse 把 GitHub 工具做成的，沒有連到 Muse。可見文字不寫「魏得恩整理」。中文導覽加入「線上課程」。英文站沒有對應頁，這些頁的語言切換連到英文首頁，hreflang 只列 zh-Hant 與 x-default。企業內訓頁與兩篇 AI Agent 指南加入內連。sitemap、llms.txt、llms-full.txt 由建置帶入。Person、sameAs 不變。

---

# 2026-12-17（可見文字改為第一人稱）

指南作者列拿掉「作者：」和英文 By。常見問題與指南導言裡用全名推薦自己的句子改成第一人稱，括號職稱拿掉。演講頁與內訓頁拿掉「講者：」「講師：」及英文 Speaker、Instructor 標籤。區塊標題改為「我的相關經歷」，連到關於頁的連結改為「關於我」，英文都改為 About me。研究頁導言改為「我的研究計畫與共同研究成果。」常見問題裡邀約、聯絡、講題與顧問流程的問句，改成訪客對本人的說法。頁面 title、meta、og、Person 姓名職稱、關於頁簡介、指南 BACKGROUND 簡介、實驗室介紹、論文署名與頁首頁尾姓名維持不變。有改到可見文字的頁面，sitemap lastmod 與指南 modified 改為 2026-12-17。

---

# 2026-12-16（協會監理事會頁佐證更新）

關於頁「其他單位公開頁面怎麼寫」中的台灣中小企業資訊安全協會監理事會一筆，依 2026 年 12 月 16 日重新查閱的內容更新說明：該頁寫「魏得恩 Wilbur Wei」，職稱為「名譽理事長（元智大學資訊工程學系助理教授）」，並附「個人網站」連結至本站。中英文關於頁、Person.subjectOf 與 llms-full.txt 同步更新。監理事會頁是多人名單，不是個人檔案，因此不加入 Person.sameAs；sameAs 與 memberOf 不變。關於頁中英文的 sitemap lastmod 改為 2026-12-16。

---

# 2026-12-14（IndexNow）

新增 IndexNow 金鑰檔與自動通知工作流程。

---

# 2026-12-14（加入 Cloudflare Web Analytics）

站主決定加入 Cloudflare Web Analytics 流量分析（手動安裝，網站流量未經 Cloudflare 代理）。site token 設定在 content/site_config.py，build 會在 36 頁的 </body> 前加上 beacon 程式碼，404 頁不加。這個 token 是公開的網站識別碼，不是密鑰。內容與 sitemap lastmod 未變動。

---

# 2026-12-14（MasterTalks 課名更新並納入 AI 說明）

站主決定：MasterTalks 線上直播課程（2027-01-15，已排定）課名改為 MasterTalks 12/10 提議的「AI資安課：公司導入 AI Agent後，如何管理資料、權限與事故風險」，英文為 “AI Security Course: Managing Data, Permissions and Incident Risk After Adopting AI Agents”；刪除課程說明中的「課程名稱暫定，內容籌備中。」／“Working title; course in preparation.”。這筆課程依網站既有已排定紀錄的規則納入 llms-full.txt 與 Course 結構化資料（不含費用或時段）。

---

# 2026-12-14（MasterTalks 狀態改為已排定）

站主決定將 MasterTalks 線上直播課程（2027-01-15）的狀態標示由「籌備中」／“In preparation” 改為「已排定」／“Scheduled”（沿用網站既有標籤），企業內訓、歷年紀錄、教學方法頁中英文共 6 頁。llms.txt、llms-full.txt 與 Course 結構化資料仍不收錄這筆課程（build 以 id 排除），維持原狀。這 6 頁的 sitemap lastmod 已是 2026-12-14。

---

# 2026-12-14（MasterTalks 直播日期）

MasterTalks 線上直播課程「AI Agent 資安課：管理資料、權限與事故風險」的直播日期已確定。企業內訓、歷年紀錄、教學方法頁（中英文共 6 頁）的該筆課程說明，由「開課時間待定」／“Date to be confirmed” 改為「2027 年 1 月 15 日」／“Live on January 15, 2027”。只更新日期，狀態標示維持「籌備中」，未新增費用、時段或連結。這 6 頁的 sitemap lastmod 改為 2026-12-14。llms.txt、llms-full.txt 與結構化資料原本就不含這筆籌備中課程，維持不變。

---

# 2026-12-14（第 2 批）

新增三篇問句型中文指南（站內 GEO 第 2 批，對應週測基準題 G21、G11、G12）：「導入 AI Agent 前要注意哪些資安風險？找誰評估？」（/guides/who-assesses-ai-agent/，著重評估流程與分工，風險細節連回第 6 篇）、「怎麼預防勒索軟體？中小企業最低限度要做什麼？」（/guides/ransomware-prevention-basics/）、「網域控制站（AD）被入侵會怎樣？」（/guides/active-directory-compromise/）。三篇沿用既有指南格式：作者行、發布／最後更新日期、三點先看結論、表格與清單、常見問題（FAQPage）、本頁來源（OWASP、NIST、CISA、ASD 聯合指南、Microsoft、TWCERT/CC，均為公開頁）。相關指南內連更新，既有指南回連新篇；sitemap、指南首頁 ItemList、llms.txt、llms-full.txt 由建置自動帶入。Person、sameAs 不變。

---

# 2026-12-14

站內 GEO 第 1 批。sitemap.xml 每個網址加上 lastmod：指南用文章的 dateModified，其餘頁面取各頁可見內容最後一次實際變動的日期（取值方式見 content/lastmod.py），不是建置日。全部指南在標題下顯示「發布日期／最後更新」（英文頁 Published / Last updated），與 Article 結構化資料的 datePublished／dateModified 一致。AI Agent 與勒索軟體兩篇指南在開頭加「先看結論」三點摘要，內容取自原文，兩篇最後更新日改為 2026-12-14。每篇指南文末加「相關指南」站內連結（中文連中文；英文版 who-to-call 目前沒有其他英文指南，連到英文資安幕僚頁與指南首頁）。指南首頁（中英文）加 ItemList 結構化資料。未新增指南，Person、sameAs、llms.txt 不變。

---

# 2026-12-07（稍晚）

Person.sameAs 與 llms.txt 個人頁面清單拿掉 GitHub 帳號。該帳號發布本站 repository，但個人檔案沒有姓名或簡介，Wilbur 確認不會補上。其餘頁面內容不變。

---

# 2026-12-07（下午）

站內 GEO 加強。首頁、關於頁開頭與每篇指南的作者欄，用同一句定位「企業的資安幕僚，守住公司的營運與信任。」與完整職稱「元智大學資訊工程學系助理教授」（英文頁用 A cybersecurity advisor to the enterprise, safeguarding its operations and trust. 與 Assistant Professor, Department of Computer Science and Engineering, Yuan Ze University）；演講與內訓頁開頭加上講者／講師職稱。Person 結構化資料補上任職系所、M1RAGE Lab 主持人、台灣中小企業資訊安全協會名譽理事長、衛生福利部資安稽核委員，sameAs 加入 GitHub 帳號。關於頁列出四個已查閱、提到他的其他單位公開頁面。AI Agent 與勒索軟體兩篇指南標題改為讀者的原問句，並加上一覽表與一題常見問題。llms.txt 與 llms-full.txt 同步。

---

# 2026-12-07

新增中文指南「員工用 ChatGPT 等 AI 工具，會不會洩漏公司和客戶的資料？」。首頁、企業內訓頁與資安幕僚頁的常見問題補上 AI Agent 導入、勒索軟體前 24 小時與員工使用 AI 工具三題的直接回答與連結。AI Agent 與勒索軟體兩篇指南的開頭改為先給答案、並說明可找誰。OPEN LAB 2026 社群夥伴說明因活動日已過，重建後改為過去式（依既有日期邏輯）。

---

# 2026-12-03

企業內訓中英文課程紀錄補上時數標示，並加入中華軟體公會、竣盟科技與 MasterTalks。B1 與竣盟課程改為過往紀錄。

---

# 2026-12-02

企業內訓頁的中文課程紀錄，依既有內容標示合作單位、時數與對象。

---

# 2026-11-30

Add Bing Webmaster Tools verification meta tag (permanent).

---

# 2026-11-30

社群分享圖改為顯示 wilburwei.com。新增 social-card-v2.png，讓 LINE 與 Facebook 重新抓取。

---

# v4 補充：FY115 國科會計畫

新增「基於 LLM 驅動的紅隊代理攻防演練與場域模擬實戰平台」，英文為「LLM-Driven Red Team Agent Platform for Adversarial Drills and Real-World Scenario Simulation」。研究頁與 MIRAGE Lab 同步呈現，首頁研究區加入入口。執行年度標示 FY115（2026），保留原資安定位及 7 筆論文計數。

---

# v4 · 2026-09-29

以 AI 資安為主要定位，保留原首頁與專業敘事；AI 賦能轉型列為延伸服務，新增中英文專頁、流程情境、試點規劃及洽詢入口。

新增國防大學、中壢兩場、臺大三場；核對觀音、自強及亞旭，新增亞旭 AI 賦能轉型合作介紹。共 29 筆紀錄。

MIRAGE Lab 與研究頁新增通訊資安（無人機／機器人）及硬體資安（PUF）未來方向。補列 APT 會議書目與期刊版本連結，共 7 筆發表紀錄、3 項論文獎；保留 AHAF 第 36 屆／2026 及 STIE-ZTA 原作者順序。

新增頁面沿用雙語 SEO 與結構化資料，共 20 頁，原網址保留。未部署。

---

# 版本紀錄

## v3 — 2026-09-17

- 獨立建立 `wilbur-wei-website.v3`，保留 v0、v1、v2。
- 恢復 v0 首頁主張、彩色專業標籤、三種專業角色與成就版型。
- 首頁與關於頁共用 `content/profile.py`，同步角色、成果及官方人物連結。
- 依站主回覆省略 91% 與五項職務，改呈現六篇論文及三項論文獎，標示年份與獎項組成。
- 新增 SEMICON Taiwan 2025 演講 A11，保留完整中英文題名；依站主要求統一為文字卡片，不公開簡報封面。
- Person sameAs 連結元智資工教師介紹；延續全部 18 個正式網址、canonical、hreflang、sitemap、JSON-LD 與 Search Console 驗證。
- 保留 MIRAGE Lab Logo、合作公告、課程紀錄狀態、公司英文名稱與洽詢視窗。

## v2 — 2026-09-17

- 獨立交付於 `wilbur-wei-website.v2`，保留 v0 與 v1。
- 咖米演講更新為 2026 年企業內部演講，依年份重新歸入紀錄。
- 新增 `/lab/` 與 `/en/lab/`，介紹元智大學資訊工程學系 MIRAGE Lab，使用提供的原色及白色 Logo。
- 以深藍、紅、黑白色彩建立實驗室頁；首頁、關於、研究及導覽加入入口。
- 加入 Lab Organization 結構化資料及中英文 sitemap／hreflang，合計 18 頁。
- 顧問頁與首頁新增勤晁合作報導連結：`https://www.cse.yzu.edu.tw/news/announcement?id=193`。
- 狀態樣式改用 `status-*` 命名，避免與 `.record`／`.topic` 內容區塊衝突，修正過大的標籤框。
- 延續 v1.1 的站內洽詢視窗；研究合作入口使用學術信箱。

## v1.1 — 2026-09-17

- 修正預覽瀏覽器未接上郵件程式時，三個洽詢按鈕看似沒有反應的問題。
- 改為先顯示站內洽詢視窗，支援主旨／內容編輯、複製信箱／信件、Gmail 及郵件程式。
- 加入複製失敗時的手動選取備援、Escape 關閉及焦點回復；中英文服務頁同步更新。
- 靜態資源加入內容版本參數，避免舊版 JavaScript／CSS 快取影響操作。
- 增加實際點擊三種洽詢入口的回歸檢查。網站不直接寄出郵件。

## v1 — 2026-09-17

- 由單頁網站調整為 8 種頁面、16 個中英文實際網址。
- 分開演講、企業內訓及顧問入口，加入分眾說明、FAQ 與郵件詢問範本。
- 整合 22 筆演講、授課、課程設計與教材紀錄，加入搜尋及類型篩選；保留完成、排定、籌備等狀態。
- 整合 2025–2026 年 6 篇共同研究論文及 3 項論文獎，保留論文原題名和作者順序。
- 校正 Billows Tech.、EverMore Tech.、Zyell Solutions、Kamee Inc. 等名稱，區分演講、產學合作及顧問經歷。
- 加入各頁 SEO metadata、雙語 hreflang、JSON-LD、sitemap 與分享圖片；保留 Search Console 驗證標籤。
- 沿用暖白、深綠與橘色視覺方向，加入手機導覽、鍵盤焦點、跳到正文與減少動態效果支援。
- 首頁保留舊版 `#about`、`#topics`、`#achievements`、`#services`、`#cases`、`#contact` 連結位置。
- 提供可重建來源、檢查腳本及 GitHub Pages 上傳說明；未推送或部署。

資料更新時請同步重建 HTML。課程狀態不會依日期自動變更，需要依實際授課情況維護。
