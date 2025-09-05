#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Android APK 构建脚本
使用Buildozer将Kivy应用打包为APK
"""

import os
import sys
import subprocess
import platform
import shutil

def check_system_requirements():
    """检查系统要求"""
    print("🔍 检查系统要求...")
    
    # 检查操作系统
    if platform.system() != 'Linux':
        print("⚠️  警告: Buildozer最好在Linux环境下使用")
        print("   推荐使用Ubuntu 20.04+ 或 WSL2")
        if platform.system() == 'Windows':
            print("   Windows用户请使用WSL2或Docker")
            return False
    
    # 检查Python版本
    python_version = sys.version_info
    if python_version.major != 3 or python_version.minor < 8:
        print("❌ Python版本需要3.8+")
        return False
    
    print("✅ 系统要求检查通过")
    return True

def install_buildozer():
    """安装Buildozer"""
    print("📦 安装Buildozer...")
    
    try:
        # 检查是否已安装
        subprocess.check_call(['buildozer', 'version'], 
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("✅ Buildozer已安装")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass
    
    try:
        # 安装系统依赖（Ubuntu/Debian）
        if platform.system() == 'Linux':
            print("  安装系统依赖...")
            deps_cmd = [
                'sudo', 'apt', 'update',
                '&&', 'sudo', 'apt', 'install', '-y',
                'python3-pip', 'build-essential', 'git', 'python3-dev',
                'ffmpeg', 'libsdl2-dev', 'libsdl2-image-dev',
                'libsdl2-mixer-dev', 'libsdl2-ttf-dev', 'libportmidi-dev',
                'libswscale-dev', 'libavformat-dev', 'libavcodec-dev',
                'zlib1g-dev', 'libgstreamer1.0', 'gstreamer1.0-plugins-base',
                'gstreamer1.0-plugins-good', 'openjdk-11-jdk'
            ]
            # 注意：这里需要手动运行，脚本中只是提示
            print("  请手动运行以下命令安装系统依赖:")
            print("  " + " ".join(deps_cmd))
        
        # 安装buildozer
        print("  安装buildozer...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'buildozer'])
        
        # 安装cython
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'cython'])
        
        print("✅ Buildozer安装完成")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Buildozer安装失败: {e}")
        return False

def setup_android_environment():
    """设置Android开发环境"""
    print("🔧 设置Android开发环境...")
    
    # 检查Android SDK
    android_home = os.environ.get('ANDROID_HOME') or os.environ.get('ANDROID_SDK_ROOT')
    if not android_home:
        print("⚠️  Android SDK未配置")
        print("   请设置ANDROID_HOME环境变量")
        print("   或者让Buildozer自动下载（需要较长时间）")
    else:
        print(f"✅ 找到Android SDK: {android_home}")
    
    # 检查Java
    try:
        result = subprocess.run(['java', '-version'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Java环境正常")
        else:
            print("❌ Java环境异常")
            return False
    except FileNotFoundError:
        print("❌ 未找到Java，请安装OpenJDK 11")
        return False
    
    return True

def prepare_mobile_app():
    """准备移动应用文件"""
    print("📱 准备移动应用文件...")
    
    # 检查主要文件
    required_files = [
        'mobile_app_main.py',
        'buildozer.spec',
        'mobile_requirements.txt'
    ]
    
    for file_name in required_files:
        if not os.path.exists(file_name):
            print(f"❌ 缺少文件: {file_name}")
            return False
    
    # 复制phone数据文件（如果存在）
    try:
        import phone
        import site
        
        phone_data_found = False
        for site_dir in site.getsitepackages():
            phone_dat = os.path.join(site_dir, 'phone', 'phone.dat')
            if os.path.exists(phone_dat):
                # 复制到项目目录
                os.makedirs('phone_data', exist_ok=True)
                shutil.copy2(phone_dat, 'phone_data/phone.dat')
                print(f"✅ 复制phone数据文件: {phone_dat}")
                phone_data_found = True
                break
        
        if not phone_data_found:
            print("⚠️  未找到phone.dat文件，将使用模拟数据")
    
    except ImportError:
        print("⚠️  phone库未安装，将使用模拟数据")
    
    print("✅ 移动应用文件准备完成")
    return True

def build_debug_apk():
    """构建调试版APK"""
    print("🚀 开始构建调试版APK...")
    
    try:
        # 初始化buildozer（首次运行）
        if not os.path.exists('.buildozer'):
            print("  初始化buildozer...")
            subprocess.check_call(['buildozer', 'android', 'debug'])
        else:
            print("  构建APK...")
            subprocess.check_call(['buildozer', 'android', 'debug'])
        
        print("✅ APK构建成功!")
        
        # 查找APK文件
        apk_path = find_apk_file()
        if apk_path:
            print(f"📱 APK文件位置: {apk_path}")
            return apk_path
        else:
            print("⚠️  APK文件未找到")
            return None
            
    except subprocess.CalledProcessError as e:
        print(f"❌ APK构建失败: {e}")
        return None
    except KeyboardInterrupt:
        print("❌ 用户取消构建")
        return None

def find_apk_file():
    """查找生成的APK文件"""
    bin_dir = './bin'
    if os.path.exists(bin_dir):
        for file_name in os.listdir(bin_dir):
            if file_name.endswith('.apk'):
                return os.path.join(bin_dir, file_name)
    return None

def build_release_apk():
    """构建发布版APK"""
    print("🚀 开始构建发布版APK...")
    print("⚠️  注意: 发布版需要签名密钥")
    
    try:
        subprocess.check_call(['buildozer', 'android', 'release'])
        print("✅ 发布版APK构建成功!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 发布版APK构建失败: {e}")
        return False

def install_on_device():
    """安装到设备"""
    apk_path = find_apk_file()
    if not apk_path:
        print("❌ 未找到APK文件")
        return False
    
    print("📱 安装到连接的设备...")
    try:
        subprocess.check_call(['adb', 'install', '-r', apk_path])
        print("✅ 应用安装成功!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 安装失败: {e}")
        print("   请确保:")
        print("   1. 设备已连接并开启USB调试")
        print("   2. 已安装ADB工具")
        return False
    except FileNotFoundError:
        print("❌ ADB工具未安装")
        print("   请安装Android SDK Platform Tools")
        return False

def main():
    """主函数"""
    print("📱 号码归属地查询助手 - Android APK构建工具")
    print("=" * 60)
    
    # 1. 检查系统要求
    if not check_system_requirements():
        print("❌ 系统要求不满足，构建终止")
        return False
    
    # 2. 准备应用文件
    if not prepare_mobile_app():
        print("❌ 应用文件准备失败")
        return False
    
    # 3. 安装buildozer
    if not install_buildozer():
        print("❌ Buildozer安装失败")
        return False
    
    # 4. 设置Android环境
    if not setup_android_environment():
        print("⚠️  Android环境设置不完整，但可以继续尝试构建")
    
    # 5. 构建APK
    print("\n选择构建类型:")
    print("1. 调试版APK (推荐)")
    print("2. 发布版APK")
    print("3. 构建并安装到设备")
    
    choice = input("请选择 (1-3): ").strip()
    
    if choice == '1':
        apk_path = build_debug_apk()
        if apk_path:
            print(f"\n🎉 构建完成! APK文件: {apk_path}")
            print("\n📋 下一步操作:")
            print("1. 将APK文件传输到Android设备")
            print("2. 在设备上启用'未知来源'安装")
            print("3. 点击APK文件进行安装")
        
    elif choice == '2':
        if build_release_apk():
            print("\n🎉 发布版构建完成!")
        
    elif choice == '3':
        apk_path = build_debug_apk()
        if apk_path:
            install_on_device()
    
    else:
        print("无效选择")
        return False
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        print("\n" + "=" * 60)
        if success:
            print("✅ 任务完成")
        else:
            print("❌ 任务失败")
    except KeyboardInterrupt:
        print("\n❌ 用户取消操作")
    except Exception as e:
        print(f"\n❌ 出现异常: {e}")
    
    input("\n按回车键退出...")