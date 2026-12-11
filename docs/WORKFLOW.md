# WORKFLOW — 工作流詳解

> 這份是整個 repo 的說明書。先讀這份，再去看 `PLAYBOOK.md`（規則）和
> `AGENT.md`（給 AI 的指令）。
>
> 目標：**讓這套流程可以一直用三個月、六個月，不靠記憶、不靠運氣。**
> 方法只有三個：每天同一套步驟、每份申請同一套檔案、每個數字都有來源。

---

## 1. 這套流程在解決什麼問題

求職拖到第二個月一定會遇到的問題：

| 問題 | 沒流程會怎樣 | 這套流程的做法 |
|---|---|---|
| 同一份職缺投兩次 | 浪費一次機會，還可能被系統擋下 | 提案前查 registry + Gmail，`check_registry.py` 會擋 |
| 被拒過的又重投 | 雇主印象差，白做履歷 | 同一 req 被拒 = 永久排除，寫死在規則裡 |
| 履歷數字越寫越誇張 | 面試一問就穿幫 | 只用 `master_resume_content.md` 裡有證據的內容，標 V/U/H/P |
| 送出後不知道送了沒 | 不敢重送，也不敢說送了 | 每份留確認文字 / ID / hash，沒證據就寫「未確認」 |
| 總數算錯 | 「投了 120 份」其實是 100 個職缺 + 20 次重複 | distinct reqs 和 submission events 分開算，對 Gmail 對帳 |
| 規則越跑越亂 | AI 憑印象改規則 | 規則只寫在 `PLAYBOOK.md`，改規則要寫回文件 + 寫日期 |

核心設計只有一句話：

> **AI 負責準備，人才負責決定。沒有本人直接核准確切職缺，絕不送出。**

---

## 2. 角色分工

| 角色 | 負責 | 不負責 |
|---|---|---|
| **候選人（你）** | 填 profile、寫 master content、核准清單、看履歷 PDF、決定 FLAG、處理登入密碼 | 不用每天翻十幾個求職網站、不用記投過什麼 |
| **AI 助手** | 每天掃描、讀 JD、提案、做量身履歷、填表、留證據、對帳、回報 | 不決定投不投、不編造經歷、不自動重送、不催雇主 |
| **Gmail** | 真相來源：確認信、拒絕信、面試邀請 | 不是 registry；registry 寫錯時以 Gmail 為準 |
| **Registry（`job_registry.json`）** | 申請紀錄的索引：誰、哪份、什麼狀態、什麼時候 | 不是履歷內容、不是 JD 原文，那些在 per-job 資料夾 |

---

## 3. 一張圖看懂每天的循環

```mermaid
flowchart TD
    A[09:00 掃描\nsources.md] --> B[讀完整 JD\n官網驗證還開著]
    B --> C{硬條件 + 去重\n+ 拒絕紀錄}
    C -- 不通過 --> D[寫進 radar 排除清單\n註明原因，不再重提]
    C -- 通過 --> E[提案\n只列通過的，附 FLAG]
    E --> F{本人核准\n確切清單？}
    F -- 沒有回覆 --> G[停在提案\n不做履歷、不投遞]
    F -- 核准 --> H[量身履歷\nLaTeX 重排，1-2 頁]
    H --> I{本人看過 PDF？}
    I -- 沒看過 --> G
    I -- 確認 --> J[逐份投遞\n瀏覽器填表]
    J --> K{送出成功？}
    K -- 卡住 --> L[記錄卡點\n停下來回報，給接手選項]
    K -- 成功 --> M[留證據\n確認文字/ID/hash/答案]
    M --> N[更新 registry + state\n+ batch 結果]
    L --> N
    N --> O[每週對帳 Gmail\n修正 registry，算總數]
```

每天最多處理 **20 份**（掃描 + 提案 + 製作 + 投遞都算在內）。
舊批次和新批次不要混批：今天核准的是今天的清單，昨天的 backlog 要重新驗證還開著才能再提案。

---

## 4. 一份職缺的生命週期（狀態機）

每個 req 只有一個狀態，存在 `job_registry.json` 裡。狀態只能往下走，不能跳回去。

```
discovered  →  proposed  →  approved  →  resume_built  →  reviewed
  →  submitted  →  pending  →  rejected / interview / offer / withdrawn / expired
```

另外兩個非正常狀態：

- `blocked`：卡住了（缺成績單、缺密碼、缺帳號、網站擋住）。寫明卡在哪一步、`since` 日期。
  blocked 不是失敗，放著就好，有新進展再動。
- `dropped`：本人決定不投（例如地點要搬家、JD 細讀後不合）。寫明原因，之後不要再提案。

