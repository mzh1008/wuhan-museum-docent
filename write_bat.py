import io, os

bat = '''@echo off
title Museum Guide AI
cd /d "%~dp0llama"

echo [1/3] Starting guide service...
start "GuideServer" /min llama-server.exe -m "%~dp0museum_v3_q4km.gguf" --port 8080 --host 127.0.0.1 -ngl 99 --ctx-size 8192 --temp 0.7 --alias museum-v3

echo [2/3] Loading model, please wait...
:wait
ping -n 3 127.0.0.1 >nul
curl -s --fail -o nul http://127.0.0.1:8080/health
if errorlevel 1 goto wait

echo [3/3] Ready! Opening guide page...
start "" "%~dp0..\docent-web.html"
echo.
echo ==================================================
echo   Service is running. Close the "GuideServer"
echo   window (minimized in taskbar) to stop.
echo ==================================================
pause
'''

p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'museum_v3_gguf', '启动讲解员.bat')
data = bat.replace('\n', '\r\n')
io.open(p, 'w', encoding='gbk', newline='') .write(data)
print('已写入 GBK 编码 bat:', p, len(data), '字符')
