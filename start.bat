@echo off
chcp 65001 >nul
title 聊天记录分析系统 - 一键启动
echo ========================================
echo   微信聊天记录分析系统 - 一键启动
echo ========================================
echo.

:: 检查后端是否已启动
echo [1/2] 正在启动后端服务...
cd /d E:\Projects\chat-analyzer\backend
start "后端服务" cmd /k "uvicorn app.main:app --reload"

:: 等待3秒让后端先起来
timeout /t 3 /nobreak >nul

:: 启动前端
echo [2/2] 正在启动前端界面...
cd /d E:\Projects\chat-analyzer\frontend
start "前端界面" cmd /k "npm run dev"

echo.
echo ========================================
echo ✅ 启动完成！
echo.
echo 📌 后端地址：http://127.0.0.1:8000
echo 📌 前端地址：http://localhost:5173
echo 📌 API文档：http://127.0.0.1:8000/docs
echo.
echo 按任意键关闭本窗口（服务会继续运行）
pause >nul