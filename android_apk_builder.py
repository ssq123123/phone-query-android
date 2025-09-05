#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Android APK 真正构建器
使用Python-for-Android或在线服务构建真正的APK
"""

import os
import sys
import subprocess
import tempfile
import zipfile
import requests
import json

class AndroidAPKBuilder:
    def __init__(self):
        self.project_name = "PhoneQueryApp"
        self.package_name = "com.phonequery.app"
        
    def check_buildozer_available(self):
        """检查buildozer是否可用"""
        try:
            result = subprocess.run(['buildozer', 'version'], 
                                  capture_output=True, text=True, timeout=10)
            return result.returncode == 0
        except:
            return False
    
    def install_termux_buildozer(self):
        """在Termux中安装buildozer的说明"""
        termux_instructions = """
# 在Android Termux中构建APK的完整指南

## 1. 安装Termux
从F-Droid或Google Play安装Termux应用

## 2. 在Termux中安装依赖
```bash
pkg update && pkg upgrade -y
pkg install -y python git clang make cmake ninja autoconf automake libtool pkg-config
pkg install -y libffi-dev openssl-dev libzmq-dev
pip install --upgrade pip
pip install buildozer cython
```

## 3. 复制项目文件到Termux
将以下文件复制到Termux的storage/shared目录：
- mobile_app_main.py
- buildozer.spec  
- mobile_requirements.txt

## 4. 在Termux中构建APK
```bash
cd /sdcard/PhoneQueryApp
buildozer android debug
```

## 5. 获取APK文件
构建完成后，APK文件将位于 bin/ 目录中
"""
        
        with open('Termux_APK构建指南.md', 'w', encoding='utf-8') as f:
            f.write(termux_instructions)
        
        print("📱 已创建Termux构建指南")
        return True
    
    def create_github_actions_workflow(self):
        """创建GitHub Actions工作流进行云构建"""
        
        workflow_content = """name: Build Android APK

on:
  push:
    branches: [ main, master ]
  pull_request:
    branches: [ main, master ]
  workflow_dispatch:
    inputs:
      debug_enabled:
        description: 'Enable debug mode'
        required: false
        default: 'false'

