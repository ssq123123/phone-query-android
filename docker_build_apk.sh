#!/bin/bash
set -e

echo "🐳 Docker Android APK 构建器"
echo "=========================="

# 检查环境
echo "🔍 检查构建环境..."
python3 --version
java -version
echo "JAVA_HOME: $JAVA_HOME"

# 初始化buildozer
echo "🛠 初始化buildozer..."
if [ ! -d ".buildozer" ]; then
    buildozer init || true
fi

# 开始构建
echo "🚀 开始构建APK..."
buildozer android debug

# 检查结果
if [ -d "bin" ] && [ -f bin/*.apk ]; then
    echo "✅ APK构建成功!"
    ls -la bin/
    echo "APK大小:"
    du -h bin/*.apk
else
    echo "❌ APK构建失败"
    echo "检查构建日志:"
    if [ -f ".buildozer/android/platform/build-*/build/outputs/logs/buildozer.log" ]; then
        tail -50 .buildozer/android/platform/build-*/build/outputs/logs/buildozer.log
    fi
    exit 1
fi

echo "🎉 构建完成!"
