#!/bin/bash
# Docker容器内的构建脚本

echo "🐳 Docker环境APK构建"
echo "==================="

# 检查环境
echo "🔍 检查构建环境..."
python3 --version
java -version
buildozer --version

# 准备phone数据文件
echo "📂 准备数据文件..."
if [ -f "/app/phone_data/phone.dat" ]; then
    echo "✅ 找到phone数据文件"
else
    echo "⚠️  使用模拟数据模式"
fi

# 开始构建
echo "🚀 开始构建APK..."
cd /app

# 清理之前的构建
if [ -d ".buildozer" ]; then
    echo "🧹 清理之前的构建..."
    rm -rf .buildozer
fi

# 执行构建
buildozer android debug

# 检查构建结果
if [ -f "bin/*.apk" ]; then
    echo "✅ APK构建成功!"
    ls -la bin/
else
    echo "❌ APK构建失败"
    exit 1
fi

echo "🎉 构建完成!"