#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建完整安装包
生成包含自动环境检测的安装程序
"""

import os
import sys
import shutil
import zipfile
from pathlib import Path

def create_installer_package():
    """创建完整的安装包"""
    print("📦 正在创建安装包...")
    
    # 创建安装包目录
    installer_dir = "号码归属地查询助手_安装包"
    if os.path.exists(installer_dir):
        shutil.rmtree(installer_dir)
    os.makedirs(installer_dir)
    
    # 复制程序文件
    files_to_include = [
        "123.py",
        "installer.py", 
        "requirements.txt",
        "快速访问功能说明.md",
        "首次注册功能说明.md",
        "文件历史记录功能说明.md"
    ]
    
    for file_name in files_to_include:
        if os.path.exists(file_name):
            shutil.copy2(file_name, installer_dir)
            print(f"   包含文件: {file_name}")
    
    # 创建启动脚本
    start_installer_content = '''@echo off
chcp 65001 >nul
title 号码归属地查询助手 - 安装程序

echo.
echo ========================================
echo    号码归属地查询助手 - 智能安装程序
echo ========================================
echo.

REM 检查Python环境
python --version >nul 2>&1
if errorlevel 1 (
    echo 检测到Python环境，将启动安装指导...
    echo.
) else (
    echo 检测到Python环境
)

echo 正在启动安装程序...
echo.

python installer.py

echo.
echo 安装程序已结束
pause
'''
    
    installer_bat_path = os.path.join(installer_dir, "安装程序.bat")
    with open(installer_bat_path, 'w', encoding='utf-8') as f:
        f.write(start_installer_content)
    
    # 创建说明文件
    readme_content = """# 📱 号码归属地查询助手 - 安装包

## 🚀 安装步骤

### 自动安装（推荐）
1. 双击 `安装程序.bat` 启动智能安装程序
2. 程序将自动检测Python环境并安装所需依赖
3. 按照提示完成安装

### 手动安装
如果自动安装失败，请按以下步骤手动安装：

1. **安装Python**
   - 访问 https://www.python.org/downloads/
   - 下载并安装Python 3.7或更高版本
   - ⚠️ 安装时务必勾选"Add Python to PATH"

2. **安装依赖包**
   ```
   pip install -r requirements.txt
   ```

3. **运行程序**
   ```
   python 123.py
   ```

## 💡 程序特色

- **智能识别**: 自动识别Excel中的手机号码
- **实时监控**: 文件变化时自动更新数据
- **历史记录**: 记住常用文件路径
- **快速登录**: 支持管理员快捷访问 (`ssq`)
- **现代界面**: 美观的深色主题界面

## 🔧 系统要求

- Windows 10/11
- Python 3.7+
- Microsoft Excel 或 WPS Office
- 网络连接（用于安装依赖和邮件功能）

## 📞 技术支持

如果在安装或使用过程中遇到问题，请：
1. 检查Python环境是否正确安装
2. 确认网络连接正常
3. 查看程序内的帮助文档

---
版本: V2.0  
开发者: 苏世奇  
更新时间: 2024年
"""
    
    readme_path = os.path.join(installer_dir, "README.txt")
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print(f"✅ 安装包已创建: {installer_dir}")
    
    # 创建ZIP压缩包
    zip_name = f"{installer_dir}.zip"
    with zipfile.ZipFile(zip_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(installer_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arc_path = os.path.relpath(file_path, installer_dir)
                zipf.write(file_path, arc_path)
    
    print(f"📦 压缩包已创建: {zip_name}")
    
    return installer_dir, zip_name

def main():
    """主函数"""
    print("📱 号码归属地查询助手 - 安装包创建工具")
    print("=" * 50)
    
    # 检查必要文件
    required_files = ["123.py", "installer.py"]
    missing_files = [f for f in required_files if not os.path.exists(f)]
    
    if missing_files:
        print("❌ 缺少必要文件:")
        for file in missing_files:
            print(f"   - {file}")
        print("请确保所有文件都在当前目录中")
        return False
    
    try:
        # 创建安装包
        installer_dir, zip_file = create_installer_package()
        
        print("\n🎉 安装包创建完成！")
        print(f"📁 安装目录: {os.path.abspath(installer_dir)}")
        print(f"📦 压缩包: {os.path.abspath(zip_file)}")
        print("\n💡 分发说明:")
        print("- 可以直接分享整个文件夹")
        print("- 或者分享ZIP压缩包（推荐）")
        print("- 用户解压后运行'安装程序.bat'即可")
        
        # 打开文件夹
        try:
            os.startfile(os.path.dirname(os.path.abspath(installer_dir)))
        except:
            pass
        
        return True
        
    except Exception as e:
        print(f"❌ 创建安装包失败: {e}")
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