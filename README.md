# Job Hunt Loop — 自動投履歷模式模板

> 把「每天掃職缺 → 提案等核准 → 量身做履歷 → 逐份投遞 → 留證據 → 對帳拒絕信」
> 這一整套流程，複製成一個任何人都能用的 repo。
>
> 核心原則只有一句話：**AI 負責準備，人才負責決定。沒有本人直接核准確切職缺，絕不送出。**

這個模板來自一套實戰跑過 100+ 份申請的流程（2026 年 9–12 月，機器人 / MLE 新畢業生求職）。
裡面沒有任何真實個人資料：所有名字、公司、職缺編號、數字都是範例，請換成你自己的。

---

## 30 秒看懂流程

```
每天 09:00 掃描
  ↓  讀完整 JD、過硬條件、去重、查拒絕紀錄
提案（proposal only，不投遞）
  ↓  你逐份看履歷、回覆核准確切清單
量身履歷（LaTeX 模板重排，1–2 頁、每頁填滿 ≥0.90）
  ↓  你再看一次 PDF
逐份投遞（瀏覽器填表，卡住就停下來回報，不盲目重試）
  ↓  每份留證據：確認文字 / ID、履歷 hash、填表答案
對帳（Gmail 拒絕信 / 確認信 vs registry，算 distinct reqs vs submission events）
```

## 先讀哪份

1. **`docs/WORKFLOW.md`** — 工作流詳解：為什麼這樣設計、每天的循環、每份職缺的狀態機、
   每週 / 每月要做什麼、例外怎麼處理、一個完整例子。**先讀這份。**
2. **`docs/SETUP.md`** — 上手步驟：Day 0 複製安裝、填資料、Day 1 第一次掃描。
3. **`PLAYBOOK.md`** — 規則本體（短版，執行時對照）。
4. **`AGENT.md`** — 給 AI 助手的操作指令。

## 目錄

| 檔案 / 資料夾 | 用途 |
|---|---|
| `docs/WORKFLOW.md` | **工作流詳解：先讀這份** — 循環圖、狀態機、每天/每週/每月、例外、例子 |
| `docs/SETUP.md` | 上手步驟：Day 0 安裝填資料、Day 1 第一次掃描、第一週檢查清單 |
| `PLAYBOOK.md` | 全部規則：硬條件、去重、拒絕規則、履歷規則、證據規則 |
| `AGENT.md` | 給 AI 助手（Muse / Codex / 任何 agent）的操作指令，照這份走 |
| `candidate_profile.example.yaml` | **你的設定檔範本**：目標職種、地點、簽證、開始日、學歷、偏好 |
| `master_resume_content.example.md` | **你的履歷素材庫範本**：只寫有證據的事實，每條標證據等級 |
| `resume/template.tex` | 你的 LaTeX 履歷模板（放你自己的，不要用別人的） |
| `scripts/build_resume.py` | 依 JD 重排履歷 → XeLaTeX 編譯 → 檢查頁數 / 每頁填滿度 / hash |
| `scripts/check_registry.py` | 去重、拒絕檢查、算總數（distinct reqs vs submission events） |
| `scripts/validate.py` | 開工檢查：模板 marker、profile 必填欄位、registry JSON 有沒有壞 |
| `scripts/status.py` | 今日儀表板：各狀態幾份、blocked 幾份、等核准的 backlog |
| `scripts/new_day.py` | 產生今天的 radar + batch 檔案（不覆蓋已有的，不動 registry） |
| `job_registry.example.json` | 申請紀錄 registry 範本 |
| `state.example.json` | 流程狀態檔範本（Application Loop State） |
| `job_radar/sources.md` | 每天掃描要看的來源清單 |
| `job_radar/radar_template.md` | 每天掃描報告範本 |
| `applications/_example_ExampleCorp_REQ0000/` | 每份申請一個資料夾的範本：audit / answers / submission note |
| `batches/batch_template.md` | 每批投遞的結果紀錄範本 |
| `docs/reconciliation.md` | Gmail 對帳方法：拒絕信怎麼找、總數怎麼算才不會錯 |
| `docs/browser-submission.md` | 瀏覽器投遞卡住時的處理：登入、CAPTCHA、擴充功能干擾 |

## 快速開始

### 1. 複製這個 repo，改成你自己的

```bash
cp -r job-hunt-loop-template ~/my-job-hunt
cd ~/my-job-hunt
cp candidate_profile.example.yaml candidate_profile.yaml
cp master_resume_content.example.md master_resume_content.md
cp job_registry.example.json job_registry.json
cp state.example.json state.json
# 把你的 LaTeX 模板存成 resume/template.tex
# （不要直接拿範例模板去投正式職缺，先換成你自己的排版）
```

`candidate_profile.yaml`、`master_resume_content.md`、`job_registry.json`、
`state.json`、`applications/`（範例除外）都已經在 `.gitignore` 裡，
**不要把真實個資推上公開 repo**。公開分享時只分享模板，自己的紀錄放 private repo 或本地。

### 2. 填好你的偏好與素材

- `candidate_profile.yaml`：目標職種排序、地點、簽證需求、開始日、學歷、年資上限、排除類別。
- `master_resume_content.md`：每個專案 / 經歷只寫你能證明的事實，標上證據等級：
  `V` 已驗證 / `U` 未驗證 / `H` 聽說 / `P` 計畫中。**P 永遠不寫成已完成。**

### 3. 每天跑一次（詳細見 `docs/WORKFLOW.md §5`）

```bash
python3 scripts/validate.py     # 開工檢查
python3 scripts/new_day.py      # 產生今天的 radar + batch 檔案
python3 scripts/status.py       # 看今天之前是什麼狀態
```

1. 掃描（見 `job_radar/sources.md`），寫 `job_radar/radar_YYYY-MM-DD.md`。
2. 提案給你自己 / 給 AI：只列通過硬條件、沒投過、沒被拒過的職缺。
3. 你核准確切清單（回覆職缺編號，一批最多 20 份）。
4. `scripts/build_resume.py` 逐份做量身履歷，你看過 PDF 再投。
5. 逐份投遞，每份在 `applications/<company>_<req>/` 留證據，更新 registry + state。
6. 每週對帳一次 Gmail（見 `docs/reconciliation.md`）。

## 什麼不做

- 不自動投遞：沒有你的直接核准，AI 只做到提案。
- 不編造：沒有 production 規模、ownership、部署、成果數字，就不寫。
- 不重投被拒絕的職缺：同一 req 被拒過就永久排除，重投前先查 registry + Gmail。
- 不追蹤等待中的申請：還在等就放著，不催、不寫信，除非你另外授權。
- 不把地址、證件、密碼、原始合約放進共享紀錄。

## 授權邊界（請照你的情況改）

預設：AI 可以幫你處理登入、CAPTCHA、準確性勾選、同意條款。
卡住時：記錄卡點、停下來回報，不盲目重試；送出結果不確定時先驗證證據，絕不自動重送。

---

*English summary: a daily-batch, approval-gated job application loop.
AI prepares tailored LaTeX resumes and proposals; a human approves the exact
requisition list before anything is submitted. Every submission leaves evidence
(confirmation text/ID, resume hash, answers) in its own folder, and Gmail
rejections are reconciled against the registry. No personal data is included —
replace all examples with your own.*
