"""Reasoning Trace data models - 推理軌跡資料模型

這是系統的核心資料結構，用於記錄 AI 的「找答案過程」：
- 不記錄 LLM 原始 Chain-of-Thought
- 改為「策略級」結構化紀錄
- 可讀、可稽核、可重播
"""

from datetime import datetime

from pydantic import BaseModel, Field


class AgentState(BaseModel):
    """Agent 狀態 - 記錄已知/未知事實與假設"""
    known_facts: list[str] = Field(
        default_factory=list,
        description="已知事實"
    )
    unknown_facts: list[str] = Field(
        default_factory=list,
        description="未知事實（缺失資訊）"
    )
    hypotheses: list[str] = Field(
        default_factory=list,
        description="問題假設"
    )


class Plan(BaseModel):
    """規劃 - 本輪處理目標與策略"""
    goal: str = Field(..., description="本輪處理目標")
    strategy: str = Field(..., description="採用的人資策略說明")


class Action(BaseModel):
    """行動 - 工具呼叫記錄"""
    action: str = Field(..., description="工具名稱")
    arguments: dict = Field(default_factory=dict, description="工具參數")
    executed_at: datetime = Field(default_factory=datetime.now)


class Observation(BaseModel):
    """觀察 - 工具執行結果摘要"""
    source: str = Field(..., description="資料來源")
    summary: str = Field(..., description="結果摘要（人可讀）")
    raw_data: dict | None = Field(
        default=None,
        description="原始資料（選用，用於 debug）"
    )


class Decision(BaseModel):
    """決策 - 根據觀察做出的判斷"""
    rules_applied: list[str] = Field(
        default_factory=list,
        description="適用的規則（勞基法、公司規章等）"
    )
    judgement: str = Field(..., description="判斷與原因說明")


class ReasoningTrace(BaseModel):
    """推理軌跡 - 完整記錄一輪對話的處理過程
    
    這是系統的核心輸出，記錄「資深人資專員」如何：
    1. 理解問題（agent_state）
    2. 制定策略（plan）
    3. 查詢資料（actions + observations）
    4. 做出決策（decision）
    5. 產生回覆（response）
    """
    employee_message: str = Field(..., description="員工原始訊息")
    agent_state: AgentState = Field(
        default_factory=AgentState,
        description="Agent 狀態"
    )
    plan: Plan | None = Field(default=None, description="規劃")
    actions: list[Action] = Field(
        default_factory=list,
        description="執行的行動"
    )
    observations: list[Observation] = Field(
        default_factory=list,
        description="觀察結果"
    )
    decision: Decision | None = Field(default=None, description="決策")
    response: str = Field(default="", description="給員工的回覆")
    next_questions: list[str] = Field(
        default_factory=list,
        description="下一步澄清問題（最多 2 個）"
    )
    created_at: datetime = Field(default_factory=datetime.now)
    
    def add_action(self, action: str, arguments: dict | None = None) -> Action:
        """新增行動"""
        act = Action(action=action, arguments=arguments or {})
        self.actions.append(act)
        return act
    
    def add_observation(
        self,
        source: str,
        summary: str,
        raw_data: dict | None = None
    ) -> Observation:
        """新增觀察"""
        obs = Observation(source=source, summary=summary, raw_data=raw_data)
        self.observations.append(obs)
        return obs
