"""Chat Routes - 對話 API 路由"""

from uuid import UUID, uuid4

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from src.hr_trace.agents.hr_agent import HRAgent
from src.hr_trace.schemas.trace import ReasoningTrace


router = APIRouter()

# 簡易的 Session 存儲（生產環境應使用資料庫）
_sessions: dict[str, dict] = {}


class ChatRequest(BaseModel):
    """對話請求"""
    message: str = Field(..., description="員工訊息")
    session_id: str | None = Field(default=None, description="Session ID（可選）")
    employee_id: str | None = Field(default=None, description="員工編號（可選）")
    use_llm: bool = Field(default=False, description="是否使用 LLM")


class ChatResponse(BaseModel):
    """對話回覆"""
    session_id: str
    response: str
    next_questions: list[str]
    trace_id: str


class TraceResponse(BaseModel):
    """推理軌跡回覆"""
    trace_id: str
    employee_message: str
    agent_state: dict
    plan: dict | None
    actions: list[dict]
    observations: list[dict]
    decision: dict | None
    response: str
    next_questions: list[str]


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """處理員工對話
    
    接收員工訊息，透過 HR Agent 處理後回傳回覆和推理軌跡。
    """
    # 取得或建立 Session
    session_id = request.session_id or str(uuid4())
    
    if session_id not in _sessions:
        _sessions[session_id] = {
            "messages": [],
            "traces": [],
        }
    
    session = _sessions[session_id]
    
    # 建立 Agent 並處理
    agent = HRAgent(use_llm=request.use_llm)
    
    try:
        response, trace = await agent.process(
            message=request.message,
            employee_id=request.employee_id,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"處理失敗：{e!s}") from e
    
    # 儲存對話和軌跡
    trace_id = str(uuid4())[:8]
    session["messages"].append({
        "role": "employee",
        "content": request.message,
    })
    session["messages"].append({
        "role": "hr_agent",
        "content": response,
    })
    session["traces"].append({
        "trace_id": trace_id,
        "trace": trace,
    })
    
    return ChatResponse(
        session_id=session_id,
        response=response,
        next_questions=trace.next_questions,
        trace_id=trace_id,
    )


@router.get("/{session_id}/history")
async def get_chat_history(session_id: str) -> dict:
    """取得對話歷史"""
    if session_id not in _sessions:
        raise HTTPException(status_code=404, detail="Session 不存在")
    
    return {
        "session_id": session_id,
        "messages": _sessions[session_id]["messages"],
    }
