@echo off
echo 🐳 使用Docker构建真正的Android APK
echo =====================================

REM 检查Docker
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker未安装，请先安装Docker Desktop
    echo 下载地址: https://www.docker.com/products/docker-desktop
    pause
    exit /b 1
)

echo ✅ Docker检查通过

REM 构建Docker镜像
echo 🔧 构建Android开发环境镜像...
docker build -f Dockerfile.android -t phonequery-android-builder .

if errorlevel 1 (
    echo ❌ Docker镜像构建失败
    pause
    exit /b 1
)

echo ✅ Docker镜像构建完成

REM 创建输出目录
if not exist "android_output" mkdir android_output

REM 运行APK构建
echo 🚀 开始构建真正的Android APK...
echo 注意: 首次构建可能需要30-60分钟下载Android SDK
docker run --rm -v "%CD%":/app -v "%CD%\android_output":/app/bin phonequery-android-builder

if errorlevel 1 (
    echo ❌ APK构建失败
    echo 💡 请检查:
    echo   1. 网络连接是否正常
    echo   2. Docker有足够的磁盘空间
    echo   3. buildozer.spec配置是否正确
    pause
    exit /b 1
)

echo 🎉 Android APK构建完成!
echo 📱 APK文件位置: android_output\
echo.
echo 💡 下一步:
echo 1. 将APK传输到Android设备
echo 2. 启用"未知来源"应用安装
echo 3. 安装并运行APK

explorer android_output
pause
