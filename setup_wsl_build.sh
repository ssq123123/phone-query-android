#!/bin/bash
# WSL2 Ubuntu环境下的APK构建脚本

echo "📱 在WSL2中构建Android APK"
echo "================================"

# 1. 更新系统
echo "🔄 更新系统包..."
sudo apt update && sudo apt upgrade -y

# 2. 安装必要的系统依赖
echo "📦 安装系统依赖..."
sudo apt install -y \
    python3 python3-pip python3-dev \
    build-essential git \
    openjdk-11-jdk \
    ffmpeg \
    libsdl2-dev libsdl2-image-dev libsdl2-mixer-dev libsdl2-ttf-dev \
    libportmidi-dev libswscale-dev libavformat-dev libavcodec-dev \
    zlib1g-dev \
    libgstreamer1.0 gstreamer1.0-plugins-base gstreamer1.0-plugins-good \
    autotools-dev autoconf libtool pkg-config

# 3. 安装Python依赖
echo "🐍 安装Python依赖..."
pip3 install --upgrade pip
pip3 install buildozer cython

# 4. 安装Kivy依赖
echo "🎨 安装Kivy依赖..."
pip3 install kivy kivymd phone

# 5. 设置Java环境变量
echo "☕ 配置Java环境..."
export JAVA_HOME="/usr/lib/jvm/java-11-openjdk-amd64"
export PATH=$PATH:$JAVA_HOME/bin
echo 'export JAVA_HOME="/usr/lib/jvm/java-11-openjdk-amd64"' >> ~/.bashrc
echo 'export PATH=$PATH:$JAVA_HOME/bin' >> ~/.bashrc

# 6. 复制项目文件到WSL
echo "📂 准备项目文件..."
# 注意：需要从Windows目录复制文件到WSL
# cp /mnt/c/Users/苏世奇/Desktop/测试/* ./

# 7. 开始构建
echo "🚀 开始构建APK..."
echo "请在WSL中执行以下命令："
echo "cd /mnt/c/Users/苏世奇/Desktop/测试"
echo "buildozer android debug"

echo "✅ 环境准备完成！"
echo "💡 下一步："
echo "1. 启动WSL2 Ubuntu"
echo "2. 运行此脚本安装依赖"
echo "3. 导航到项目目录"
echo "4. 执行 buildozer android debug"