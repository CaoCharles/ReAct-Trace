"""Trace Routes - 推理軌跡 API 路由"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter()

# 引用 chat 模組的 session 存儲
from .chat import _sessions


class TraceDetail(BaseModel):
    """推理軌跡詳情"""
    trace_id: str
    employee_message: str
    known_facts: list[str]
    unknown_facts: list[str]
    hypotheses: list[str]
    goal: str | None
    strategy: str | None
    actions: list[dict]
    observations: list[dict]
    rules_applied: list[str]
    judgement: str | None
    response: str
    next_questions: list[str]


@router.get("/{session_id}")
async def get_session_traces(session_id: str) -> dict:
    """取得 Session 的所有推理軌跡"""
    if session_id not in _sessions:
        raise HTTPException(status_code=404, detail="Session 不存在")
    
    session = _sessions[session_id]
    traces = []
    
    for item in session.get("traces", []):
        trace = item["trace"]
        traces.append({
            "trace_id": item["trace_id"],
            "employee_message": trace.employee_message,
            "response": trace.response,
        })
    
    return {
        "session_id": session_id,
        "trace_count": len(traces),
        "traces": traces,
    }


@router.get("/{session_id}/{trace_id}")
async def get_trace_detail(session_id: str, trace_id: str) -> TraceDetail:
    """取得特定推理軌跡的詳情"""
    if session_id not in _sessions:
        raise HTTPException(status_code=404, detail="Session 不存在")
    
    session = _sessions[session_id]
    
    for item in session.get("traces", []):
        if item["trace_id"] == trace_id:
            trace = item["trace"]
            
            return TraceDetail(
                trace_id=trace_id,
                employee_message=trace.employee_message,
                known_facts=trace.agent_state.known_facts,
                unknown_facts=trace.agent_state.unknown_facts,
                hypotheses=trace.agent_state.hypotheses,
                goal=trace.plan.goal if trace.plan else None,
                strategy=trace.plan.strategy if trace.plan else None,
                actions=[
                    {"action": a.action, "arguments": a.arguments}
                    for a in trace.actions
                ],
                observations=[
                    {"source": o.source, "summary": o.summary}
                    for o in trace.observations
                ],
                rules_applied=trace.decision.rules_applied if trace.decision else [],
                judgement=trace.decision.judgement if trace.decision else None,
                response=trace.response,
                next_questions=trace.next_questions,
            )
    
    raise HTTPException(status_code=404, detail="Trace 不存在")


@router.get("/{session_id}/{trace_id}/json")
async def export_trace_json(session_id: str, trace_id: str) -> dict:
    """匯出推理軌跡為 JSON 格式
    
    用於稽核、replay、debug。
    """
    if session_id not in _sessions:
        raise HTTPException(status_code=404, detail="Session 不存在")
    
    session = _sessions[session_id]
    
    for item in session.get("traces", []):
        if item["trace_id"] == trace_id:
            trace = item["trace"]
            
            # 完整的 JSON 匯出
            return {
                "trace_id": trace_id,
                "session_id": session_id,
                "employee_message": trace.employee_message,
                "agent_state": {
                    "known_facts": trace.agent_state.known_facts,
                    "unknown_facts": trace.agent_state.unknown_facts,
                    "hypotheses": trace.agent_state.hypotheses,
                },
                "plan": {
                    "goal": trace.plan.goal,
                    "strategy": trace.plan.strategy,
                } if trace.plan else None,
                "actions": [
                    {
                        "action": a.action,
                        "arguments": a.arguments,
                        "executed_at": a.executed_at.isoformat(),
                    }
                    for a in trace.actions
                ],
                "observations": [
                    {
                        "source": o.source,
                        "summary": o.summary,
                        "raw_data": o.raw_data,
                    }
                    for o in trace.observations
                ],
                "decision": {
                    "rules_applied": trace.decision.rules_applied,
                    "judgement": trace.decision.judgement,
                } if trace.decision else None,
                "response": trace.response,
                "next_questions": trace.next_questions,
                "created_at": trace.created_at.isoformat(),
            }
    
    raise HTTPException(status_code=404, detail="Trace 不存在")
