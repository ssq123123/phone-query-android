@echo off
echo 🌟 一键上传到GitHub并获得真正的Android APK
echo ==========================================

REM 检查git是否安装
git --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Git未安装，请先安装Git
    echo 下载地址: https://git-scm.com/download/win
    pause
    exit /b 1
)

echo ✅ Git检查通过

REM 初始化git仓库
echo 📁 初始化Git仓库...
git init

REM 添加所有文件
echo 📄 添加项目文件...
git add .

REM 提交代码
echo 💾 提交代码...
git commit -m "🚀 Initial commit: Phone Query Android App with APK build support

Features:
- 📱 Android APK support via GitHub Actions
- 🔍 Real phone number location query
- 🚀 SSQ quick access login
- 📋 Query history management  
- 👤 User registration/login system
- 🎨 Material Design UI

Build methods:
- ☁️ GitHub Actions (automatic)
- 🐳 Docker build
- 📱 Termux build
- 🌐 Online build services"

echo.
echo 🎯 下一步操作指南:
echo.
echo 1️⃣ 在GitHub上创建新仓库:
echo   • 访问 https://github.com/new
echo   • 仓库名称建议: phone-query-android
echo   • 选择Public（公开）
echo   • 不要初始化README
echo.
echo 2️⃣ 复制以下命令并运行:
echo.
echo   git remote add origin https://github.com/你的用户名/phone-query-android.git
echo   git branch -M main
echo   git push -u origin main
echo.
echo 3️⃣ 构建APK:
echo   • 推送完成后，GitHub自动开始构建APK
echo   • 访问仓库的Actions页面查看进度
echo   • 构建完成后在Artifacts中下载APK
echo.
echo 📱 预计构建时间: 20-40分钟
echo 📦 APK大小: 约15-25MB
echo.
echo 🎉 然后您就有了真正的Android APK！

pause