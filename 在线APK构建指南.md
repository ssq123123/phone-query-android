# 📱 在线Android APK构建服务指南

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
