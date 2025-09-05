@echo off
echo 🐳 使用Docker构建Android APK
echo ================================

REM 检查Docker是否安装
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker未安装或未启动
    echo 请先安装Docker Desktop并启动
    pause
    exit /b 1
)

echo ✅ Docker环境检查通过

REM 构建Docker镜像
echo 🔧 构建Docker镜像...
docker build -t phonequery-builder .

if errorlevel 1 (
    echo ❌ Docker镜像构建失败
    pause
    exit /b 1
)

echo ✅ Docker镜像构建完成

REM 运行构建容器
echo 🚀 开始APK构建...
docker run --rm -v "%CD%":/app phonequery-builder

if errorlevel 1 (
    echo ❌ APK构建失败
    pause
    exit /b 1
)

echo 🎉 APK构建完成!
echo 📱 APK文件位置: bin/
pause