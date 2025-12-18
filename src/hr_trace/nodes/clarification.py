"""Clarification Node - 問題澄清節點

負責分析員工問題，識別已知/未知事實，判斷是否需要澄清。
"""

import json
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from ..prompts.templates import CLARIFICATION_PROMPT
from ..schemas.trace import AgentState


async def clarification_node(state: dict[str, Any]) -> dict[str, Any]:
    """問題澄清節點
    
    分析員工提問，提取已知事實、未知事實和假設。
    
    Args:
        state: 當前狀態，包含 employee_message
        
    Returns:
        更新後的狀態，包含 agent_state
    """
    employee_message = state.get("employee_message", "")
    
    # 如果沒有配置 LLM，使用規則式分析
    if not state.get("use_llm", False):
        agent_state = _rule_based_analysis(employee_message)
    else:
        agent_state = await _llm_based_analysis(employee_message)
    
    return {
        **state,
        "agent_state": agent_state,
        "current_node": "clarification",
    }


def _rule_based_analysis(message: str) -> AgentState:
    """基於規則的問題分析（不依賴 LLM）"""
    known_facts = []
    unknown_facts = []
    hypotheses = []
    
    # 關鍵字識別
    keywords = {
        "請假": ["假別", "天數", "日期"],
        "特休": ["年資", "特休天數"],
        "病假": ["病假天數", "診斷證明"],
        "離職": ["預告期", "交接事項"],
        "加班": ["加班時數", "加班費"],
        "薪資": ["薪資明細", "發薪日"],
        "福利": ["福利項目", "申請資格"],
    }
    
    message_lower = message.lower()
    
    # 識別主題
    for topic, related in keywords.items():
        if topic in message_lower:
            known_facts.append(f"員工詢問關於「{topic}」的問題")
            unknown_facts.extend([f"需確認：{item}" for item in related])
            hypotheses.append(f"員工可能想了解{topic}相關規定")
            break
    
    # 如果沒有識別到主題
    if not known_facts:
        known_facts.append("收到員工提問")
        unknown_facts.append("需確認具體問題類型")
        hypotheses.append("員工可能有 HR 相關問題需要協助")
    
    return AgentState(
        known_facts=known_facts,
        unknown_facts=unknown_facts,
        hypotheses=hypotheses,
    )


async def _llm_based_analysis(message: str) -> AgentState:
    """基於 LLM 的問題分析"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    
    prompt = CLARIFICATION_PROMPT.format(employee_message=message)
    
    messages = [
        SystemMessage(content="你是一個 HR 問題分析助手，請分析員工的提問。"),
        HumanMessage(content=prompt),
    ]
    
    response = await llm.ainvoke(messages)
    
    try:
        # 嘗試解析 JSON
        content = response.content
        if isinstance(content, str):
            # 移除可能的 markdown 代碼塊標記
            content = content.strip()
            if content.startswith("```"):
                content = content.split("\n", 1)[1]
            if content.endswith("```"):
                content = content.rsplit("```", 1)[0]
            
            data = json.loads(content)
            
            return AgentState(
                known_facts=data.get("known_facts", []),
                unknown_facts=data.get("unknown_facts", []),
                hypotheses=data.get("hypotheses", []),
            )
    except (json.JSONDecodeError, AttributeError):
        pass
    
    # 解析失敗時使用規則式分析
    return _rule_based_analysis(message)
