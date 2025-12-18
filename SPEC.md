# 🧠 Intelligent HR Assistant Reasoning Trace System

> 可記錄策略脈絡的智能人資助理系統規格書

## 1. 專案目標（Project Goal）

本專案目標是建立一套 **智能人資助理系統**，具備以下能力：

1. 面對「**問題發散、不完整、不聚焦**」的員工提問
2. 能模擬「**資深人資專員**」的思考與處理策略
3. **完整記錄「找答案的過程」**，包含：

   * 如何收斂問題
   * 查詢了哪些資料（公司規章、請假規定、福利政策等）
   * 根據哪些規則／策略做決策
   * 最終產出回覆內容
4. 記錄內容需：

   * 可讀（給人看得懂）
   * 可稽核（非黑盒）
   * 可重播（replay / debug）
   * **不暴露 LLM 私密思維鏈（CoT）原文**

## 2. 系統設計原則（Design Principles）

### 2.1 不保存原始 Chain-of-Thought

* ❌ 不記錄 LLM 原始內部推理文字
* ✅ 改為 **「策略級（Strategy-level）」結構化紀錄**

### 2.2 ReAct 思想，但可交付

採用 ReAct（Reason + Act）精神，但轉換為：

| ReAct 原概念   | 本系統實作方式                    |
| ----------- | -------------------------- |
| Reason      | `plan` / `decision`（人可讀摘要） |
| Act         | `actions[]`（工具呼叫）          |
| Observation | `observations[]`（結果摘要）     |

## 3. 整體架構（High-level Architecture）

```text
Employee Input（員工提問）
   ↓
[Clarification Node]  ←─ 發散問題收斂
   ↓
[Hypothesis / Planning Node]
   ↓
[Action Node(s)]
   ├─ 查公司規章 / HR FAQ
   ├─ 查員工資料 / 假別餘額
   ├─ 建立申請單
   └─ 升級至人資主管
   ↓
[Decision Node]
   ↓
[Response Generator]
   ↓
Structured Trace Log + Response
```

實作建議：**LangGraph（狀態機）**

---

## 4. 核心功能需求（Functional Requirements）

### FR-1 發散問題處理

* 系統需能處理：

  * 不完整資訊
  * 情緒化描述
  * 多問題混合
* 並產出：

  * 問題假設（hypotheses）
  * 缺失欄位（missing slots）
  * 下一步澄清問題（最多 1–2 個）

---

### FR-2 資深人資專員策略建模

系統需顯式輸出：

* 本輪處理目標
* 採用的人資策略（例如：先了解情境 → 查詢規定 → 提供方案）
* 使用的依據（工作規則 / 人事管理辦法 / 勞基法 / HR FAQ）

---

### FR-3 工具行為（Actions）

支援以下標準化行為（可擴充）：

```text
SEARCH_HR_POLICY(query)           # 查詢人事規章 / 公司政策
LOOKUP_EMPLOYEE(employee_id)      # 查詢員工基本資料
GET_LEAVE_BALANCE(employee_id)    # 查詢假別餘額
GET_ATTENDANCE(employee_id, period)  # 查詢出勤紀錄
SEARCH_BENEFITS(query)            # 查詢福利資訊
CREATE_HR_REQUEST(type, summary)  # 建立人事申請單
ESCALATE_TO_HR(to, reason)        # 升級至人資主管 / HRBP
SEND_HR_NOTIFICATION(channel, template_id, variables)
```

---

### FR-4 策略軌跡完整記錄

每一次對話必須能生成完整的 **Reasoning Trace**

---

## 5. 資料結構規格（Data Schema）

### 5.1 對話 Session Schema（核心）

```json
{
  "session_id": "uuid",
  "scenario_type": "leave | attendance | salary | benefits | onboarding | offboarding | policy | others",
  "employee_profile": {
    "employee_id": "string",
    "department": "string",
    "job_level": "junior | senior | manager",
    "tenure_months": "number",
    "emotion": "anxious | confused | neutral | frustrated"
  },
  "conversation": [],
  "trace": {}
}
```

---

### 5.2 Reasoning Trace Schema（關鍵）

