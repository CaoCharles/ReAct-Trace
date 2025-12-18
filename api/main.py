"""FastAPI Main Application - API 服務入口"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routes import chat, trace


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """應用程式生命週期管理"""
    # 啟動時
    print("🚀 HR Reasoning Trace API 啟動中...")
    yield
    # 關閉時
    print("👋 HR Reasoning Trace API 關閉")


app = FastAPI(
    title="HR Reasoning Trace API",
    description="智能人資助理推理軌跡系統 API",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS 設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生產環境應限制
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 註冊路由
app.include_router(chat.router, prefix="/api/chat", tags=["Chat"])
app.include_router(trace.router, prefix="/api/trace", tags=["Trace"])


@app.get("/")
async def root() -> dict:
    """API 根路徑"""
    return {
        "name": "HR Reasoning Trace API",
        "version": "0.1.0",
        "docs": "/docs",
    }


@app.get("/health")
async def health_check() -> dict:
    """健康檢查"""
    return {"status": "healthy"}
