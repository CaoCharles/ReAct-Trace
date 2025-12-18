"""Leave Manager Tool - 請假管理工具

提供建立請假申請的功能。
"""

from datetime import datetime
from uuid import uuid4

from langchain_core.tools import tool


# 模擬的請假申請紀錄
_leave_requests: list[dict] = []


@tool
def create_leave_request(
    employee_id: str,
    leave_type: str,
    start_date: str,
    end_date: str,
    reason: str,
) -> dict:
    """建立請假申請
    
    Args:
        employee_id: 員工編號
        leave_type: 假別（annual_leave/sick_leave/personal_leave/compensatory_leave）
        start_date: 開始日期 (YYYY-MM-DD)
        end_date: 結束日期 (YYYY-MM-DD)
        reason: 請假事由
        
    Returns:
        申請結果
    """
    leave_type_names = {
        "annual_leave": "特休假",
        "sick_leave": "病假",
        "personal_leave": "事假",
        "compensatory_leave": "補休",
    }
    
    if leave_type not in leave_type_names:
        return {
            "success": False,
            "message": f"無效的假別：{leave_type}。可用假別：{list(leave_type_names.keys())}",
        }
    
    # 計算請假天數
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        days = (end - start).days + 1
    except ValueError:
        return {
            "success": False,
            "message": "日期格式錯誤，請使用 YYYY-MM-DD 格式",
        }
    
    if days <= 0:
        return {
            "success": False,
            "message": "結束日期必須大於或等於開始日期",
        }
    
    # 建立請假申請
    request_id = str(uuid4())[:8].upper()
    request = {
        "request_id": request_id,
        "employee_id": employee_id.upper(),
        "leave_type": leave_type,
        "leave_type_name": leave_type_names[leave_type],
        "start_date": start_date,
        "end_date": end_date,
        "days": days,
        "reason": reason,
        "status": "pending",  # pending / approved / rejected
        "created_at": datetime.now().isoformat(),
    }
    
    _leave_requests.append(request)
    
    return {
        "success": True,
        "request_id": request_id,
        "message": f"已建立{leave_type_names[leave_type]}申請，申請編號：{request_id}",
        "details": {
            "leave_type": leave_type_names[leave_type],
            "period": f"{start_date} ~ {end_date}",
            "days": days,
            "status": "待審核",
        },
    }


def get_leave_requests(employee_id: str | None = None) -> list[dict]:
    """取得請假申請紀錄（內部函式，非 LangChain tool）"""
    if employee_id:
        return [r for r in _leave_requests if r["employee_id"] == employee_id.upper()]
    return _leave_requests
