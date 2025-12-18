"""HR Agent - 資深人資 Agent

LangGraph 狀態機定義，組合各節點形成完整的對話流程。
"""

from typing import Any, TypedDict

from langgraph.graph import END, StateGraph

from ..nodes.action import action_node
from ..nodes.clarification import clarification_node
from ..nodes.decision import decision_node
from ..nodes.planning import planning_node
from ..nodes.response_generator import response_generator_node
from ..schemas.trace import (
    Action,
    AgentState,
    Decision,
    Observation,
    Plan,
    ReasoningTrace,
)


class HRAgentState(TypedDict, total=False):
    """HR Agent 狀態定義"""
    # 輸入
    employee_message: str
    employee_id: str | None
    use_llm: bool
    
    # 處理過程
    current_node: str
    agent_state: AgentState | None
    plan: Plan | None
    required_tools: list[str]
    actions: list[Action]
    observations: list[Observation]
    decision: Decision | None
    
    # 輸出
    response: str
    next_questions: list[str]


def create_hr_agent_graph() -> StateGraph:
    """建立 HR Agent 狀態機
    
    流程：
    1. clarification: 問題澄清
    2. planning: 制定計畫
    3. action: 執行工具
    4. decision: 做出決策
    5. response_generator: 生成回覆
    
    Returns:
        編譯後的 StateGraph
    """
    # 建立狀態圖
    workflow = StateGraph(HRAgentState)
    
    # 添加節點
    workflow.add_node("clarification", clarification_node)
    workflow.add_node("planning", planning_node)
    workflow.add_node("action", action_node)
    workflow.add_node("decision", decision_node)
    workflow.add_node("response_generator", response_generator_node)
    
    # 設定入口點
    workflow.set_entry_point("clarification")
    
    # 添加邊（線性流程）
    workflow.add_edge("clarification", "planning")
    workflow.add_edge("planning", "action")
    workflow.add_edge("action", "decision")
    workflow.add_edge("decision", "response_generator")
    workflow.add_edge("response_generator", END)
    
    return workflow.compile()


class HRAgent:
    """HR Agent 封裝類別
    
    提供簡單的介面來處理員工問題。
    """
    
    def __init__(self, use_llm: bool = False):
        """初始化 HR Agent
        
        Args:
            use_llm: 是否使用 LLM（需要設定 OPENAI_API_KEY）
        """
        self.graph = create_hr_agent_graph()
        self.use_llm = use_llm
    
    async def process(
        self,
        message: str,
        employee_id: str | None = None,
    ) -> tuple[str, ReasoningTrace]:
        """處理員工訊息
        
        Args:
            message: 員工訊息
            employee_id: 員工編號（選填）
            
        Returns:
            (回覆內容, 推理軌跡)
        """
        # 準備初始狀態
        initial_state: HRAgentState = {
            "employee_message": message,
            "employee_id": employee_id,
            "use_llm": self.use_llm,
            "current_node": "",
            "agent_state": None,
            "plan": None,
            "required_tools": [],
            "actions": [],
            "observations": [],
            "decision": None,
            "response": "",
            "next_questions": [],
        }
        
        # 執行狀態機
        final_state = await self.graph.ainvoke(initial_state)
        
        # 組裝推理軌跡
        trace = self._build_trace(message, final_state)
        
        return final_state.get("response", ""), trace
    
    def _build_trace(self, message: str, state: dict[str, Any]) -> ReasoningTrace:
        """組裝推理軌跡"""
        trace = ReasoningTrace(
            employee_message=message,
            agent_state=state.get("agent_state") or AgentState(),
            plan=state.get("plan"),
            actions=state.get("actions", []),
            observations=state.get("observations", []),
            decision=state.get("decision"),
            response=state.get("response", ""),
            next_questions=state.get("next_questions", []),
        )
        return trace
    
    def process_sync(
        self,
        message: str,
        employee_id: str | None = None,
    ) -> tuple[str, ReasoningTrace]:
        """同步版本的處理方法"""
        import asyncio
        return asyncio.run(self.process(message, employee_id))
