"""Escalation Tool - 升級處理工具

提供將問題升級至人資主管或 HRBP 的功能。
"""

from datetime import datetime
from uuid import uuid4

from langchain_core.tools import tool


# 模擬的升級紀錄
_escalation_records: list[dict] = []

# 可升級的對象
ESCALATION_TARGETS = {
    "hr_manager": {
        "name": "人資主管",
        "email": "hr.manager@company.com",
        "response_time": "24小時內",
    },
    "hrbp": {
        "name": "人資業務夥伴 (HRBP)",
        "email": "hrbp@company.com",
        "response_time": "48小時內",
    },
    "labor_relations": {
        "name": "勞資關係專員",
        "email": "labor.relations@company.com",
        "response_time": "72小時內",
    },
}


@tool
def escalate_to_hr(to: str, reason: str, employee_id: str = "", context: str = "") -> dict:
    """升級問題至人資主管或相關人員
    
    當問題無法由 AI 助理解決時，將問題升級給人類處理。
    
    Args:
        to: 升級對象 (hr_manager/hrbp/labor_relations)
        reason: 升級原因
        employee_id: 員工編號（選填）
        context: 問題背景說明（選填）
        
    Returns:
        升級結果
    """
    if to not in ESCALATION_TARGETS:
        return {
            "success": False,
            "message": f"無效的升級對象：{to}。可用對象：{list(ESCALATION_TARGETS.keys())}",
        }
    
    target = ESCALATION_TARGETS[to]
    ticket_id = str(uuid4())[:8].upper()
    
    record = {
        "ticket_id": ticket_id,
        "to": to,
        "target_name": target["name"],
        "target_email": target["email"],
        "employee_id": employee_id,
        "reason": reason,
        "context": context,
        "status": "open",
        "created_at": datetime.now().isoformat(),
    }
    
    _escalation_records.append(record)
    
    return {
        "success": True,
        "ticket_id": ticket_id,
        "message": f"已將問題升級至{target['name']}",
        "details": {
            "assigned_to": target["name"],
            "expected_response": target["response_time"],
            "ticket_id": ticket_id,
        },
        "next_steps": f"您將在{target['response_time']}收到回覆，如有急事請直接聯繫 {target['email']}",
    }


def get_escalation_records(employee_id: str | None = None) -> list[dict]:
    """取得升級紀錄（內部函式）"""
    if employee_id:
        return [r for r in _escalation_records if r["employee_id"] == employee_id]
    return _escalation_records
