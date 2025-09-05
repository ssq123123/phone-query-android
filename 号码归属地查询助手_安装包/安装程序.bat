@echo off
chcp 65001 >nul
title 号码归属地查询助手 - 安装程序

echo.
echo ========================================
echo    号码归属地查询助手 - 智能安装程序
echo ========================================
echo.

REM 检查Python环境
python --version >nul 2>&1
if errorlevel 1 (
    echo 检测到Python环境，将启动安装指导...
    echo.
) else (
    echo 检测到Python环境
)

echo 正在启动安装程序...
echo.

python installer.py

echo.
echo 安装程序已结束
pause
