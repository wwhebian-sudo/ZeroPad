@echo off
title ZeroPad 零控台 PC 伴侣服务
start "" "http://localhost:8765"
python "%~dp0zeropad_pc.py"
pause
