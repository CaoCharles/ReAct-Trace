"""Planning Node - 規劃節點

根據問題分析結果，制定處理計畫和策略。
"""

import json
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from ..prompts.templates import PLANNING_PROMPT
from ..schemas.trace import Plan


async def planning_node(state: dict[str, Any]) -> dict[str, Any]:
    """規劃節點
    
    根據 agent_state 制定處理計畫。
    
    Args:
        state: 當前狀態
        
    Returns:
        更新後的狀態，包含 plan 和 required_tools
    """
    employee_message = state.get("employee_message", "")
    agent_state = state.get("agent_state")
    
    if not state.get("use_llm", False):
        plan, required_tools = _rule_based_planning(employee_message, agent_state)
    else:
        plan, required_tools = await _llm_based_planning(employee_message, agent_state)
    
    return {
        **state,
        "plan": plan,
        "required_tools": required_tools,
        "current_node": "planning",
    }


def _rule_based_planning(message: str, agent_state: Any) -> tuple[Plan, list[str]]:
    """基於規則的計畫制定"""
    message_lower = message.lower()
    
    # 根據問題類型決定需要的工具
    tool_mapping = {
        "特休": (
            "了解員工特休假相關問題",
            "先查詢特休假規定，再確認員工假別餘額",
            ["search_hr_policy", "get_leave_balance"],
        ),
        "病假": (
            "了解員工病假相關問題",
            "查詢病假規定和相關流程",
            ["search_hr_policy"],
        ),
        "請假": (
            "協助員工了解請假相關事宜",
            "查詢相關假別規定",
            ["search_hr_policy", "get_leave_balance"],
        ),
        "離職": (
            "協助員工了解離職相關流程",
            "查詢離職規定和注意事項",
            ["search_hr_policy"],
        ),
        "加班": (
            "了解員工加班相關問題",
            "查詢加班規定和加班費計算方式",
            ["search_hr_policy"],
        ),
        "福利": (
            "協助員工了解公司福利",
            "查詢福利資訊",
            ["search_benefits"],
        ),
        "健檢": (
            "協助員工了解健康檢查福利",
            "查詢健檢相關福利",
            ["search_benefits"],
        ),
        "年終": (
            "協助員工了解年終獎金",
            "查詢獎金制度",
            ["search_benefits"],
        ),
    }
    
    # 尋找匹配的規劃
    for keyword, (goal, strategy, tools) in tool_mapping.items():
        if keyword in message_lower:
            return Plan(goal=goal, strategy=strategy), tools
    
    # 預設規劃
    return Plan(
        goal="回答員工 HR 相關問題",
        strategy="先了解問題，再查詢相關規定",
    ), ["search_hr_policy"]


async def _llm_based_planning(message: str, agent_state: Any) -> tuple[Plan, list[str]]:
    """基於 LLM 的計畫制定"""
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    
    known_facts = agent_state.known_facts if agent_state else []
    hypotheses = agent_state.hypotheses if agent_state else []
    
    prompt = PLANNING_PROMPT.format(
        employee_message=message,
        known_facts=known_facts,
        hypotheses=hypotheses,
    )
    
    messages = [
        SystemMessage(content="你是一個 HR 問題規劃助手，請制定處理計畫。"),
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
                Plan(
                    goal=data.get("goal", ""),
                    strategy=data.get("strategy", ""),
                ),
                data.get("required_tools", ["search_hr_policy"]),
            )
    except (json.JSONDecodeError, AttributeError):
        pass
    
    return _rule_based_planning(message, agent_state)
