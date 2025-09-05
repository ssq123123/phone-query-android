#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化移动版打包脚本
使用PyInstaller将简化移动版打包为exe
"""

import os
import sys
import subprocess
import shutil

def build_simple_mobile():
    """构建简化移动版exe"""
    print("📱 构建简化移动版Windows程序...")
    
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
        "--hidden-import", "phone",
        "--distpath", "发布版本_简化移动版",
        "simple_mobile_main.py"
    ]
    
    # 添加phone数据文件
    if phone_data_path:
        cmd.extend(["--add-data", f"{phone_data_path};phone"])
        print(f"📄 包含数据文件: {phone_data_path}")
    else:
        print("⚠️ 未找到phone数据文件，将使用模拟数据")
    
    try:
        print("🚀 开始构建...")
        print("命令:", ' '.join(cmd))
        subprocess.check_call(cmd)
        print("✅ 简化移动版exe构建成功！")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 构建失败: {e}")
        return False

def create_mobile_package():
    """创建完整的移动版分发包"""
    print("📦 创建分发包...")
    
    package_dir = "发布版本_简化移动版/号码查询移动版_完整包"
    os.makedirs(package_dir, exist_ok=True)
    
    # 复制exe文件
    exe_source = "发布版本_简化移动版/号码查询移动版.exe"
    if os.path.exists(exe_source):
        shutil.copy2(exe_source, package_dir)
    
    # 创建移动版使用说明
    mobile_readme = f"""# 📱 号码归属地查询助手 - 移动版

## 🎯 版本说明
这是基于tkinter的移动界面风格版本，具有以下特点：
- 📱 移动端友好的界面设计
- 🎨 现代化的配色方案
- ✅ 完整保留原有功能
- 🚀 支持ssq快速访问

## 🚀 使用方法

### 快速开始
1. 双击 `号码查询移动版.exe` 启动程序
2. 登录方式：
   - 快速访问：邮箱输入 `ssq`，密码任意
   - 正常注册：输入有效邮箱和密码

### 主要功能
- 🔍 **号码查询**: 输入11位手机号码查询归属地
- 📋 **历史记录**: 自动保存查询历史，支持快速重查
- 👤 **用户系统**: 支持注册登录，数据本地保存
- 🎨 **移动界面**: 触摸友好的大按钮设计

## 💡 界面特色

### 登录界面
- 清晰的标题和表单布局
- 智能占位符提示
- 快速访问支持

### 主界面
- 顶部导航栏
- 查询输入区域
- 实时结果显示
- 历史记录管理

## 📱 移动化特性

### 视觉设计
- Material Design配色
- 大字体和按钮
- 清晰的层次结构
- 友好的交互反馈

### 操作优化
- 单手操作友好
- 触摸目标足够大
- 简化的导航流程
- 智能输入提示

## 🔧 技术特点
- 基于Python tkinter
- 兼容性好，无需额外依赖
- 启动速度快
- 资源占用低

## 🎉 享受移动化的查询体验！

---
版本: Simple-Mobile-V1.0
构建时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
    
    with open(os.path.join(package_dir, "移动版使用说明.txt"), 'w', encoding='utf-8') as f:
        f.write(mobile_readme)
    
    print(f"✅ 分发包已创建: {package_dir}")
    return package_dir

def main():
    """主函数"""
    print("📱 号码查询助手 - 简化移动版构建工具")
    print("=" * 50)
    
    # 检查文件
    if not os.path.exists("simple_mobile_main.py"):
        print("❌ 未找到 simple_mobile_main.py")
        return False
    
    # 构建exe
    if not build_simple_mobile():
        return False
    
    # 创建分发包
    package_dir = create_mobile_package()
    
    print("\n🎉 构建完成！")
    print(f"📁 输出位置: {package_dir}")
    print("💡 这是一个具有移动界面风格的Windows版本")
    print("🚀 保持了所有原有功能，包括ssq快速访问")
    
    # 打开输出目录
    try:
        subprocess.Popen(f'explorer "{os.path.abspath(package_dir)}"')
        print("📂 已自动打开输出目录")
    except:
        pass
    
    return True

if __name__ == "__main__":
    import datetime
    success = main()
    print("\n" + "="*50)
    input("按回车键退出...")
    sys.exit(0 if success else 1)