"""Response Generator Node - 回覆生成節點

根據決策結果生成給員工的回覆。
"""

import json
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from ..prompts.templates import RESPONSE_PROMPT


async def response_generator_node(state: dict[str, Any]) -> dict[str, Any]:
    """回覆生成節點
    
    根據決策結果生成給員工的回覆。
    
    Args:
        state: 當前狀態
        
    Returns:
        更新後的狀態，包含 response 和 next_questions
    """
    employee_message = state.get("employee_message", "")
    decision = state.get("decision")
    observations = state.get("observations", [])
    
    if not state.get("use_llm", False):
        response, next_questions = _rule_based_response(
            employee_message, decision, observations
        )
    else:
        response, next_questions = await _llm_based_response(
            employee_message, decision, observations
        )
    
    return {
        **state,
        "response": response,
        "next_questions": next_questions,
        "current_node": "response_generator",
    }


def _rule_based_response(
    message: str,
    decision: Any,
    observations: list,
) -> tuple[str, list[str]]:
    """基於規則的回覆生成"""
    response_parts = []
    next_questions = []
    
    # 開頭問候
    response_parts.append("您好！感謝您的詢問。")
    
    # 根據觀察結果組織回覆
    for obs in observations:
        raw_data = obs.raw_data or {}
        
        if obs.source == "search_hr_policy" and raw_data.get("found"):
            content = raw_data.get("content", "")
            source = raw_data.get("source", "")
            if content:
                response_parts.append(f"\n\n關於您的問題，根據{source}規定：")
                response_parts.append(content[:500])  # 限制長度
        
        elif obs.source == "get_leave_balance" and raw_data.get("found"):
            response_parts.append(f"\n\n您目前的假別餘額：{raw_data.get('summary', '')}")
        
        elif obs.source == "search_benefits" and raw_data.get("found"):
            content = raw_data.get("content", "")
            eligibility = raw_data.get("eligibility", "")
            if content:
                response_parts.append(f"\n\n{raw_data.get('title', '')}：")
                response_parts.append(f"適用對象：{eligibility}")
                response_parts.append(content[:500])
    
    # 如果沒有找到資料
    if len(response_parts) == 1:
        response_parts.append("\n\n抱歉，我目前無法找到完整的相關資訊。建議您直接聯繫人資部門 (hr@company.com) 進一步諮詢。")
    else:
        response_parts.append("\n\n如有其他問題，歡迎隨時詢問！")
        
        # 添加可能的後續問題
        message_lower = message.lower()
        if "特休" in message_lower or "請假" in message_lower:
            next_questions.append("需要我幫您查詢假別餘額嗎？")
        if "離職" in message_lower:
            next_questions.append("需要了解離職手續辦理流程嗎？")
    
    return "".join(response_parts), next_questions


async def _llm_based_response(
    message: str,
    decision: Any,
    observations: list,
) -> tuple[str, list[str]]:
    """基於 LLM 的回覆生成"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
    
    rules_applied = decision.rules_applied if decision else []
    judgement = decision.judgement if decision else ""
    
    prompt = RESPONSE_PROMPT.format(
        employee_message=message,
        rules_applied=rules_applied,
        judgement=judgement,
    )
    
    messages = [
        SystemMessage(content="你是一位親切專業的人資專員，請根據決策結果生成給員工的回覆。使用繁體中文。"),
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
            
            return (
                data.get("response", ""),
                data.get("next_questions", []),
            )
    except (json.JSONDecodeError, AttributeError):
        # 如果不是 JSON，直接返回原始內容
        if isinstance(response.content, str):
            return response.content, []
    
    return _rule_based_response(message, decision, observations)
