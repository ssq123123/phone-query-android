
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
