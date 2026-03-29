@echo off
cd /d d:\A_my_Python_programm\Facereco_Client\src\app

echo 启动FastAPI服务器...
start "FastAPI Server" python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

echo 等待服务器启动...
timeout /t 5 /nobreak >nul

cd /d d:\A_my_Python_programm\Facereco_Client
echo 运行API测试...
python test_api.py

echo 测试完成，按任意键关闭服务器窗口...
pause

taskkill /FI "WINDOWTITLE eq FastAPI Server" /T /F >nul 2>&1
echo 服务器已关闭
