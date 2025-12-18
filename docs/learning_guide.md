# 🧠 HR Reasoning Trace System 學習指南

> 從零開始理解 ReAct 推理軌跡系統

---

## 📚 目錄

1. [系統概念](#1-系統概念)
2. [ReAct 模式解釋](#2-react-模式解釋)
3. [執行流程](#3-執行流程)
4. [程式碼解析](#4-程式碼解析)
5. [實際執行結果](#5-實際執行結果)
6. [LangSmith 追蹤](#6-langsmith-追蹤)

---

## 1. 系統概念

### 為什麼需要推理軌跡？

傳統的 AI 對話系統是「黑盒子」：

```
員工提問 → [黑盒子] → AI 回覆
```

我們的系統是「白盒子」，完整記錄決策過程：

```
員工提問 → [澄清] → [規劃] → [行動] → [決策] → [回覆]
              ↓        ↓        ↓        ↓        ↓
           記錄     記錄     記錄     記錄     記錄
                    ↓
              推理軌跡 (Reasoning Trace)
```

### 核心價值

| 特性 | 說明 |
|------|------|
| 可讀 | 人類可以理解 AI 的決策過程 |
| 可稽核 | 可以追溯每個決定的依據 |
| 可重播 | 可以重現某次對話的處理過程 |
| 不暴露 | 不記錄 LLM 原始思維鏈 |

---

## 2. ReAct 模式解釋

**ReAct = Reason + Act**

這是一種讓 AI 「先思考再行動」的設計模式。

### 對照表

| ReAct 概念 | 本系統實作 | 說明 |
|------------|-----------|------|
| Reason | `plan` / `decision` | 策略級摘要，人可讀 |
| Act | `actions[]` | 工具呼叫（查規章、查餘額等）|
| Observation | `observations[]` | 工具執行結果摘要 |

### 圖解

```
         ┌─────────────────────────────────────────┐
         │              ReAct 循環                  │
         └─────────────────────────────────────────┘
                           │
    ┌──────────────────────┼──────────────────────┐
    │                      ↓                      │
    │  ┌─────────┐   ┌─────────┐   ┌─────────┐   │
    │  │ Reason  │ → │   Act   │ → │ Observe │   │
    │  │ (思考)  │   │ (行動)  │   │ (觀察)  │   │
    │  └─────────┘   └─────────┘   └─────────┘   │
    │       ↑                            │        │
    │       └────────────────────────────┘        │
    │              (循環直到完成)                  │
    └─────────────────────────────────────────────┘
```

---

## 3. 執行流程

### LangGraph 狀態機

```python
# src/hr_trace/agents/hr_agent.py

workflow = StateGraph(HRAgentState)

# 添加節點
workflow.add_node("clarification", clarification_node)  # 問題澄清
workflow.add_node("planning", planning_node)            # 規劃
workflow.add_node("action", action_node)                # 行動
workflow.add_node("decision", decision_node)            # 決策
workflow.add_node("response_generator", response_generator_node)  # 回覆

# 設定流程
workflow.set_entry_point("clarification")
workflow.add_edge("clarification", "planning")
workflow.add_edge("planning", "action")
workflow.add_edge("action", "decision")
workflow.add_edge("decision", "response_generator")
workflow.add_edge("response_generator", END)
```

### 流程圖

```
┌──────────────┐
│ 員工提問      │
└──────┬───────┘
       ↓
┌──────────────┐     ┌─────────────────────────────────┐
│ Clarification │────→│ 識別：已知事實、未知事實、假設   │
└──────┬───────┘     └─────────────────────────────────┘
       ↓
┌──────────────┐     ┌─────────────────────────────────┐
│   Planning   │────→│ 制定：處理目標、採用策略          │
└──────┬───────┘     └─────────────────────────────────┘
       ↓
┌──────────────┐     ┌─────────────────────────────────┐
│    Action    │────→│ 執行：工具呼叫（查規章、查餘額）  │
└──────┬───────┘     └─────────────────────────────────┘
       ↓
┌──────────────┐     ┌─────────────────────────────────┐
│   Decision   │────→│ 決策：適用規則、判斷說明          │
└──────┬───────┘     └─────────────────────────────────┘
       ↓
┌──────────────┐     ┌─────────────────────────────────┐
│   Response   │────→│ 輸出：給員工的回覆               │
└──────┬───────┘     └─────────────────────────────────┘
       ↓
┌──────────────┐
│ 推理軌跡 JSON │
└──────────────┘
```

---

## 4. 程式碼解析

### 4.1 資料模型 (Pydantic Schema)

```python
# src/hr_trace/schemas/trace.py

class ReasoningTrace(BaseModel):
    """推理軌跡 - 記錄 AI 的決策過程"""
    
    employee_message: str       # 員工原始訊息
    
    agent_state: AgentState     # 狀態：已知/未知事實、假設
    plan: Plan                  # 規劃：目標、策略
    actions: list[Action]       # 行動：工具呼叫
    observations: list[Observation]  # 觀察：結果摘要
    decision: Decision          # 決策：規則、判斷
    
    response: str               # 給員工的回覆
    next_questions: list[str]   # 後續問題
```

### 4.2 工具定義 (LangChain Tool)

```python
# src/hr_trace/tools/hr_policy_search.py

from langchain_core.tools import tool

@tool
def search_hr_policy(query: str) -> dict:
    """查詢人事規章
    
    Args:
        query: 查詢關鍵字，例如：特休、病假、加班
    """
    # 查詢邏輯...
    return {
        "found": True,
        "title": "特休假規定",
        "source": "勞基法第38條",
        "content": "...",
    }
```

### 4.3 LangGraph 節點

```python
# src/hr_trace/nodes/clarification.py

async def clarification_node(state: dict) -> dict:
    """問題澄清節點"""
    
    employee_message = state["employee_message"]
    
    # 分析問題（規則式或 LLM）
    agent_state = AgentState(
        known_facts=["員工希望請特休"],
        unknown_facts=["年資", "特休天數"],
        hypotheses=["員工可能不清楚申請流程"],
    )
    
    return {
        **state,
        "agent_state": agent_state,
    }
```

---

## 5. 實際執行結果

### 執行時間：2025-12-19 02:08

### 問題 1：「我想請特休，要怎麼申請？」

#### 推理軌跡

```json
{
  "agent_state": {
    "known_facts": ["員工希望請特休", "員工不清楚申請流程"],
    "hypotheses": ["員工可能不清楚特休的申請條件", "員工可能需要知道申請的截止日期"]
  },
  "plan": {
    "goal": "讓員工清楚特休的申請流程及相關條件",
    "strategy": "提供員工特休的申請流程說明，包括申請條件、所需文件"
  },
  "decision": {
    "rules_applied": ["公司特休假申請流程", "員工手冊第5章"]
  }
}
```

#### HR 回覆

> 親愛的員工您好，感謝您的提問！根據我們公司員工手冊第5章及特休假申請流程的相關規定，您需要提前填寫特休假申請表，並將其提交給您的直屬主管進行審核。主管審核後，會將申請表轉交給人力資源部門進行最終確認。

---

### 問題 2：「公司有什麼福利？」

#### 推理軌跡

```json
{
  "agent_state": {
    "known_facts": ["員工對公司福利感興趣", "公司可能提供多種福利"],
    "hypotheses": ["員工可能希望了解健康保險、退休計劃等具體福利", "員工可能在考慮加入公司時對福利的影響"]
  },
  "plan": {
    "goal": "提供員工全面的公司福利資訊",
    "strategy": "整理並更新公司福利清單，包含健康保險、退休計劃、假期政策"
  },
  "decision": {
    "rules_applied": ["勞動基準法第14條", "公司內部福利政策"]
  }
}
```

#### HR 回覆

> 根據勞動基準法第14條及我們公司的內部福利政策，您在公司享有的福利包括但不限於年假、健康保險、退休金計劃以及員工培訓等。

---

## 6. LangSmith 追蹤

### 什麼是 LangSmith？

LangSmith 是 LangChain 官方的追蹤和除錯平台，可以：

- 📊 視覺化 LLM 呼叫流程
- 🔍 追蹤每個節點的輸入/輸出
- 💰 計算 token 使用量和成本
- 📝 記錄歷史執行紀錄

### 設定方式

```bash
# .env
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=lsv2_pt_xxxx  # 從 smith.langchain.com 取得
LANGCHAIN_PROJECT=hr-reasoning-trace
```

### 查看追蹤

1. 登入 [smith.langchain.com](https://smith.langchain.com)
2. 選擇專案 `hr-reasoning-trace`
3. 點擊任一 Trace 查看詳細執行過程

---

## 📖 延伸學習

- [LangGraph 官方文件](https://langchain-ai.github.io/langgraph/)
- [ReAct 論文](https://arxiv.org/abs/2210.03629)
- [LangSmith 文件](https://docs.smith.langchain.com)

---

*最後更新：2025-12-19*