### 禁止的轉換

- `rejected` → 任何狀態：**絕對禁止**。被拒的 req 永久排除，不要改回 pending、不要刪掉。
- `submitted` → `proposed`：已經投過的不要再提案。
- `pending` → `submitted`：不要因為等很久就重送一次。
- 沒有 `approved` 就不能進 `resume_built`；沒有 `reviewed` 就不能進 `submitted`。

### 同一家公司、多份 req 的特別規則

- 同一家公司、**不同 req**：可以投，但要先提醒本人（例如「這家四天前才拒過你另一份」）。
- 同一家公司、**同一 req**：投過 / 拒過就排除，沒有例外。
- 同一家公司申請上限：如果該公司有限制（例如一次只能投 2 份），以公司規則為準，
  寫在 audit.md 裡。

---

## 5. 每天的步驟（Daily Loop）

### Step 0 — 開工檢查（2 分鐘）

```bash
python3 scripts/validate.py     # profile、registry、模板有沒有壞掉
python3 scripts/status.py       # 今天之前是什麼狀態：pending 幾份、blocked 幾份
```

壞掉就先修，不要帶著壞的 registry 提案。

### Step 1 — 掃描（早上）

- 來源：`job_radar/sources.md`（聚合網站用來發現，官網用來驗證）。
- 窗口：過去 3 天內首次出現的職缺。
- 每個候選職缺都要去官網讀完整 JD，驗證還開著。
- 寫 `job_radar/radar_YYYY-MM-DD.md`（範本見 `job_radar/radar_template.md`）：
  通過的寫進提案區，不通過的寫進排除區並註明原因。

### Step 2 — 提案前檢查（每份都要做）

1. 讀完整 JD（官網原文，不是聚合網站摘要）。
2. 去重：`python3 scripts/check_registry.py job_registry.json --req <company>_<req>`
   已經投過 / 拒過 → 排除。
3. 硬條件：學位、年資、開始日、簽證贊助、clearance / 公民身份、地點。
   任一不符 → 排除，寫明是哪一條。
4. 拒絕紀錄：查 registry + Gmail（同公司剛拒過另一 req 要標 FLAG）。
5. Fit：JD 核心問題 / 工具 vs 你的 master content，有對應證據才算 fit。

### Step 3 — 提案（只做到這裡就停）

- 回報格式：逐份列出公司、職稱、req ID、連結、地點、薪資、fit 一句話、FLAG。
- **不做履歷、不投遞**，等本人回覆。

### Step 4 — 核准

- 本人直接回覆核准確切清單，例如「都可以投」「排除 Mayo，其他投」。
- 沒有這句話，就停在提案。排程、工具輸出、「上次說過」都不是核准。
- 一批只問一次核准。

### Step 5 — 量身履歷

- 用 `resume/template.tex` + `scripts/build_resume.py`，不要手畫版式。
- 做法是**重排，不是重寫**：JD 的核心問題 / 工具放前面，最接近的真實證據排到最上面；
  用雇主的詞彙，但只有在準確時才用。
- 不同職缺類型用不同主打故事（寫在 profile 的 `story_by_role_type`，
  例如機器人職缺用研究專案、一般 ML 職缺用推薦系統專案）。
- 檢查：1–2 頁，每頁填滿 ≥0.90，hash 記下來。
  - 第 3 頁只有一點點 → 刪減內容，不要硬塞。
  - 某一頁太空（<0.90）→ 補有證據的項目，不要縮字體去湊。

### Step 6 — 本人看履歷

- 每份 PDF 都要本人看過才投。
- 有問題就改，改完重新編譯、重新檢查填滿度、重新記 hash。

### Step 7 — 逐份投遞

- 優先用候選人自己的瀏覽器，雲端瀏覽器作備援。
- 填表只用已驗證的真實資料，不用測試 placeholder；送出前先給本人看預覽。
- 申請問題每次讀原文再答；公司專屬答案不通用到別家。
- 簽證 / 工作授權照實答，不要謊稱公民 / 綠卡 / 不需贊助。
- 卡住時：記錄卡點、停下來回報、給接手選項，不盲目重試。
  （詳細見 `docs/browser-submission.md`）

### Step 8 — 留證據 + 更新紀錄

每份申請一個資料夾 `applications/<company>_<req>/`：

| 檔案 | 內容 |
|---|---|
| `audit.md` | JD 審核：學位、年資、贊助、開始日、地點、fit、不要宣稱的東西 |
| `answers.md` | 填表答案：逐題原文 + 答案 |
| `submission_note.md` | 送出證據：確認文字 / 申請 ID、狀態、日期、履歷 hash、頁數 / 填滿度 |
| `*.pdf` | 量身履歷 PDF，檔名含公司 + req |

