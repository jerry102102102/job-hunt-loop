# SETUP — 上手步驟

> 照這份做，半天可以跑起來。不要跳步：profile 和 master content 沒填好，
> 後面做的履歷全是錯的。

## Day 0 — 複製與安裝（約 30 分鐘）

```bash
cp -r job-hunt-loop-template ~/my-job-hunt
cd ~/my-job-hunt

cp candidate_profile.example.yaml candidate_profile.yaml
cp master_resume_content.example.md master_resume_content.md
cp job_registry.example.json job_registry.json
cp state.example.json state.json

# 依賴：XeLaTeX + Python 3
# Ubuntu / Debian：
sudo apt install texlive-xetex texlive-fonts-recommended
# macOS：
#   brew install --cask mactex   （或只裝 BasicTeX + 所需套件）
# 填滿度檢查需要 PyMuPDF（可選，沒有也能編譯，只是不自動量填滿度）：
pip install PyMuPDF
```

檢查：

```bash
python3 scripts/validate.py
# 應該顯示 template markers OK、profile OK、registry OK
# 有錯先修，不要帶著壞的設定開始提案
```

## Day 0 — 填你的資料（約 1–2 小時，最重要的一步）

### 1. `candidate_profile.yaml`

- 姓名、信箱、電話、所在地、學歷、畢業日、GPA（照成績單寫，不要換算）。
- 簽證狀態、畢業後用什麼授權、未來要不要贊助。
- 最早 / 最晚開始日、願不願意搬家。
- 目標職種排序（`priorities`）、地點優先順序、明確排除的地點。
- 排除類別（純 SWE、senior、PhD-required、clearance…）。
- 主打故事：`story_by_role_type`（例如機器人職缺用哪個專案、一般 ML 用哪個專案）。

填完問自己三個問題：

- 學歷 / 簽證 / 開始日有沒有寫錯？寫錯會導致整份申請作廢。
- 排除類別有沒有寫得太寬 / 太窄？太寬會沒職缺可投，太窄會投到不適合的。
- 授權邊界是不是你真的同意的？（AI 可不可以幫你處理登入、CAPTCHA、勾選？）

### 2. `master_resume_content.md`

- 把每個經歷 / 專案寫成 bullet，每條標證據等級 V/U/H/P。
- 數字要有來源：寫在哪裡可以查到（production dashboard、實驗紀錄、成績單）。
- **不要寫的東西**：沒做過的工具、沒證據的規模、計畫中的專案寫成已完成、
  模擬寫成實機、別人的成果寫成自己的。

### 3. `resume/template.tex`

- 把你自己的 LaTeX 模板存成這個檔名。
- 保留 marker：`%----------HEADING----------`、`%-----------SUMMARY-----------`、
  `%-----------EDUCATION-----------`、`%-----------PROJECTS-----------`、
  `%-----------EXPERIENCE-----------`、`%-----------SKILLS-----------`。
  `build_resume.py` 靠這些 marker 切段重排，少一個就會壞。
- 字體名稱保留你電腦上有的；Linux 編譯時 script 會暫時換成 metric 相同的替代字體，
  存檔的 `.tex` 不動。

### 4. 清掉範例資料

```bash
# job_registry.json：把 examplecorp 的兩筆範例刪掉，留一個空的 {}
# state.json：totals 歸零，blocked 清空
# applications/_example_ExampleCorp_REQ0000/：留著當範本，不要刪
```

## Day 1 — 第一次掃描（照 WORKFLOW.md §5 跑）

1. `python3 scripts/new_day.py` — 產生今天的 radar 和 batch 檔案。
2. 掃描、讀 JD、提案（只提案，不投遞）。
3. 核准、做履歷、看 PDF、投遞、留證據。
4. 跑 `python3 scripts/status.py`，確認今天的數字對得上。

第一次一定會卡住（登入、CAPTCHA、表單問題），這是正常的。
卡住就照 `docs/browser-submission.md` 處理，寫進 batch 結果，不要硬闖。

## 第一週 — 檢查清單

- [ ] 每天都有 radar 檔案（即使那天 0 個提案，也要寫「今日無符合職缺」）
- [ ] 每份投遞都有 `applications/<company>_<req>/` 三份文件 + PDF + hash
- [ ] Registry 和 Gmail 的數字對得上（distinct vs events 分開寫）
- [ ] 沒有重投被拒過的 req（`check_registry.py` 沒有報 EXCLUDED）
- [ ] 履歷每頁填滿 ≥0.90，沒有半空的頁面

## 常見上手問題

**Q: 我沒有 LaTeX 模板，可以先用範例模板嗎？**
A: 可以先用範例模板練習編譯流程，但正式投遞前要換成你自己的排版。
範例模板只是讓 `build_resume.py` 能跑，不是給你直接投的。

**Q: 我不是 F-1，要怎麼改簽證部分？**
A: 改 `candidate_profile.yaml` 的 `work_authorization`，照實寫。
填表答案也要跟著改，不要沿用範例的 F-1 答案。

**Q: 我不想每天掃描，可以一週掃一次嗎？**
A: 可以，把 `job_radar` 的窗口改成過去 7 天，`daily_cap` 改成你一週能處理的量。
重點是固定節奏，不要今天掃 20 份、接下來三週都不掃。

**Q: AI 助手要怎麼用這份 repo？**
A: 把 `AGENT.md` + `PLAYBOOK.md` + `docs/WORKFLOW.md` 一起給它，
它提案前會先讀 profile、master content、registry。不要只給它 README。