```json
{
  "employee_message": "string",
  "agent_state": {
    "known_facts": [],
    "unknown_facts": [],
    "hypotheses": []
  },
  "plan": {
    "goal": "本輪處理目標",
    "strategy": "採用的人資策略說明"
  },
  "actions": [
    {
      "action": "SEARCH_HR_POLICY",
      "arguments": { "query": "特休假規定" }
    }
  ],
  "observations": [
    {
      "source": "hr_policy_db",
      "summary": "依勞基法規定，到職滿6個月可享3天特休..."
    }
  ],
  "decision": {
    "rules_applied": ["勞基法第38條", "公司工作規則第12條"],
    "judgement": "員工符合請特休資格，說明可用天數與申請流程"
  },
  "response": "您目前有5天特休假可用，可透過人事系統提出申請...",
  "next_questions": []
}
```

---

## 6. Prompt 設計規格（Prompt Spec）

### 6.1 人資代理（Senior HR Agent）

**輸出必須包含以下欄位：**

1. 本輪處理目標
2. 採用策略（白話描述）
3. 使用的依據（公司規章 / 勞基法 / HR FAQ）
4. 回覆內容（親切、專業、易懂）
5. 下一步澄清問題（最多 2 個）

---

### 6.2 員工模擬器（選用）

* 有明確詢問目的（如：想請假、問薪資、查福利）
* 資訊不完整（可能不知道正確的假別名稱）
* 可能帶有情緒（如：對規定不理解而焦慮）
* 可追問／質疑／要求找主管

（可用於壓測、資料生成、HR 新人訓練）

---

## 7. 技術選型建議（Tech Stack）

### 核心

* **Python 3.10+**
* **LangGraph**：流程／狀態機
* **Pydantic**：結構化輸出
* **OpenAI / Azure OpenAI SDK**

### Observability / 記錄

* **LangSmith**（開發期 tracing / replay）
* 或 **Langfuse**（自架、評估）

### API / 服務

* **FastAPI**
* **PostgreSQL / SQLite**

---

## 8. 開發環境設定（Development Environment）

### 8.1 使用 uv 管理專案

