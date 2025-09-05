#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速打包脚本 - 一键将123.py打包成exe
"""

import os
import sys
import subprocess
import shutil
import site

def install_requirements():
    """安装所需依赖"""
    print("📦 正在安装打包所需的依赖...")
    
    requirements = [
        "pyinstaller>=5.0.0",
        "customtkinter>=5.0.0", 
        "xlwings>=0.30.0",
        "openpyxl>=3.1.0",
        "pywin32>=306"
    ]
    
    for req in requirements:
        try:
            print(f"   安装 {req}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", req], 
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except subprocess.CalledProcessError:
            print(f"   ⚠️ {req} 安装失败，将尝试继续...")
    
    print("✅ 依赖安装完成")

def build_executable():
    """使用PyInstaller打包程序"""
    print("🚀 正在打包程序为exe...")
    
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
        import phone
        phone_module_dir = os.path.dirname(phone.__file__)
        phone_dat = os.path.join(phone_module_dir, "phone.dat")
        if os.path.exists(phone_dat):
            phone_data_path = phone_dat
    
    # PyInstaller命令
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",  # 打包成单个exe文件
        "--windowed", # 不显示控制台窗口
        "--name", "号码归属地查询助手",
        "--add-data", "*.md;.",  # 包含说明文档
        "--hidden-import", "customtkinter",
        "--hidden-import", "xlwings", 
        "--hidden-import", "openpyxl",
        "--hidden-import", "win32com.client",
        "--hidden-import", "phone",
        "--distpath", "发布版本",  # 输出目录
        "--clean",  # 清理临时文件
        "123.py"
    ]
    
    # 添加phone数据文件
    if phone_data_path:
        cmd.extend(["--add-data", f"{phone_data_path};phone"])
        print(f"📄 找到phone数据文件: {phone_data_path}")
    else:
        print("⚠️ 警告: 未找到phone数据文件，可能导致运行错误")
    
    try:
        subprocess.check_call(cmd)
        print("✅ 打包成功！")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 打包失败: {e}")
        return False

def create_distribution_package():
    """创建完整的分发包"""
    print("📁 正在创建分发包...")
    
    dist_dir = "发布版本"
    package_dir = os.path.join(dist_dir, "号码归属地查询助手_完整版")
    
    # 创建分发目录
    os.makedirs(package_dir, exist_ok=True)
    
    # 复制可执行文件
    exe_source = os.path.join(dist_dir, "号码归属地查询助手.exe")
    if os.path.exists(exe_source):
        shutil.copy2(exe_source, package_dir)
    
    # 复制说明文档
    docs = [
        "快速访问功能说明.md",
        "首次注册功能说明.md", 
        "文件历史记录功能说明.md"
    ]
    
    for doc in docs:
        if os.path.exists(doc):
            shutil.copy2(doc, package_dir)
    
    # 创建使用说明
    readme_content = """# 📱 号码归属地查询助手

## 🚀 快速开始

1. 双击 `号码归属地查询助手.exe` 启动程序
2. 首次使用需要注册（或使用快捷码 `ssq` 快速访问）
3. 选择要处理的Excel文件
4. 程序将自动识别并填充手机号码的归属地和运营商信息

## 💡 特色功能

- **智能识别**: 自动识别Excel中的手机号码
- **实时监控**: 文件内容变化时自动更新
- **历史记录**: 记住最近使用的文件路径
- **快速访问**: 使用 `ssq` 快捷码快速登录
- **现代界面**: 基于CustomTkinter的现代化界面

## 🔧 系统要求

- Windows 10/11 (64位)
- 已安装Microsoft Excel或WPS Office

## 📞 技术支持

如遇问题，请参考程序内的说明文档或联系技术支持。

---
版本: V2.0  
更新日期: 2024年
"""
    
    readme_path = os.path.join(package_dir, "使用说明.txt")
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print(f"✅ 分发包已创建: {package_dir}")
    return package_dir

def cleanup_build_files():
    """清理构建临时文件"""
    print("🧹 清理临时文件...")
    
    dirs_to_clean = ["build", "__pycache__", "dist"]
    files_to_clean = ["*.spec"]
    
    for dir_name in dirs_to_clean:
        if dir_name != "发布版本" and os.path.exists(dir_name):
            shutil.rmtree(dir_name, ignore_errors=True)
    
    # 清理spec文件
    for spec_file in ["123.spec", "号码归属地查询助手.spec"]:
        if os.path.exists(spec_file):
            os.remove(spec_file)

def main():
    """主函数"""
    print("📱 号码归属地查询助手 - 快速打包工具")
    print("=" * 50)
    
    # 检查主程序文件
    if not os.path.exists("123.py"):
        print("❌ 未找到主程序文件 123.py")
        print("请确保在正确的目录中运行此脚本")
        return False
    
    try:
        # 步骤1: 安装依赖
        install_requirements()
        
        # 步骤2: 打包程序
        if not build_executable():
            return False
        
        # 步骤3: 创建分发包
        package_dir = create_distribution_package()
        
        # 步骤4: 清理临时文件
        cleanup_build_files()
        
        print("\n🎉 打包完成！")
        print(f"📁 分发包位置: {os.path.abspath(package_dir)}")
        print("💡 您可以将整个文件夹压缩后分享给其他用户")
        
        # 询问是否打开文件夹
        try:
            import subprocess
            subprocess.Popen(f'explorer "{os.path.abspath(package_dir)}"')
            print("📂 已自动打开分发目录")
        except:
            pass
            
        return True
        
    except KeyboardInterrupt:
        print("\n❌ 用户取消操作")
        return False
    except Exception as e:
        print(f"\n❌ 打包过程出错: {e}")
        return False

if __name__ == "__main__":
    success = main()
    print("\n" + "="*50)
    if success:
        print("✅ 任务完成")
    else:
        print("❌ 任务失败")
    
    input("按回车键退出...")
    sys.exit(0 if success else 1)