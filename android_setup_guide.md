# 📱 Android APK打包完整指南

## 🎯 项目概述

基于您之前的号码归属地查询助手，我已经为您创建了完整的Android APK打包解决方案。

## 📋 已创建的文件

### 核心应用文件
- **`mobile_app_main.py`** - 基于Kivy的移动版主程序
  - 保持了原有的核心功能
  - 支持ssq快速访问
  - 移动端优化的UI界面
  - 触摸友好的操作体验

### 构建配置文件  
- **`buildozer.spec`** - Buildozer配置文件
- **`mobile_requirements.txt`** - 移动端依赖列表
- **`build_apk.py`** - 自动化构建脚本

## 🚀 快速开始

### 方案1: Linux环境构建 (推荐)
```bash
# 1. 在Ubuntu 20.04+ 或 WSL2中运行
python build_apk.py

# 2. 按照提示安装依赖
sudo apt update
sudo apt install -y python3-pip build-essential git python3-dev ffmpeg libsdl2-dev libsdl2-image-dev libsdl2-mixer-dev libsdl2-ttf-dev libportmidi-dev libswscale-dev libavformat-dev libavcodec-dev zlib1g-dev libgstreamer1.0 gstreamer1.0-plugins-base gstreamer1.0-plugins-good openjdk-11-jdk

# 3. 安装Python依赖
pip install buildozer cython

# 4. 构建APK
buildozer android debug
```

### 方案2: 云端构建服务
使用GitHub Actions或其他CI/CD服务进行云端构建。

### 方案3: Docker容器构建
```bash
# 使用专门的Docker镜像
docker run --rm -v "$PWD":/app kivy/buildozer android debug
```

## 💡 核心特性

### 移动版功能
- ✅ **号码查询**: 支持手机号码归属地查询
- ✅ **历史记录**: 自动保存查询历史
- ✅ **快速访问**: 支持ssq快速登录
- ✅ **用户系统**: 完整的注册/登录功能
- ✅ **触摸优化**: 专为移动设备优化的界面

### 技术亮点
- 🎨 **现代UI**: 基于Kivy的流畅界面
- 📱 **响应式**: 自适应不同屏幕尺寸
- 🔄 **异步处理**: 后台查询不阻塞UI
- 💾 **本地存储**: JSON格式的数据持久化
- 🛡️ **容错处理**: 完善的错误处理机制

## 🛠 构建流程详解

### 步骤1: 环境准备
1. **Linux环境**: Ubuntu 20.04+ 或 WSL2
2. **Python**: 3.8+ 版本
3. **Java**: OpenJDK 11
4. **Android SDK**: 自动下载或手动配置

### 步骤2: 依赖安装
```bash
# 系统依赖
sudo apt install build-essential git python3-dev

# Python依赖  
pip install kivy buildozer cython

# 可选: phone库 (用于真实数据)
pip install phone
```

### 步骤3: 项目配置
- 编辑 `buildozer.spec` 调整应用信息
- 添加图标文件 (可选)
- 配置权限和依赖

### 步骤4: 构建APK
```bash
# 初始构建 (首次较慢)
buildozer android debug

# 后续构建
buildozer android debug

# 发布版本
buildozer android release
```

### 步骤5: 测试安装
```bash
# 安装到连接的设备
adb install bin/phonequery-*-debug.apk

# 或手动传输APK到设备安装
```

## 📱 应用特点

### 界面设计
- **登录界面**: 简洁的邮箱/密码输入
- **主界面**: 号码输入和查询结果显示
- **历史界面**: 可滚动的查询历史列表
- **快速访问**: ssq快捷登录支持

### 功能亮点
- **智能查询**: 输入验证和格式检查
- **实时反馈**: 查询进度和结果提示
- **数据缓存**: 本地历史记录存储
- **用户体验**: 流畅的动画和交互

## 🔧 自定义选项

### 应用信息修改
编辑 `buildozer.spec` 文件:
```ini
title = 您的应用名称
package.name = yourappname
package.domain = com.yourcompany.app
```

### 添加应用图标
1. 准备512x512的PNG图标
2. 保存为 `icon.png`
3. 在buildozer.spec中启用图标配置

### 权限配置
根据需要添加Android权限:
```ini
android.permissions = INTERNET,ACCESS_NETWORK_STATE,WRITE_EXTERNAL_STORAGE
```

## 🎯 部署建议

### 开发版本
- 使用debug模式快速测试
- 通过USB调试安装到设备
- 适合功能开发和测试

### 发布版本
- 使用release模式构建
- 需要配置签名密钥
- 适合应用商店发布

### 分发方式
1. **直接分发**: 提供APK文件下载
2. **应用商店**: 上传到Google Play等
3. **企业分发**: 内部测试和使用

## 📋 故障排除

### 常见问题
1. **构建失败**: 检查依赖和环境配置
2. **APK过大**: 优化依赖和资源文件
3. **运行崩溃**: 查看logcat日志
4. **权限问题**: 检查Android权限配置

### 调试技巧
```bash
# 查看构建日志
buildozer android debug -v

# 查看设备日志
adb logcat | grep python

# 清理缓存
buildozer android clean
```

## 🎉 总结

您现在拥有了一个完整的Android APK打包解决方案！

**下一步操作**:
1. 准备Linux环境 (WSL2 或 Ubuntu)
2. 运行 `python build_apk.py` 开始构建
3. 测试APK文件功能
4. 根据需要进行自定义调整

这个移动版本保持了原有程序的核心功能，同时针对移动设备进行了优化，支持您喜欢的ssq快速访问功能，并提供了良好的用户体验。

---

🚀 **现在就开始构建您的Android应用吧！**