"""Employee Lookup Tool - 員工資料查詢工具

提供查詢員工資料、假別餘額、出勤紀錄的功能。
"""

from datetime import date, datetime

from langchain_core.tools import tool

# 模擬的員工資料庫
MOCK_EMPLOYEES = {
    "E001": {
        "employee_id": "E001",
        "name": "王小明",
        "department": "研發部",
        "job_level": "senior",
        "hire_date": "2020-03-15",
        "email": "xiaoming.wang@company.com",
    },
    "E002": {
        "employee_id": "E002",
        "name": "李小華",
        "department": "行銷部",
        "job_level": "junior",
        "hire_date": "2023-07-01",
        "email": "xiaohua.li@company.com",
    },
    "E003": {
        "employee_id": "E003",
        "name": "張美玲",
        "department": "人資部",
        "job_level": "manager",
        "hire_date": "2018-01-10",
        "email": "meiling.zhang@company.com",
    },
}

# 模擬的假別餘額
MOCK_LEAVE_BALANCE = {
    "E001": {
        "annual_leave": 14,  # 特休假
        "sick_leave": 25,    # 病假（30天上限）
        "personal_leave": 10, # 事假（14天上限）
        "compensatory_leave": 8,  # 補休
    },
    "E002": {
        "annual_leave": 3,
        "sick_leave": 28,
        "personal_leave": 12,
        "compensatory_leave": 0,
    },
    "E003": {
        "annual_leave": 15,
        "sick_leave": 30,
        "personal_leave": 14,
        "compensatory_leave": 16,
    },
}

# 模擬的出勤紀錄
MOCK_ATTENDANCE = {
    "E001": {
        "2024-12": {
            "work_days": 18,
            "late_count": 1,
            "early_leave_count": 0,
            "overtime_hours": 12.5,
        }
    },
    "E002": {
        "2024-12": {
            "work_days": 17,
            "late_count": 3,
            "early_leave_count": 1,
            "overtime_hours": 0,
        }
    },
}


def _calculate_tenure_months(hire_date_str: str) -> int:
    """計算到職月數"""
    hire_date = datetime.strptime(hire_date_str, "%Y-%m-%d").date()
    today = date.today()
    months = (today.year - hire_date.year) * 12 + (today.month - hire_date.month)
    return max(0, months)


@tool
def lookup_employee(employee_id: str) -> dict:
    """查詢員工基本資料
    
    Args:
        employee_id: 員工編號
        
    Returns:
        員工基本資料
    """
    employee = MOCK_EMPLOYEES.get(employee_id.upper())
    
    if not employee:
        return {
            "found": False,
            "message": f"未找到員工編號 {employee_id} 的資料",
        }
    
    tenure_months = _calculate_tenure_months(employee["hire_date"])
    
    return {
        "found": True,
        "employee_id": employee["employee_id"],
        "name": employee["name"],
        "department": employee["department"],
        "job_level": employee["job_level"],
        "hire_date": employee["hire_date"],
        "tenure_months": tenure_months,
        "tenure_years": round(tenure_months / 12, 1),
        "email": employee["email"],
    }


@tool
def get_leave_balance(employee_id: str) -> dict:
    """查詢員工假別餘額
    
    Args:
        employee_id: 員工編號
        
    Returns:
        各類假別的剩餘天數
    """
    balance = MOCK_LEAVE_BALANCE.get(employee_id.upper())
    
    if not balance:
        return {
            "found": False,
            "message": f"未找到員工編號 {employee_id} 的假別資料",
        }
    
    return {
        "found": True,
        "employee_id": employee_id.upper(),
        "annual_leave": balance["annual_leave"],
        "annual_leave_label": "特休假",
        "sick_leave": balance["sick_leave"],
        "sick_leave_label": "病假（剩餘天數，年度上限30天）",
        "personal_leave": balance["personal_leave"],
        "personal_leave_label": "事假（剩餘天數，年度上限14天）",
        "compensatory_leave": balance["compensatory_leave"],
        "compensatory_leave_label": "補休",
        "summary": (
            f"特休 {balance['annual_leave']} 天、"
            f"病假 {balance['sick_leave']} 天、"
            f"事假 {balance['personal_leave']} 天、"
            f"補休 {balance['compensatory_leave']} 天"
        ),
    }


@tool
def get_attendance(employee_id: str, period: str) -> dict:
    """查詢員工出勤紀錄
    
    Args:
        employee_id: 員工編號
        period: 查詢期間，格式為 YYYY-MM
        
    Returns:
        該期間的出勤統計
    """
    employee_attendance = MOCK_ATTENDANCE.get(employee_id.upper())
    
    if not employee_attendance:
        return {
            "found": False,
            "message": f"未找到員工編號 {employee_id} 的出勤資料",
        }
    
    period_data = employee_attendance.get(period)
    
    if not period_data:
        return {
            "found": False,
            "message": f"未找到 {period} 期間的出勤資料",
        }
    
    return {
        "found": True,
        "employee_id": employee_id.upper(),
        "period": period,
        "work_days": period_data["work_days"],
        "late_count": period_data["late_count"],
        "early_leave_count": period_data["early_leave_count"],
        "overtime_hours": period_data["overtime_hours"],
        "summary": (
            f"{period} 出勤 {period_data['work_days']} 天，"
            f"遲到 {period_data['late_count']} 次，"
            f"早退 {period_data['early_leave_count']} 次，"
            f"加班 {period_data['overtime_hours']} 小時"
        ),
    }
