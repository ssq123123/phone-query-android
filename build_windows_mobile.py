#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Windows版移动界面打包脚本
将Kivy移动版界面打包为Windows exe
"""

import os
import sys
import subprocess
import shutil

def install_requirements():
    """安装所需依赖"""
    print("📦 安装移动版依赖...")
    
    requirements = [
        "kivy>=2.1.0",
        "kivymd>=1.0.0", 
        "pyinstaller>=5.0.0",
        "phone>=0.4.0"
    ]
    
    for req in requirements:
        try:
            print(f"   安装 {req}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", req], 
                                stdout=subprocess.DEVNULL)
        except subprocess.CalledProcessError:
            print(f"   ⚠️ {req} 安装失败，将尝试继续...")
    
    print("✅ 依赖安装完成")

def prepare_mobile_data():
    """准备移动版数据文件"""
    print("📂 准备移动版数据...")
    
    try:
        # 复制phone数据文件
        import site
        phone_data_found = False
        
        for site_dir in site.getsitepackages():
            phone_dat = os.path.join(site_dir, 'phone', 'phone.dat')
            if os.path.exists(phone_dat):
                os.makedirs('mobile_data', exist_ok=True)
                shutil.copy2(phone_dat, 'mobile_data/phone.dat')
                print(f"✅ 复制phone数据: {phone_dat}")
                phone_data_found = True
                break
        
        if not phone_data_found:
            print("⚠️ 未找到phone.dat，将使用模拟数据")
    
    except Exception as e:
        print(f"⚠️ 数据准备失败: {e}")
    
    return True

def build_mobile_exe():
    """构建移动版exe"""
    print("🚀 构建移动版Windows程序...")
    
    # 找到phone数据文件路径
    phone_data_path = None
    try:
        import site
        for site_dir in site.getsitepackages():
            phone_dat = os.path.join(site_dir, 'phone', 'phone.dat')
            if os.path.exists(phone_dat):
                phone_data_path = phone_dat
                break
    except:
        pass
    
    # 构建PyInstaller命令
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--windowed", 
        "--name", "号码查询移动版",
        "--hidden-import", "kivy",
        "--hidden-import", "kivymd",
        "--hidden-import", "phone",
        "--collect-all", "kivy",
        "--collect-all", "kivymd",
        "--distpath", "发布版本_移动版",
        "mobile_app_main.py"
    ]
    
    # 添加phone数据文件
    if phone_data_path:
        cmd.extend(["--add-data", f"{phone_data_path};phone"])
        print(f"📄 包含数据文件: {phone_data_path}")
    
    try:
        print("命令:", ' '.join(cmd))
        subprocess.check_call(cmd)
        print("✅ 移动版exe构建成功！")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 构建失败: {e}")
        return False

def main():
    """主函数"""
    print("📱 号码查询助手 - 移动版Windows构建")
    print("=" * 50)
    
    # 检查文件
    if not os.path.exists("mobile_app_main.py"):
        print("❌ 未找到 mobile_app_main.py")
        return False
    
    # 安装依赖
    install_requirements()
    
    # 准备数据
    prepare_mobile_data()
    
    # 构建exe
    success = build_mobile_exe()
    
    if success:
        print("\n🎉 构建完成！")
        print("📁 输出位置: 发布版本_移动版/号码查询移动版.exe")
        print("💡 这是移动界面的Windows版本，具有触摸友好的界面")
        
        # 打开输出目录
        try:
            subprocess.Popen(f'explorer "发布版本_移动版"')
        except:
            pass
    
    return success

if __name__ == "__main__":
    success = main()
    print("\n" + "="*50)
    input("按回车键退出...")
    sys.exit(0 if success else 1)