"""LLM 模式測試腳本"""

import asyncio
import json
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from rich.console import Console

from hr_trace.agents.hr_agent import HRAgent

# 載入環境變數
load_dotenv()

console = Console(record=True)


async def run_llm_demo():
    """執行 LLM 模式示範"""
    console.print("\n[bold cyan]🧠 HR Reasoning Trace System - LLM Mode Demo[/bold cyan]\n")
    console.print("=" * 60)
    
    # 建立 Agent（使用 LLM 模式）
    agent = HRAgent(use_llm=True)
    
    # 測試問題
    test_questions = [
        "我想請特休，要怎麼申請？",
        "公司有什麼福利？",
    ]
    
    results = []
    
    for question in test_questions:
        console.print(f"\n[bold yellow]📝 員工提問:[/bold yellow] {question}")
        console.print("-" * 40)
        
        try:
            # 處理問題
            response, trace = await agent.process(question, employee_id="E001")
            
            # 顯示回覆
            console.print(f"\n[bold green]💬 HR 回覆:[/bold green]")
            console.print(response)
            
            # 顯示推理軌跡摘要
            console.print(f"\n[bold blue]📋 推理軌跡:[/bold blue]")
            console.print(f"  • 已知事實: {trace.agent_state.known_facts}")
            console.print(f"  • 假設: {trace.agent_state.hypotheses}")
            if trace.plan:
                console.print(f"  • 目標: {trace.plan.goal}")
                console.print(f"  • 策略: {trace.plan.strategy}")
            console.print(f"  • 行動: {[a.action for a in trace.actions]}")
            if trace.decision:
                console.print(f"  • 適用規則: {trace.decision.rules_applied}")
            
            # 儲存結果
            results.append({
                "question": question,
                "response": response,
                "trace": {
                    "known_facts": trace.agent_state.known_facts,
                    "hypotheses": trace.agent_state.hypotheses,
                    "goal": trace.plan.goal if trace.plan else None,
                    "strategy": trace.plan.strategy if trace.plan else None,
                    "actions": [a.action for a in trace.actions],
                    "rules_applied": trace.decision.rules_applied if trace.decision else [],
                }
            })
            
        except Exception as e:
            console.print(f"[bold red]❌ 錯誤:[/bold red] {e}")
            results.append({
                "question": question,
                "error": str(e),
            })
        
        console.print("\n" + "=" * 60)
    
    # 儲存結果到檔案
    output_file = Path("llm_demo_results.json")
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "mode": "LLM",
            "results": results,
        }, f, ensure_ascii=False, indent=2)
    
    console.print(f"\n[bold green]✅ 結果已儲存至:[/bold green] {output_file}")
    
    # 儲存 console 輸出
    console.save_text("llm_demo_output.txt")
    console.print("[bold green]✅ 輸出已儲存至:[/bold green] llm_demo_output.txt")


if __name__ == "__main__":
    asyncio.run(run_llm_demo())