jobs:
  build-apk:
    runs-on: ubuntu-latest
    
    steps:
    - name: Checkout code
      uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'
    
    - name: Cache buildozer global directory
      uses: actions/cache@v3
      with:
        path: .buildozer_global
        key: buildozer-global-${{ hashFiles('buildozer.spec') }}
    
    - name: Cache buildozer directory
      uses: actions/cache@v3  
      with:
        path: .buildozer
        key: buildozer-${{ hashFiles('buildozer.spec') }}-${{ hashFiles('mobile_requirements.txt') }}
    
    - name: Install system dependencies
      run: |
        sudo apt update
        sudo apt install -y \\
          build-essential git python3-dev \\
          openjdk-11-jdk \\
          ffmpeg \\
          libsdl2-dev libsdl2-image-dev libsdl2-mixer-dev libsdl2-ttf-dev \\
          libportmidi-dev libswscale-dev libavformat-dev libavcodec-dev \\
          zlib1g-dev \\
          libgstreamer1.0-dev gstreamer1.0-plugins-base gstreamer1.0-plugins-good \\
          autotools-dev autoconf libtool pkg-config \\
          zip unzip
    
    - name: Install Python dependencies
      run: |
        python -m pip install --upgrade pip
        pip install buildozer cython
        pip install -r mobile_requirements.txt
    
    - name: Setup Java environment
      run: |
        export JAVA_HOME="/usr/lib/jvm/java-11-openjdk-amd64"
        echo "JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64" >> $GITHUB_ENV
        echo "/usr/lib/jvm/java-11-openjdk-amd64/bin" >> $GITHUB_PATH
    
    - name: Setup buildozer
      run: |
        # Create buildozer global dir
        mkdir -p ~/.buildozer
        
        # Accept Android SDK licenses
        export BUILDOZER_LOG_LEVEL=2
        buildozer android update || true
    
    - name: Build APK
      run: |
        export BUILDOZER_LOG_LEVEL=2
        buildozer android debug
      env:
        JAVA_HOME: /usr/lib/jvm/java-11-openjdk-amd64
    
    - name: Upload APK artifact
      uses: actions/upload-artifact@v3
      with:
        name: phone-query-apk-debug
        path: bin/*.apk
        retention-days: 30
    
    - name: List APK info
      run: |
        if [ -f bin/*.apk ]; then
          echo "APK files created:"
          ls -la bin/*.apk
          echo "APK size:"
          du -h bin/*.apk
        else
          echo "No APK file found!"
          exit 1
        fi
    
    - name: Create Release (if tagged)
      if: startsWith(github.ref, 'refs/tags/v')
      uses: actions/create-release@v1
      env:
        GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
      with:
        tag_name: ${{ github.ref }}
        release_name: Phone Query App ${{ github.ref }}
        draft: false
        prerelease: false
        
    - name: Upload Release Asset (if tagged)
      if: startsWith(github.ref, 'refs/tags/v')
      uses: actions/upload-release-asset@v1
      env:
        GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
      with:
        upload_url: ${{ steps.create_release.outputs.upload_url }}
        asset_path: bin/*.apk
        asset_name: PhoneQueryApp.apk
        asset_content_type: application/vnd.android.package-archive
"""
        
        # 创建.github/workflows目录
        os.makedirs('.github/workflows', exist_ok=True)
        
        with open('.github/workflows/build-android-apk.yml', 'w', encoding='utf-8') as f:
            f.write(workflow_content)
        
        print("☁️ 已创建GitHub Actions工作流")
        return True
    
    def create_docker_solution(self):
        """创建Docker构建解决方案"""
        
        # 更新Dockerfile
        dockerfile_content = """FROM ubuntu:20.04

# 设置非交互模式
ENV DEBIAN_FRONTEND=noninteractive
ENV JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64

# 更新系统并安装基础依赖
RUN apt-get update && apt-get install -y \\
    python3 python3-pip python3-dev \\
    build-essential git \\
    openjdk-11-jdk \\
    wget curl unzip \\
    autotools-dev autoconf automake libtool pkg-config \\
    zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 \\
    libffi-dev libssl-dev \\
    ccache && \\
    apt-get clean && \\
    rm -rf /var/lib/apt/lists/*

# 安装Python依赖
RUN pip3 install --upgrade pip setuptools wheel
RUN pip3 install buildozer cython

# 设置工作目录
WORKDIR /app

# 复制项目文件
COPY . .

# 安装项目依赖
RUN pip3 install -r mobile_requirements.txt || true

# 设置环境变量
ENV PATH="/usr/lib/jvm/java-11-openjdk-amd64/bin:$PATH"
ENV BUILDOZER_LOG_LEVEL=2

# 构建脚本
COPY docker_build_apk.sh /app/
RUN chmod +x /app/docker_build_apk.sh

# 暴露构建目录
VOLUME ["/app/bin"]

# 默认命令
CMD ["./docker_build_apk.sh"]
"""
        
        with open('Dockerfile.android', 'w', encoding='utf-8') as f:
            f.write(dockerfile_content)
        
        # Docker构建脚本
        build_script = """#!/bin/bash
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
"""
        
        with open('docker_build_apk.sh', 'w', encoding='utf-8') as f:
            f.write(build_script)
        
        # Docker构建命令
        docker_build_cmd = """@echo off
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
docker run --rm -v "%CD%":/app -v "%CD%\\android_output":/app/bin phonequery-android-builder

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
echo 📱 APK文件位置: android_output\\
echo.
echo 💡 下一步:
echo 1. 将APK传输到Android设备
echo 2. 启用"未知来源"应用安装
echo 3. 安装并运行APK

explorer android_output
pause
"""
        
        with open('build_real_apk.bat', 'w', encoding='utf-8') as f:
            f.write(docker_build_cmd)
        
        print("🐳 已创建Docker APK构建方案")
        return True
    
    def create_online_build_guide(self):
        """创建在线构建服务指南"""
        
        online_guide = """# 📱 在线Android APK构建服务指南

## 🌟 推荐的在线构建服务

### 1. GitHub Actions (免费，推荐)
- **优点**: 完全免费，自动化构建
- **使用**: 上传代码到GitHub，自动触发构建
- **文件**: 已创建 `.github/workflows/build-android-apk.yml`

**使用步骤:**
1. 在GitHub创建新仓库
2. 上传所有项目文件
3. 推送到main分支
4. GitHub自动开始构建APK
5. 在Actions页面下载构建好的APK

### 2. Replit (在线开发环境)
- **网址**: https://replit.com
- **优点**: 在线Linux环境，支持buildozer
- **使用**: 创建Python项目，上传文件后运行构建

**操作步骤:**
1. 注册Replit账号
2. 创建新的Python项目
3. 上传项目文件
4. 在Shell中运行: `pip install buildozer && buildozer android debug`

### 3. Gitpod (免费在线IDE)
- **网址**: https://gitpod.io  
- **优点**: 完整的Linux开发环境
- **使用**: 连接GitHub仓库，自动配置环境

### 4. CodeSandbox (在线代码编辑器)
- **网址**: https://codesandbox.io
- **优点**: 支持容器环境
- **使用**: 创建容器项目，运行buildozer

## 🚀 最简单的方法: GitHub Actions

### 步骤1: 准备文件
确保以下文件在项目目录中:
- `mobile_app_main.py` (主应用)
- `buildozer.spec` (构建配置)
- `mobile_requirements.txt` (依赖列表)
- `.github/workflows/build-android-apk.yml` (构建工作流)

### 步骤2: 上传到GitHub
```bash
# 初始化git仓库
git init
git add .
git commit -m "Initial commit: Phone Query Android App"

# 添加远程仓库并推送
git remote add origin https://github.com/你的用户名/phone-query-android.git
git push -u origin main
```

### 步骤3: 等待构建完成
- 访问GitHub仓库的Actions页面
- 等待构建完成(大约20-40分钟)
- 下载Artifacts中的APK文件

### 步骤4: 安装APK
1. 将APK传输到Android设备
2. 在设置中启用"未知来源"应用安装
3. 点击APK文件进行安装

## 📋 本地构建替代方案

如果需要本地构建，推荐以下环境:

### 1. WSL2 + Ubuntu
```bash
# 安装WSL2
wsl --install

# 在WSL2中安装依赖
sudo apt update
sudo apt install buildozer
cd /mnt/c/Users/你的用户名/Desktop/测试
buildozer android debug
```

### 2. VirtualBox虚拟机
- 安装Ubuntu 20.04虚拟机
- 配置Android开发环境
- 运行buildozer构建

### 3. 双系统/Linux电脑
在真实Linux环境中构建是最稳定的方案

## 🎯 构建时间预估

- **首次构建**: 30-60分钟 (下载Android SDK)
- **后续构建**: 5-15分钟
- **在线构建**: 20-40分钟 (包括环境准备)

## 🔧 故障排除

### 常见问题:
1. **网络问题**: 确保能访问Android SDK下载地址
2. **空间不足**: 至少需要5GB可用空间
3. **权限问题**: 确保有足够的文件写入权限
4. **依赖缺失**: 按照错误信息安装缺失的系统依赖

### 解决方案:
- 使用国内Android SDK镜像
- 清理buildozer缓存: `buildozer android clean`
- 重新初始化: `buildozer init`

## 🎉 成功标志

构建成功后，您将得到:
- `.apk` 文件 (通常在 `bin/` 目录)
- 文件大小约15-30MB
- 可以在Android设备上直接安装运行

**立即开始您的真正Android APK构建之旅！** 🚀
"""
        
        with open('在线APK构建指南.md', 'w', encoding='utf-8') as f:
            f.write(online_guide)
        
        print("☁️ 已创建在线构建指南")
        return True
    
    def run(self):
        """运行APK构建器"""
        print("🚀 Android APK 真正构建器")
        print("=" * 40)
        
        print("正在为您准备多种APK构建方案...")
        
        # 创建各种构建方案
        self.create_github_actions_workflow()
        self.create_docker_solution() 
        self.install_termux_buildozer()
        self.create_online_build_guide()
        
        print("\n🎯 可用的真正APK构建方案:")
        print("1. 🌟 GitHub Actions (推荐) - 完全免费的云构建")
        print("2. 🐳 Docker构建 - 本地容器化构建") 
        print("3. 📱 Termux构建 - 直接在Android设备上构建")
        print("4. ☁️ 在线服务 - 使用Replit、Gitpod等")
        
        print("\n📋 下一步操作:")
        print("• 最简单: 上传到GitHub，使用Actions自动构建APK")
        print("• 本地构建: 运行 build_real_apk.bat (需要Docker)")
        print("• 移动构建: 参考 Termux_APK构建指南.md")
        print("• 在线构建: 参考 在线APK构建指南.md")
        
        print("\n🎉 所有真正APK构建方案已准备完毕!")

if __name__ == "__main__":
    builder = AndroidAPKBuilder()
    builder.run()
    input("\n按回车键退出...")