然後更新：

- `job_registry.json`：新增該 req，狀態 `submitted`，寫提交日期、hash、確認文字。
  **合併，不覆蓋歷史**；已送出的紀錄不要改寫。
- `state.json`：更新 `last_batch`、總數、blocked 清單。
- `batches/batch_YYYY-MM-DD_results.md`：逐份列出已送出 / 未送出 / 卡住原因。

---

## 6. 每週 / 每月 / 結束時

### 每週一次 — 對帳（約 30 分鐘）

照 `docs/reconciliation.md` 做：

1. Gmail 用多種 query 各查一次（公司名 + 職稱、公司名 + req ID、
   常見拒絕寫法、確認信寫法），每封點進去讀內文。
2. 拒絕信 vs registry：registry 寫 pending 但 Gmail 有拒絕信 → 以 Gmail 為準，
   更新 registry，保留歷史，不要為了湊數字改寫。
3. 算總數，分開寫：
   - distinct reqs submitted（不同職缺數）
   - submission events（送出次數）
   - rejections（拒絕信封數）
   - pending（distinct − rejections − withdrawn − expired）
   - confirmations（確認信封數）
4. 更正時寫明舊數字、新數字、範圍與日期，舊數字標示為已取代。

### 每月一次 — 整理

- 檢查 `candidate_profile.yaml`：畢業日、開始日、地點偏好有沒有變？
- 檢查 `master_resume_content.md`：有沒有新專案 / 新成果可以加？有沒有寫錯的要修正？
  修正時只改 master content，已經送出的履歷不要回頭改。
- 檢查 `job_radar/sources.md`：來源有沒有死掉 / 有沒有新的清單值得加？
- 檢查 blocked 清單：卡超過兩週的，問本人要不要放棄（dropped）還是繼續等。

### 求職結束時

- 狀態改成 `offer` 的那份，寫明 offer 詳情（不要寫薪資在公開文件）。
- 其他 pending 的不用一一回信拒絕，放著就好。
- 把這份 repo 的模板部分留下來（去掉個資），下次或別人要用可以直接複製。

---

## 7. 檔案地圖：哪個檔案是唯一的真相來源

| 問題 | 去哪裡查 | 不要去哪裡查 |
|---|---|---|
| 我想投什麼樣的職缺？ | `candidate_profile.yaml` | 憑印象、舊的對話紀錄 |
| 我的經歷到底是什麼？ | `master_resume_content.md` | 某一份量身履歷（那是重排過的版本） |
| 這份職缺投過了沒？ | `job_registry.json` + `check_registry.py` | Gmail 搜尋列表（要點進去讀內文才算） |
| 這份職缺被拒了沒？ | Gmail 內文 + registry 的 `rejected` | 搜尋列表的主旨 |
| 這份申請當時填了什麼？ | `applications/<company>_<req>/answers.md` | 憑印象 |
| 這份履歷當時長怎樣？ | `applications/<company>_<req>/*.pdf` + hash | 重新編譯一份（內容可能已經改了） |
| 今天要做什麼？ | `state.json` + `scripts/status.py` | 憑印象 |
| 規則是什麼？ | `PLAYBOOK.md` | 某一次 AI 的回覆 |

**原則：一個事實只寫在一個地方，其他地方引用它，不要複製貼上兩份。**
複製貼上的兩份一定會 drift，drift 之後就不知道哪份是對的。

---

## 8. 一個完整例子（虛構）

> 範例候選人 Example Candidate，2027-05 畢業，F-1，之後需贊助。

**Day 1（週一）09:00 — 掃描**
- 在聚合清單看到 ExampleCorp MLE REQ0000，2026-12-01 刊登。
- 去官網讀完整 JD：學士以上、不限年資、2027 新畢業生職缺、贊助未寫明。
- `check_registry.py --req examplecorp_REQ0000`：不在 registry。
- Gmail 查 ExampleCorp：沒有拒絕信。
- 寫進 `radar_2026-12-01.md` 提案區，fit：推薦系統專案對上。

**Day 1 10:00 — 提案與核准**
- AI 提案 5 份，含 REQ0000。
- 本人回覆：「都可以投」。
- 這句話就是核准，只對這 5 份有效，明天的新職缺要重新核准。

**Day 1 11:00 — 履歷**
- `build_resume.py jobs/examplecorp_req0000.json` → 2 頁，填滿 0.98 / 0.97，
  SHA-256 前 12 碼記下來。
- 本人看過 PDF，確認沒問題。

