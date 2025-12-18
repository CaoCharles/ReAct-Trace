"""Session data models."""

from datetime import datetime
from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

from .employee import EmployeeContext
from .trace import ReasoningTrace


class ScenarioType(str, Enum):
    """HR 諮詢場景類型"""
    LEAVE = "leave"              # 請假相關
    ATTENDANCE = "attendance"    # 出勤相關
    SALARY = "salary"            # 薪資相關
    BENEFITS = "benefits"        # 福利相關
    ONBOARDING = "onboarding"    # 到職相關
    OFFBOARDING = "offboarding"  # 離職相關
    POLICY = "policy"            # 規章制度
    OTHERS = "others"            # 其他


class Message(BaseModel):
    """對話訊息"""
    role: str = Field(..., description="角色：employee 或 hr_agent")
    content: str = Field(..., description="訊息內容")
    timestamp: datetime = Field(default_factory=datetime.now)


class Session(BaseModel):
    """對話 Session"""
    session_id: UUID = Field(default_factory=uuid4, description="Session ID")
    scenario_type: ScenarioType = Field(
        default=ScenarioType.OTHERS,
        description="場景類型"
    )
    employee_context: EmployeeContext | None = Field(
        default=None,
        description="員工情境"
    )
    conversation: list[Message] = Field(
        default_factory=list,
        description="對話歷史"
    )
    traces: list[ReasoningTrace] = Field(
        default_factory=list,
        description="推理軌跡"
    )
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
    def add_message(self, role: str, content: str) -> None:
        """新增訊息"""
        self.conversation.append(Message(role=role, content=content))
        self.updated_at = datetime.now()
    
    def add_trace(self, trace: ReasoningTrace) -> None:
        """新增推理軌跡"""
        self.traces.append(trace)
        self.updated_at = datetime.now()
