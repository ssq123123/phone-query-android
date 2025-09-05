#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
程序打包脚本
将123.py打包成exe可执行文件
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
import site

def check_and_install_pyinstaller():
    """检查并安装PyInstaller"""
    try:
        import PyInstaller
        print("✅ PyInstaller已安装")
        return True
    except ImportError:
        print("📦 正在安装PyInstaller...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
            print("✅ PyInstaller安装成功")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ PyInstaller安装失败: {e}")
            return False

def create_spec_file():
    """创建PyInstaller配置文件"""
    
    # 获取phone库的数据文件路径
    import site
    phone_data_path = None
    for site_dir in site.getsitepackages():
        phone_dir = os.path.join(site_dir, "phone")
        phone_dat = os.path.join(phone_dir, "phone.dat")
        if os.path.exists(phone_dat):
            phone_data_path = phone_dat
            break
    
    if not phone_data_path:
        # 尝试备用路径
        try:
            import phone
            phone_module_dir = os.path.dirname(phone.__file__)
            phone_dat = os.path.join(phone_module_dir, "phone.dat")
            if os.path.exists(phone_dat):
                phone_data_path = phone_dat
        except ImportError:
            pass
    
    # 构建datas列表
    datas_list = []
    if phone_data_path:
        datas_list.append(f"('{phone_data_path}', 'phone')")
        print(f"📄 找到phone数据文件: {phone_data_path}")
    else:
        print("⚠️ 警告: 未找到phone数据文件，可能导致运行错误")
    
    datas_str = ',\n        '.join(datas_list) if datas_list else ''
    
    spec_content = f'''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['123.py'],
    pathex=['.'],
    binaries=[],
    datas=[
        {datas_str}
    ],
    hiddenimports=[
        'customtkinter',
        'tkinter',
        'xlwings',
        'phone',
        'openpyxl',
        'win32com',
        'win32com.client',
        'pythoncom',
        'pywintypes',
        'smtplib',
        'email.mime.text',
        'email.mime.multipart',
        'email.header',
        'platform',
        'uuid',
        'json',
        'datetime',
        'threading',
        'socket',
        'functools'
    ],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='号码归属地查询助手',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # 不显示控制台窗口
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='app_icon.ico'  # 如果有图标文件
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='号码归属地查询助手'
)
'''
    
    with open('phone_checker.spec', 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    print("📝 已创建PyInstaller配置文件")

def build_exe():
    """执行打包"""
    print("🚀 开始打包程序...")
    
    try:
        # 使用spec文件打包
        subprocess.check_call([
            sys.executable, "-m", "PyInstaller",
            "--clean",
            "phone_checker.spec"
        ])
        print("✅ 程序打包成功！")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 打包失败: {e}")
        return False

def create_app_icon():
    """创建应用图标（如果不存在）"""
    icon_path = "app_icon.ico"
    if not os.path.exists(icon_path):
        print("ℹ️ 未找到图标文件，将使用默认图标")
        # 可以在这里添加创建默认图标的代码
        return False
    return True

def cleanup_build_files():
    """清理构建文件"""
    print("🧹 清理构建文件...")
    
    dirs_to_remove = ['build', '__pycache__']
    files_to_remove = ['phone_checker.spec']
    
    for dir_name in dirs_to_remove:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"   删除目录: {dir_name}")
    
    for file_name in files_to_remove:
        if os.path.exists(file_name):
            os.remove(file_name)
            print(f"   删除文件: {file_name}")

def copy_additional_files():
    """复制附加文件到输出目录"""
    dist_dir = "dist/号码归属地查询助手"
    if os.path.exists(dist_dir):
        # 复制说明文件
        additional_files = [
            "README.md",
            "快速访问功能说明.md", 
            "首次注册功能说明.md",
            "文件历史记录功能说明.md"
        ]
        
        for file_name in additional_files:
            if os.path.exists(file_name):
                shutil.copy2(file_name, dist_dir)
                print(f"   复制文件: {file_name}")

def main():
    """主函数"""
    print("📱 号码归属地查询助手 - 程序打包工具")
    print("=" * 50)
    
    # 检查当前目录
    if not os.path.exists("123.py"):
        print("❌ 未找到主程序文件 123.py")
        return False
    
    # 检查并安装PyInstaller
    if not check_and_install_pyinstaller():
        return False
    
    # 创建图标
    create_app_icon()
    
    # 创建配置文件
    create_spec_file()
    
    # 执行打包
    if not build_exe():
        return False
    
    # 复制附加文件
    copy_additional_files()
    
    # 清理构建文件
    cleanup_build_files()
    
    print("\n🎉 打包完成！")
    print("📁 可执行文件位置: dist/号码归属地查询助手/")
    print("💡 您可以将整个 dist/号码归属地查询助手/ 文件夹分发给用户")
    
    return True

if __name__ == "__main__":
    success = main()
    input("\n按回车键退出...")
    sys.exit(0 if success else 1)