"""HR Trace Main - 主程式入口

提供命令列介面和基本測試功能。
"""

import asyncio
import json
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

from .agents.hr_agent import HRAgent
from .schemas.trace import ReasoningTrace


console = Console()


def print_trace(trace: ReasoningTrace) -> None:
    """美化輸出推理軌跡"""
    console.print("\n")
    console.print(Panel("[bold cyan]📋 推理軌跡 (Reasoning Trace)[/bold cyan]"))
    
    # Agent State
    console.print("\n[bold]1️⃣ Agent 狀態[/bold]")
    console.print(f"   已知事實: {trace.agent_state.known_facts}")
    console.print(f"   未知事實: {trace.agent_state.unknown_facts}")
    console.print(f"   假設: {trace.agent_state.hypotheses}")
    
    # Plan
    if trace.plan:
        console.print("\n[bold]2️⃣ 規劃[/bold]")
        console.print(f"   目標: {trace.plan.goal}")
        console.print(f"   策略: {trace.plan.strategy}")
    
    # Actions
    if trace.actions:
        console.print("\n[bold]3️⃣ 行動[/bold]")
        for i, action in enumerate(trace.actions, 1):
            console.print(f"   {i}. {action.action}({action.arguments})")
    
    # Observations
    if trace.observations:
        console.print("\n[bold]4️⃣ 觀察結果[/bold]")
        for i, obs in enumerate(trace.observations, 1):
            console.print(f"   {i}. [{obs.source}] {obs.summary}")
    
    # Decision
    if trace.decision:
        console.print("\n[bold]5️⃣ 決策[/bold]")
        console.print(f"   適用規則: {trace.decision.rules_applied}")
        console.print(f"   判斷: {trace.decision.judgement}")
    
    # Next Questions
    if trace.next_questions:
        console.print("\n[bold]6️⃣ 後續問題[/bold]")
        for q in trace.next_questions:
            console.print(f"   • {q}")


async def demo() -> None:
    """示範 HR Agent 運作"""
    console.print(Panel(
        "[bold green]🧠 HR Reasoning Trace System Demo[/bold green]\n"
        "智能人資助理推理軌跡系統示範",
        border_style="green",
    ))
    
    # 建立 Agent（使用規則式，不需要 OpenAI API Key）
    agent = HRAgent(use_llm=False)
    
    # 測試問題
    test_questions = [
        "我想請特休，要怎麼申請？",
        "公司有什麼福利？",
        "離職要提前多久說？",
    ]
    
    for question in test_questions:
        console.print("\n" + "="*60)
        console.print(Panel(f"[bold yellow]員工提問:[/bold yellow] {question}"))
        
        # 處理問題
        response, trace = await agent.process(question, employee_id="E001")
        
        # 顯示回覆
        console.print(Panel(
            Markdown(response),
            title="[bold green]HR 回覆[/bold green]",
            border_style="green",
        ))
        
        # 顯示推理軌跡
        print_trace(trace)
        
        console.print("\n" + "="*60 + "\n")


def main() -> None:
    """主程式入口"""
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        asyncio.run(demo())
    else:
        console.print(Panel(
            "[bold]HR Reasoning Trace System[/bold]\n\n"
            "用法:\n"
            "  uv run python -m hr_trace demo    # 執行示範\n"
            "  uv run python -m hr_trace         # 顯示此說明\n\n"
            "或啟動 API 服務:\n"
            "  uv run uvicorn api.main:app --reload",
            title="🧠 智能人資助理",
            border_style="blue",
        ))


if __name__ == "__main__":
    main()
