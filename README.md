# 🧠 HR Reasoning Trace System

> 智能人資助理推理軌跡系統 - Intelligent HR Assistant Reasoning Trace System

可記錄策略脈絡的智能人資助理，基於 **LangGraph** 實作 **ReAct** 模式，讓 AI 的決策過程透明可稽核。

---

## ✨ 特色

- 🎯 **可追蹤** - 完整記錄 AI 的推理過程
- 📋 **可稽核** - 每個決定都有規則依據
- 🔄 **可重播** - 支援 replay 和 debug
- 🔒 **隱私安全** - 不暴露 LLM 原始思維鏈

---

## 🚀 快速開始

### 環境需求

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) 套件管理器

### 安裝

```bash
# 安裝依賴
uv sync

# 複製環境變數範本
cp .env.example .env
# 編輯 .env 填入 OPENAI_API_KEY（可選）
```

### 執行示範

```bash
# CLI 示範（規則式，不需 API Key）
uv run python -m hr_trace demo

# 啟動 API 服務
uv run uvicorn api.main:app --reload --port 8000
# 開啟 http://localhost:8000/docs
```

---

## 📁 專案結構

```
hr-reasoning-trace/
├── src/hr_trace/          # 核心程式碼
│   ├── agents/            # HRAgent, EmployeeSimulator
│   ├── nodes/             # LangGraph 節點（5 個）
│   ├── tools/             # 工具函式（5 個）
│   ├── schemas/           # Pydantic 資料模型
│   └── prompts/           # Prompt 模板
├── api/                   # FastAPI 服務
├── docs/                  # 📚 學習文件
│   ├── learning_guide.md  # 系統學習指南
│   └── langsmith_tutorial.md  # LangSmith 教學
├── tests/                 # 測試
└── data/                  # 資料檔案
```

---

## 🔄 ReAct 流程

```
員工提問 → [澄清] → [規劃] → [行動] → [決策] → [回覆]
              ↓        ↓        ↓        ↓        ↓
           識別事實  制定策略  執行工具  做判斷   生成回覆
                              ↓
                    📋 推理軌跡 (Reasoning Trace)
```

### 推理軌跡範例

```json
{
  "employee_message": "我想請特休",
  "agent_state": {
    "known_facts": ["員工希望請特休"],
    "hypotheses": ["員工可能不清楚申請流程"]
  },
  "plan": {
    "goal": "協助員工了解特休假申請",
    "strategy": "查詢特休假規定和餘額"
  },
  "actions": [{"action": "search_hr_policy", "arguments": {"query": "特休"}}],
  "decision": {
    "rules_applied": ["勞基法第38條"],
    "judgement": "根據規定說明特休天數"
  },
  "response": "您好！關於特休假..."
}
```

---

## 📡 API 端點

| 端點 | 方法 | 說明 |
|------|------|------|
| `/api/chat/` | POST | 對話處理 |
| `/api/chat/{session_id}/history` | GET | 對話歷史 |
| `/api/trace/{session_id}` | GET | 推理軌跡列表 |
| `/api/trace/{session_id}/{trace_id}/json` | GET | 匯出軌跡 |

### 範例

```bash
curl -X POST http://localhost:8000/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{"message": "我想請特休", "use_llm": true}'
```

---

## 🛠️ 支援的 HR 工具

| 工具 | 功能 |
|------|------|
| `search_hr_policy` | 查詢人事規章（特休、病假、離職等）|
| `get_leave_balance` | 查詢假別餘額 |
| `lookup_employee` | 查詢員工資料 |
| `search_benefits` | 查詢公司福利 |
| `escalate_to_hr` | 升級至人資主管 |

---

## 📊 LangSmith 追蹤（選用）

設定 LangSmith 可視覺化 LLM 呼叫：

```bash
# .env
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=lsv2_pt_xxx
LANGCHAIN_PROJECT=hr-reasoning-trace
```

詳見 [docs/langsmith_tutorial.md](docs/langsmith_tutorial.md)

---

## 📚 學習資源

- [學習指南](docs/learning_guide.md) - 從零理解 ReAct 推理軌跡
- [LangSmith 教學](docs/langsmith_tutorial.md) - 追蹤平台使用說明
- [系統規格書](SPEC.md) - 完整技術規格

---

## 🧪 開發指令

```bash
# 程式碼檢查
uv run ruff check src/

# 格式化
uv run ruff format src/

# 型別檢查
uv run mypy src/

# 執行測試
uv run pytest
```

---

## 📄 授權

MIT License

---

*Built with ❤️ using LangGraph + FastAPI*
