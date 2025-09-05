@echo off
chcp 65001 >nul
title 号码归属地查询助手 - 一键打包工具

echo.
echo ========================================
echo    号码归属地查询助手 - 一键打包工具
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未检测到Python环境
    echo 请先安装Python 3.7或更高版本
    echo 下载地址: https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

echo ✅ 检测到Python环境
echo.

REM 运行打包脚本
echo 🚀 开始打包程序...
echo.

python quick_build.py

if errorlevel 1 (
    echo.
    echo ❌ 打包失败，请检查错误信息
) else (
    echo.
    echo ✅ 打包成功完成！
)

echo.
pause