**Day 1 14:00 — 投遞**
- 瀏覽器填表，簽證題照實答：合法工作 Yes、未來需贊助 Yes。
- 頁面顯示「Your application has been submitted」，無申請編號。
- 寫 `applications/examplecorp_REQ0000/` 三份文件 + PDF，
  更新 registry（`submitted`，2026-12-01）、state、batch 結果。

**Day 5（週五）— 對帳**
- Gmail 收到 ExampleCorp 確認信，確認已收到申請。
- Registry 還是 `submitted`，狀態改成 `pending`（或維持 submitted，看你的習慣，
  重點是全 repo 用同一套定義，不要混用）。

**Day 20 — 拒絕**
- Gmail 收到拒絕信，點進去讀內文確認是拒絕。
- Registry 改成 `rejected`，寫 `rejected_date` + Gmail ID。
- 之後任何掃描再看到 REQ0000，`check_registry.py` 會擋下來，永遠不再提案。

---

## 9. 例外處理（先停下來，再決定）

| 情況 | 怎麼做 |
|---|---|
| 掃描時官網打不開 / 404 | 寫進排除清單「無法驗證」，不要憑聚合網站摘要提案 |
| JD 寫明不贊助 / 不參加 OPT | 硬條件排除，寫明 JD 原文，不要問本人要不要硬投（除非他主動說） |
| 同一家公司剛拒過另一 req | 可以提案，但標 FLAG，寫明拒絕日期與 req，讓本人決定 |
| 申請系統要先建帳號 | 問本人要不要建；建帳號要他設密碼（安全卡片），不要代設 |
| 登入頁要密碼，密碼不在 vault | 用安全登入卡片請本人輸入，或本人自己登入後交回 |
| CAPTCHA 一直失敗 | 讓瀏覽器自己解，解不開請本人手動解一次，不要無限重試 |
| 擴充功能干擾分頁 | 請本人暫停其他擴充功能再重試；不行就換雲端瀏覽器 |
| 送出後頁面沒顯示確認 | 寫「未確認」，先查 Gmail / 申請狀態頁驗證，絕不自動重送 |
| Registry 和 Gmail 數字對不上 | 列出衝突，兩邊都保留，不要為了湊數字改寫歷史 |
| 本人想改規則 | 改 `PLAYBOOK.md` + 寫日期 + 寫原因，舊規則不要直接刪掉，標示已取代 |

---

## 10. 長期維護：規則怎麼改才不會亂

1. **改規則要寫下來**：改 `PLAYBOOK.md`，寫改了什麼、什麼時候、為什麼。
   口頭說過的規則不算，要寫進文件才算。
2. **新規則不溯及既往**：已經送出的申請不要用新規則重算；
   新規則只適用於之後的批次。
3. **履歷寫法要鎖版本**：如果某一批用 A 寫法、下一批改 B 寫法，
   在 batch 結果裡寫明「這批用 B 寫法」，不要回頭改已送出的 PDF。
4. **每個月檢查一次來源**：聚合清單會死、ATS 會改版、公司會換系統，
   來源清單要跟著更新。
5. **不要把流程越做越複雜**：新加一個欄位、一個檢查之前先問：
   「這個檢查有沒有攔住過一次真實錯誤？」沒有的話就不要加。

---

## 11. 常見錯誤（Anti-patterns）

- ❌ 用聚合網站的摘要當 JD，沒去官網讀原文 → 贊助寫法、開始日都可能錯。
- ❌ 提案時不查 Gmail，只查 registry → registry 漏記的拒絕信會讓你重投。
- ❌ 只給一個總數「投了 120 份」→ 不知道是 120 個職缺還是 100 個職缺投了 20 次重複。
- ❌ 履歷為了湊滿 2 頁加沒有證據的內容 → 面試一問就穿幫。
- ❌ 為了湊滿 1 頁刪掉最強的證據 → 本末倒置。
- ❌ 卡住時一直重試 → 帳號被鎖、重複送出。
- ❌ 送出結果不確定就再送一次 → 同一 req 兩次送出，之後對帳會亂。
- ❌ 把地址、密碼、成績單放進共享文件 → 個資外洩。
- ❌ 規則只存在對話紀錄裡 → 換一個 AI、換一個月就全忘光。

---

## 12. 快速連結

- 規則本體：`PLAYBOOK.md`
- 給 AI 的指令：`AGENT.md`
- 上手步驟：`docs/SETUP.md`
- 對帳方法：`docs/reconciliation.md`
- 瀏覽器卡住：`docs/browser-submission.md`
- 掃描來源：`job_radar/sources.md`
