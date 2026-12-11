# Master Resume Content — 範本

> 你的履歷素材庫。量身履歷只從這裡取材，不憑空寫。
> 每條 bullet 後面標證據等級：
> `V` 已驗證（有 code / 成果 / 成績單可佐證）
> `U` 未驗證（你記得有做過，但還沒核對）
> `H` 聽說（別人說的、不要寫進履歷）
> `P` 計畫中（永遠不寫成已完成）
>
> 數字、規模、成果都要有來源。沒有來源的數字不要寫。
> 複製成 `master_resume_content.md` 後，全部換成你自己的經歷。

## 候選人

- 姓名：範例候選人 / Example Candidate
- 學歷：Example University, M.S. Robotics, 預計 2027-05 畢業；B.S. Computer Science
- 技能：Python, C/C++, PyTorch, ROS2（依你的實際技能寫）

## 經歷（Experience）

### Example Company — Software Engineer Intern, 2025-06 – 2025-08 [V]

- Built an event-driven Python pipeline processing X events per day with
  replay/backfill, idempotent updates, alerting, and regression tests. [V]
  - 數字來源：______（填：production dashboard / log / 主管確認）
- Implemented a DQN recommender robust to data drift and cold-start,
  evaluated with production A/B tests. [V]
  - 成果數字：______（只有 A/B 測試有紀錄的才寫，例如 CTR +__%）

### Example University — Teaching Assistant, Fall 2026 [V]

- Designed a ROS2/Gazebo navigation test environment with camera, LiDAR,
  and odometry interfaces. [V]
- Built an independent evaluator measuring completion, collisions,
  path length, and runtime. [V]

## 專案（Projects）

### Research Project — 範例：Sample-Efficient RL（研究專案）[V]

- 把任務寫成一串物理事件鏈，用 chain rule 求 event gradient，
  當作 PPO 的 auxiliary loss。 [V]
- 在 5 個任務上比較：同樣的事件知識當 reward vs 當 gradient 的成本差異。 [V]
  - 數字：______（填：實驗紀錄、論文草稿、repro 數據）

### Robot Project — 範例：Learned Manipulation Stack [V]

- 分層架構：語意意圖 / 學到的 manipulation skill / 確定性執行分開，
  語言模型輸出不直接發 raw joint command。 [V]
- 用 Diffusion Policy / DAgger 訓練 tray transport，deterministic pipeline
  在 __/__ 個 registered case 上通過。 [V]

### Recommender Project — 範例：DQN 推薦系統 [V]

- DQN-style 推薦控制器：replay buffer、target network、epsilon exploration，
  每小時用點擊回饋更新。 [V]

## 技能（Skills）

- Programming: Python, C/C++, SQL（照實寫）
- Robotics: ROS2, Gazebo, MuJoCo（照實寫）
- ML: PyTorch, PPO / DQN, imitation learning（照實寫）
- Tools: Linux, Docker, Git（照實寫）

## 不要寫的東西

- 沒有做過的工具 / 框架（例如：沒用過就不要寫 Azure OpenAI、MCP、ServiceNow）
- 沒有證據的 production 規模、用戶數、營收影響
- 計畫中的專案寫成已完成
- 把模擬機器人寫成實機、把別人的成果寫成自己的
