[app]

# 应用基本信息
title = 号码归属地查询助手
package.name = phonequery
package.domain = com.phonequery.app

# 源码配置
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,md
source.exclude_dirs = tests,bin,venv,__pycache__,build,dist,发布版本*

# 应用版本
version = 2.0
version.regex = __version__ = ['"]([^'"]*)['"]
version.filename = %(source.dir)s/mobile_app_main.py

# 应用入口
main = mobile_app_main.py

# 应用需求
requirements = python3,kivy==2.1.0,kivymd,plyer

# 图标和启动画面（可选）
#icon.filename = %(source.dir)s/icon.png
#presplash.filename = %(source.dir)s/presplash.png

# 应用方向
orientation = portrait

# 服务配置
#services = NAME:ENTRYPOINT_TO_PY,NAME2:ENTRYPOINT2_TO_PY

[buildozer]

# 构建目录
log_level = 2
#build_dir = ./.buildozer
#bin_dir = ./bin

# Android 配置
[android]

# Android SDK/NDK配置
android.sdk_path = 
android.ndk_path = 
android.gradle_dependencies = 

# Android权限
android.permissions = INTERNET,ACCESS_NETWORK_STATE,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE

# Android API配置
android.api = 31
android.minapi = 21
android.ndk_api = 21

# Android架构
android.archs = arm64-v8a,armeabi-v7a

# 包配置
android.accept_sdk_license = True
android.skip_update = False
android.logcat_filters = *:S python:D

# Release配置
[buildozer:release]
android.debug = 0