本專案使用 **[uv](https://docs.astral.sh/uv/)** 作為 Python 套件與虛擬環境管理工具。

#### 安裝 uv

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# 或使用 Homebrew
brew install uv

# Windows
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

#### 初始化專案

```bash
# 建立專案（若尚未建立）
uv init react-trace
cd react-trace

# 指定 Python 版本
uv python pin 3.11

# 建立虛擬環境
uv venv

# 啟動虛擬環境
source .venv/bin/activate  # macOS / Linux
# .venv\Scripts\activate   # Windows
```

#### 安裝依賴

```bash
# 安裝所有依賴
uv sync

# 安裝開發依賴
uv sync --dev

# 新增套件
uv add langgraph pydantic openai

# 新增開發套件
uv add --dev pytest ruff mypy
```

---

### 8.2 專案結構（Project Structure）

```text
hr-reasoning-trace/
├── .venv/                      # 虛擬環境（git ignore）
├── .python-version             # Python 版本鎖定
├── pyproject.toml              # 專案配置與依賴
├── uv.lock                     # 依賴鎖定檔
├── README.md
├── SPEC.md                     # 本規格書
│
├── src/
│   └── hr_trace/
│       ├── __init__.py
│       ├── main.py             # 應用程式入口
│       │
│       ├── agents/             # Agent 定義
│       │   ├── __init__.py
│       │   ├── hr_agent.py     # 資深人資 Agent
│       │   └── employee_simulator.py
│       │
│       ├── nodes/              # LangGraph 節點
│       │   ├── __init__.py
│       │   ├── clarification.py
│       │   ├── planning.py
│       │   ├── action.py
│       │   ├── decision.py
│       │   └── response_generator.py
│       │
│       ├── tools/              # 工具函式
│       │   ├── __init__.py
│       │   ├── hr_policy_search.py    # 人事規章查詢
│       │   ├── employee_lookup.py     # 員工資料查詢
│       │   ├── leave_manager.py       # 請假管理
│       │   ├── benefits_search.py     # 福利查詢
│       │   └── escalation.py          # 升級處理
│       │
│       ├── schemas/            # Pydantic 資料模型
│       │   ├── __init__.py
│       │   ├── session.py
│       │   ├── trace.py
│       │   └── employee.py
│       │
│       ├── prompts/            # Prompt 模板
│       │   ├── __init__.py
│       │   └── templates.py
│       │
│       └── utils/              # 工具函式
│           ├── __init__.py
│           └── logging.py
│
├── api/                        # FastAPI 服務
│   ├── __init__.py
│   ├── main.py
│   └── routes/
│       ├── __init__.py
│       ├── chat.py
│       └── trace.py
│
├── tests/                      # 測試
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_nodes/
│   ├── test_tools/
│   └── test_scenarios/
│
├── data/                       # 資料檔案
│   ├── hr_policies/            # 人事規章
│   ├── faqs/                   # HR FAQ
│   ├── benefits/               # 福利資料
│   └── scenarios/              # 測試場景
│
└── docs/                       # 文件
    └── api.md
```

---

### 8.3 依賴套件配置（pyproject.toml）

```toml
[project]
name = "hr-reasoning-trace"
version = "0.1.0"
description = "智能人資助理推理軌跡系統 - Intelligent HR Assistant Reasoning Trace System"
readme = "README.md"
requires-python = ">=3.11"
dependencies = [
    # LLM & Agent Framework
    "langgraph>=0.2.0",
    "langchain>=0.3.0",
    "langchain-openai>=0.2.0",
    
    # Data Validation
    "pydantic>=2.0.0",
    "pydantic-settings>=2.0.0",
    
    # API
    "fastapi>=0.115.0",
    "uvicorn[standard]>=0.32.0",
    
    # Database
    "sqlalchemy>=2.0.0",
    "asyncpg>=0.30.0",           # PostgreSQL async driver
    
    # Observability
    "langsmith>=0.1.0",
    
    # Utilities
    "python-dotenv>=1.0.0",
    "httpx>=0.27.0",
    "rich>=13.0.0",              # 美化終端輸出
]

[project.optional-dependencies]
dev = [
    # Testing
    "pytest>=8.0.0",
    "pytest-asyncio>=0.24.0",
    "pytest-cov>=5.0.0",
    
    # Code Quality
    "ruff>=0.8.0",
    "mypy>=1.13.0",
    
    # Pre-commit
    "pre-commit>=4.0.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/hr_trace"]

[tool.ruff]
target-version = "py311"
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "I", "N", "W", "UP"]

[tool.mypy]
python_version = "3.11"
strict = true

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]
```

---

### 8.4 環境變數（.env）

```bash
# .env.example - 複製為 .env 並填入實際值

# OpenAI
OPENAI_API_KEY=sk-...

# Azure OpenAI（二選一）
# AZURE_OPENAI_API_KEY=...
# AZURE_OPENAI_ENDPOINT=https://xxx.openai.azure.com/

# LangSmith（選用）
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=ls-...
LANGCHAIN_PROJECT=hr-reasoning-trace

# Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/hr_trace

# App
DEBUG=true
LOG_LEVEL=INFO
```

---

### 8.5 開發指令（常用命令）

```bash
# 啟動開發環境
uv sync --dev
source .venv/bin/activate

# 執行主程式
uv run python -m hr_trace.main

# 啟動 API 服務
uv run uvicorn api.main:app --reload --port 8000

# 執行測試
uv run pytest

# 執行測試並顯示覆蓋率
uv run pytest --cov=src/hr_trace --cov-report=html

# 程式碼檢查
uv run ruff check src/
uv run ruff format src/

# 型別檢查
uv run mypy src/

# Pre-commit
uv run pre-commit install
uv run pre-commit run --all-files
```

---

## 9. 非功能需求（Non-functional Requirements）

* 可重播（Replayable）
* 可稽核（Audit-friendly）
* 可擴充（工具、策略、節點）
* 可評估（支援 RAGAS / 自定義指標）

---

## 10. 未來擴充（Future Extensions）

* 多角色 Agent（新進 HR / 資深 HR 專員 / HR 主管 / HRBP）
* 策略評分（哪種回覆策略員工滿意度高）
* 自動產生「HR 教育訓練案例庫」
* 連結企業內工作規則 / 人事管理辦法知識圖譜
* 整合請假系統、薪資系統等內部 API
* 支援多語言（中英文）回覆

---

## 11. 成功定義（Definition of Done）

* ✅ 能處理發散問題
* ✅ 能輸出清楚的策略脈絡
* ✅ 能完整記錄查詢與決策過程
* ✅ 紀錄內容可被人類理解與審核
* ✅ 不暴露私密思維鏈
