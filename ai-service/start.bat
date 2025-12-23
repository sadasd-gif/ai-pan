@echo off
echo ========================================
echo 启动AI服务 (Python FastAPI)
echo ========================================
echo.

cd /d %~dp0

echo 检查Python环境...
python --version
echo.

echo 启动FastAPI服务 (端口: 8000)...
echo 按 Ctrl+C 停止服务
echo.
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000