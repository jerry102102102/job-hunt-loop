# Reconciliation — Gmail 對帳方法

> Registry 會過期、會漏記。Gmail 是最接近真相的來源，
> 但 Gmail 搜尋一次只會回部分結果，query 寫法不同會漏掉不同信。
> 所以：**多種 query 各查一次，兩次獨立 pass，數字對不上就說對不上。**

## 每週對帳流程

1. 讀 `job_registry.json`，列出目前 `submitted / pending` 的全部 req。
2. 用下面 query 各查一次 Gmail（確認信 + 拒絕信分開查）：
   - 公司名 + 職稱
   - 公司名 + req ID
   - `"thank you for your interest"` + 公司名
   - `"unfortunately"` / `"not moving forward"` / `"we have decided"` + 公司名
   - `"application received"` / `"application submitted"` + 公司名
   - 職稱的同義寫法（例如 MLE / Machine Learning Engineer / ML Engineer 都查）
3. 每封信點進去讀內文，不要只看主旨或搜尋列表。
   主旨像確認信、內文是拒絕的情況是真實發生過的。
4. 對照 registry：每封拒絕信都要有對應的 req；
   registry 寫 pending 但 Gmail 有拒絕信 → 以 Gmail 為準，更新 registry，保留歷史。
5. 算總數，分開寫：
   - **distinct reqs submitted**：不同職缺數
   - **submission events**：送出次數（同一 req 投兩次就算 2 次）
   - **rejections**：拒絕信封數（以 Gmail 內文為準）
   - **pending**：distinct reqs − rejections − withdrawn − expired
   - **confirmations**：確認信封數
6. 數字更正時：寫明舊數字、新數字、範圍與日期，舊數字標示為已取代，不要偷改。

## 常見漏查原因

- 拒絕信的寫法有很多種：`unfortunately`、`not selected`、`moving forward with other candidates`、
  `after careful consideration`、`we regret to inform you`……只查一種會漏。
- 同一家公司多個 req：拒絕信可能只寫職稱不寫 req ID，要對職稱 + 日期去認。
- 確認信可能沒有申請編號：沒有編號不代表沒送出，以頁面確認文字 + Gmail 確認信為準。
- 面試邀請 ≠ offer；面試後被拒要另外記（面試日期、輪次）。

## Registry 寫入規則

- 合併，不覆蓋歷史；已送出的紀錄不要改寫。
- 被拒的 req：`status: rejected`，寫 `rejected_date` + Gmail ID，之後絕不再投。
- 同一 req 投兩次是異常：要在 per-job 資料夾寫明兩次日期與原因，
  之後提案時 `check_registry.py` 會擋下來。
