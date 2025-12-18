"""Decision Node - 決策節點

根據觀察結果做出決策。
"""

import json
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from ..prompts.templates import DECISION_PROMPT
from ..schemas.trace import Decision


async def decision_node(state: dict[str, Any]) -> dict[str, Any]:
    """決策節點
    
    根據觀察結果做出決策。
    
    Args:
        state: 當前狀態
        
    Returns:
        更新後的狀態，包含 decision
    """
    employee_message = state.get("employee_message", "")
    observations = state.get("observations", [])
    
    if not state.get("use_llm", False):
        decision = _rule_based_decision(employee_message, observations)
    else:
        decision = await _llm_based_decision(employee_message, observations)
    
    return {
        **state,
        "decision": decision,
        "current_node": "decision",
    }


def _rule_based_decision(message: str, observations: list) -> Decision:
    """基於規則的決策"""
    rules_applied = []
    judgement_parts = []
    
    for obs in observations:
        raw_data = obs.raw_data or {}
        
        # 提取來源
        source = raw_data.get("source", "")
        if source:
            rules_applied.append(source)
        
        # 根據工具類型生成判斷
        if obs.source == "search_hr_policy":
            if raw_data.get("found"):
                judgement_parts.append(f"根據{source}，找到相關規定")
            else:
                judgement_parts.append("未找到明確規定，建議聯繫人資部門")
        
        elif obs.source == "get_leave_balance":
            if raw_data.get("found"):
                judgement_parts.append(f"假別餘額查詢成功：{raw_data.get('summary', '')}")
        
        elif obs.source == "search_benefits":
            if raw_data.get("found"):
                judgement_parts.append(f"福利資訊：{raw_data.get('title', '')}")
    
    if not judgement_parts:
        judgement_parts.append("已收集相關資訊，可回覆員工問題")
    
    return Decision(
        rules_applied=rules_applied or ["公司工作規則"],
        judgement="。".join(judgement_parts),
    )


async def _llm_based_decision(message: str, observations: list) -> Decision:
    """基於 LLM 的決策"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    
    # 格式化觀察結果
    obs_text = "\n".join([
        f"- {obs.source}: {obs.summary}"
        for obs in observations
    ])
    
    prompt = DECISION_PROMPT.format(
        employee_message=message,
        observations=obs_text,
    )
    
    messages = [
        SystemMessage(content="你是一個 HR 決策助手，請根據查詢結果做出判斷。"),
        HumanMessage(content=prompt),
    ]
    
    response = await llm.ainvoke(messages)
    
    try:
        content = response.content
        if isinstance(content, str):
            content = content.strip()
            if content.startswith("```"):
                content = content.split("\n", 1)[1]
            if content.endswith("```"):
                content = content.rsplit("```", 1)[0]
            
            data = json.loads(content)
            
            return Decision(
                rules_applied=data.get("rules_applied", []),
                judgement=data.get("judgement", ""),
            )
    except (json.JSONDecodeError, AttributeError):
        pass
    
    return _rule_based_decision(message, observations)
