# 📊 LangSmith 使用教學

> 如何透過 LangSmith 追蹤和除錯 LangGraph 應用

---

## 🖼️ 介面總覽

![LangSmith 介面總覽](langsmith_overview.png)

---

## 📍 介面區塊說明

### 1️⃣ 左側導覽列

| 區塊 | 功能 |
|------|------|
| **Tracing Projects** | 追蹤專案列表（你的專案：`hr-reasoning-trace`）|
| **Monitoring** | 監控儀表板 |
| **Datasets & Experiments** | 資料集和實驗管理 |
| **Prompts** | Prompt 版本管理 |
| **Playground** | 線上測試 LLM |
| **Settings** | 帳號和 API Key 設定 |

---

### 2️⃣ 中間：TRACE 列表

這是執行紀錄的**瀑布圖（Waterfall）**，展示 LangGraph 的完整執行流程：

```
LangGraph (總覽)
├── clarification       # 問題澄清節點
│   └── ChatOpenAI      # LLM 呼叫 (gpt-4o-mini)
├── planning            # 規劃節點
│   └── ChatOpenAI      # LLM 呼叫
├── action              # 行動節點（0.01s = 未呼叫工具）
├── decision            # 決策節點
│   └── ChatOpenAI      # LLM 呼叫
└── response_generator  # 回覆生成節點
    └── ChatOpenAI      # LLM 呼叫
```

#### 重要資訊

| 顯示 | 說明 |
|------|------|
| **17.17s** | 總執行時間 |
| **⚡ 1.4K / $0.0005** | Token 使用量 / 成本 |
| **4.90s** | 各節點執行時間 |
| **⊚ 332** | 各節點 Token 數 |

---

### 3️⃣ 右側：LangGraph 詳情

點擊任一節點後，右側顯示詳細資訊：

#### Input 區塊（輸入）

| 欄位 | 說明 | 範例 |
|------|------|------|
| **Current Node** | 目前節點 | `..` |
| **Employee Id** | 員工編號 | `E001` |
| **Employee Message** | 員工訊息 | `我想請特休，要怎麼申請？` |
| **Use Llm** | 是否使用 LLM | `true` |
| **Actions** | 執行的動作 | (展開查看) |
| **Agent State** | Agent 狀態 | (展開查看) |
| **Decision** | 決策結果 | (展開查看) |
| **Plan** | 規劃內容 | (展開查看) |

#### Output 區塊（輸出）

顯示該節點的輸出結果，包含：
- Response（回覆內容）
- Next Questions（後續問題）
- 更新後的狀態

#### 右上角資訊

| 欄位 | 說明 |
|------|------|
| **START TIME** | 開始時間 |
| **END TIME** | 結束時間 |
| **STATUS** | 執行狀態（✅ Success）|
| **TOTAL TOKENS** | Token 總數（1,356 tokens）|
| **LATENCY** | 延遲時間（17.17s）|
| **TYPE** | 類型（Chain）|

---

## 🔍 如何分析 Trace

### Step 1：找到你的專案

1. 點擊左側 **Tracing Projects**
2. 選擇 `hr-reasoning-trace`

### Step 2：查看執行列表

- 每一行是一次完整的對話處理
- 可以看到：名稱、輸入內容、狀態、Token 數

### Step 3：點擊進入詳情

點擊任一 Trace，進入瀑布圖視圖。

### Step 4：分析各節點

點擊各節點查看：

| 節點 | 觀察重點 |
|------|----------|
| **clarification** | LLM 如何理解問題？已知/未知事實正確嗎？ |
| **planning** | 規劃的目標和策略合理嗎？ |
| **action** | 呼叫了哪些工具？參數正確嗎？ |
| **decision** | 引用的規則正確嗎？判斷合理嗎？ |
| **response_generator** | 回覆內容是否專業？ |

### Step 5：查看 LLM 呼叫

點擊任一 `ChatOpenAI` 節點，可以看到：
- **Prompt**: 發送給 LLM 的完整提示詞
- **Response**: LLM 的原始回應
- **Token Usage**: 詳細的 Token 使用量

---

## 💡 實用技巧

### 1. 成本追蹤

在頂部可以看到 `$0.0005`，這是這次執行的成本。GPT-4o-mini 非常便宜！

### 2. 效能優化

觀察各節點的執行時間，找出瓶頸：
- `clarification`: 4.90s
- `planning`: 5.24s
- `decision`: 2.50s
- `response_generator`: 4.24s

### 3. 錯誤除錯

如果某個節點失敗，會顯示紅色 ❌，點擊可看到錯誤訊息。

### 4. 比較不同執行

勾選多個 Trace，點擊右上角 **Compare** 進行比較。

---

## 📱 常用操作

| 操作 | 說明 |
|------|------|
| 🔍 搜尋 | 用關鍵字篩選 Trace |
| 📅 時間篩選 | `Last 7 days` 下拉選單 |
| 🏷️ 標籤 | 用 `Traces` / `LLM` / `Runs` 篩選類型 |
| ⚡ Playground | 點擊 LLM 節點的 `Playground` 直接測試 Prompt |

---

## 🎯 總結

LangSmith 幫助你：

1. ✅ **視覺化** LangGraph 執行流程
2. ✅ **追蹤** 每個 LLM 呼叫的輸入/輸出
3. ✅ **計算** Token 使用量和成本
4. ✅ **除錯** 錯誤和效能問題
5. ✅ **比較** 不同版本的 Prompt 效果

---

*最後更新：2025-12-19*
