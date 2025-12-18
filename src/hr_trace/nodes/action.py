"""Action Node - 行動節點

執行工具呼叫，收集資料。
"""

from typing import Any

from ..schemas.trace import Action, Observation
from ..tools.benefits_search import search_benefits
from ..tools.employee_lookup import get_attendance, get_leave_balance, lookup_employee
from ..tools.escalation import escalate_to_hr
from ..tools.hr_policy_search import search_hr_policy


# 可用工具映射
AVAILABLE_TOOLS = {
    "search_hr_policy": search_hr_policy,
    "lookup_employee": lookup_employee,
    "get_leave_balance": get_leave_balance,
    "get_attendance": get_attendance,
    "search_benefits": search_benefits,
    "escalate_to_hr": escalate_to_hr,
}


async def action_node(state: dict[str, Any]) -> dict[str, Any]:
    """行動節點
    
    執行必要的工具呼叫。
    
    Args:
        state: 當前狀態
        
    Returns:
        更新後的狀態，包含 actions 和 observations
    """
    employee_message = state.get("employee_message", "")
    required_tools = state.get("required_tools", [])
    employee_id = state.get("employee_id")
    
    actions: list[Action] = []
    observations: list[Observation] = []
    
    for tool_name in required_tools:
        tool_func = AVAILABLE_TOOLS.get(tool_name)
        if not tool_func:
            continue
        
        # 根據工具類型準備參數
        args = _prepare_tool_args(tool_name, employee_message, employee_id)
        
        # 記錄行動
        action = Action(action=tool_name, arguments=args)
        actions.append(action)
        
        # 執行工具
        try:
            # LangChain tools 可以直接用 invoke
            result = tool_func.invoke(args)
            
            # 記錄觀察結果
            observation = Observation(
                source=tool_name,
                summary=_summarize_result(tool_name, result),
                raw_data=result if isinstance(result, dict) else {"result": result},
            )
            observations.append(observation)
        except Exception as e:
            observation = Observation(
                source=tool_name,
                summary=f"執行失敗：{e!s}",
                raw_data={"error": str(e)},
            )
            observations.append(observation)
    
    return {
        **state,
        "actions": actions,
        "observations": observations,
        "current_node": "action",
    }


def _prepare_tool_args(tool_name: str, message: str, employee_id: str | None) -> dict:
    """準備工具參數"""
    if tool_name == "search_hr_policy":
        # 從訊息中提取查詢關鍵字
        keywords = ["特休", "病假", "事假", "加班", "離職", "產假"]
        query = message
        for kw in keywords:
            if kw in message:
                query = kw
                break
        return {"query": query}
    
    if tool_name == "search_benefits":
        keywords = ["健檢", "保險", "進修", "休閒", "獎金", "餐飲", "福利"]
        query = message
        for kw in keywords:
            if kw in message:
                query = kw
                break
        return {"query": query}
    
    if tool_name in ["lookup_employee", "get_leave_balance"]:
        return {"employee_id": employee_id or "E001"}
    
    if tool_name == "get_attendance":
        return {"employee_id": employee_id or "E001", "period": "2024-12"}
    
    return {}


def _summarize_result(tool_name: str, result: Any) -> str:
    """摘要工具執行結果"""
    if isinstance(result, dict):
        if result.get("found") is False:
            return result.get("message", result.get("content", "未找到相關資料"))
        
        if tool_name == "search_hr_policy":
            return f"找到規定：{result.get('title', '')}（依據：{result.get('source', '')}）"
        
        if tool_name == "search_benefits":
            return f"找到福利資訊：{result.get('title', '')}"
        
        if tool_name == "lookup_employee":
            return f"員工 {result.get('name', '')}，{result.get('department', '')}，到職 {result.get('tenure_years', '')} 年"
        
        if tool_name == "get_leave_balance":
            return result.get("summary", str(result))
        
        if tool_name == "get_attendance":
            return result.get("summary", str(result))
    
    return str(result)
