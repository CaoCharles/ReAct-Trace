"""Employee data models."""

from enum import Enum

from pydantic import BaseModel, Field


class EmployeeEmotion(str, Enum):
    """員工情緒狀態"""
    ANXIOUS = "anxious"
    CONFUSED = "confused"
    NEUTRAL = "neutral"
    FRUSTRATED = "frustrated"


class JobLevel(str, Enum):
    """職級"""
    JUNIOR = "junior"
    SENIOR = "senior"
    MANAGER = "manager"


class EmployeeProfile(BaseModel):
    """員工基本資料"""
    employee_id: str = Field(..., description="員工編號")
    name: str = Field(..., description="員工姓名")
    department: str = Field(..., description="部門")
    job_level: JobLevel = Field(default=JobLevel.JUNIOR, description="職級")
    tenure_months: int = Field(default=0, description="到職月數")
    email: str | None = Field(default=None, description="電子郵件")
    
    @property
    def tenure_years(self) -> float:
        """到職年數"""
        return self.tenure_months / 12


class EmployeeContext(BaseModel):
    """員工對話情境"""
    profile: EmployeeProfile
    emotion: EmployeeEmotion = Field(
        default=EmployeeEmotion.NEUTRAL,
        description="員工情緒狀態"
    )
    
    model_config = {"frozen": False}
