#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复phone.dat文件缺失问题的专用打包脚本
"""

import os
import sys
import subprocess
import shutil
import site

def find_phone_data_file():
    """查找phone.dat文件的确切位置"""
    print("🔍 正在查找phone.dat文件...")
    
    phone_data_path = None
    
    # 方法1: 通过site-packages查找
    try:
        for site_dir in site.getsitepackages():
            phone_dir = os.path.join(site_dir, "phone")
            phone_dat = os.path.join(phone_dir, "phone.dat")
            if os.path.exists(phone_dat):
                phone_data_path = phone_dat
                print(f"✅ 在site-packages中找到: {phone_dat}")
                break
    except Exception as e:
        print(f"⚠️ site-packages查找失败: {e}")
    
    # 方法2: 通过phone模块查找
    if not phone_data_path:
        try:
            import phone
            phone_module_dir = os.path.dirname(phone.__file__)
            phone_dat = os.path.join(phone_module_dir, "phone.dat")
            if os.path.exists(phone_dat):
                phone_data_path = phone_dat
                print(f"✅ 在模块目录中找到: {phone_dat}")
        except ImportError as e:
            print(f"❌ 无法导入phone模块: {e}")
    
    # 方法3: 使用pip show命令查找
    if not phone_data_path:
        try:
            result = subprocess.run(['pip', 'show', 'phone'], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                for line in result.stdout.split('\n'):
                    if line.startswith('Location:'):
                        location = line.split(':', 1)[1].strip()
                        phone_dat = os.path.join(location, 'phone', 'phone.dat')
                        if os.path.exists(phone_dat):
                            phone_data_path = phone_dat
                            print(f"✅ 通过pip show找到: {phone_dat}")
                            break
        except Exception as e:
            print(f"⚠️ pip show查找失败: {e}")
    
    return phone_data_path

def build_with_phone_data():
    """使用正确的phone数据文件打包"""
    
    # 查找phone.dat文件
    phone_data_path = find_phone_data_file()
    
    if not phone_data_path:
        print("❌ 错误: 未找到phone.dat文件!")
        print("请确保已正确安装phone库: pip install phone")
        return False
    
    print(f"📄 使用phone数据文件: {phone_data_path}")
    
    # 构建PyInstaller命令
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",  # 打包成单个exe文件
        "--windowed", # 不显示控制台窗口
        "--name", "号码归属地查询助手",
        "--add-data", f"{phone_data_path};phone",  # 关键: 包含phone.dat文件
        "--hidden-import", "customtkinter",
        "--hidden-import", "xlwings", 
        "--hidden-import", "openpyxl",
        "--hidden-import", "win32com.client",
        "--hidden-import", "phone",
        "--hidden-import", "pythoncom",
        "--hidden-import", "pywintypes",
        "--distpath", "发布版本_修复版",  # 输出目录
        "--clean",  # 清理临时文件
        "123.py"
    ]
    
    print("🚀 开始重新打包...")
    print("命令:", ' '.join(cmd))
    
    try:
        subprocess.check_call(cmd)
        print("✅ 打包成功！")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 打包失败: {e}")
        return False

def create_test_script():
    """创建测试脚本验证phone库功能"""
    test_script = """#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
import os

print("测试phone库功能...")

try:
    from phone import Phone
    print("✅ phone库导入成功")
    
    phone_query = Phone()
    print("✅ Phone对象创建成功")
    
    # 测试查询功能
    test_number = "13800138000"
    result = phone_query.find(test_number)
    print(f"✅ 测试查询成功: {test_number} -> {result}")
    
    print("🎉 phone库功能正常!")
    
except Exception as e:
    print(f"❌ phone库测试失败: {e}")
    print(f"错误类型: {type(e).__name__}")
    
    # 检查数据文件
    try:
        import phone
        module_dir = os.path.dirname(phone.__file__)
        data_file = os.path.join(module_dir, "phone.dat")
        print(f"数据文件路径: {data_file}")
        print(f"数据文件存在: {os.path.exists(data_file)}")
        if os.path.exists(data_file):
            print(f"数据文件大小: {os.path.getsize(data_file)} bytes")
    except Exception as e2:
        print(f"检查数据文件时出错: {e2}")

input("按回车键退出...")
"""
    
    with open("test_phone.py", "w", encoding="utf-8") as f:
        f.write(test_script)
    
    print("📝 已创建测试脚本 test_phone.py")

def main():
    """主函数"""
    print("🔧 phone.dat文件缺失问题修复工具")
    print("=" * 50)
    
    # 检查主程序文件
    if not os.path.exists("123.py"):
        print("❌ 未找到主程序文件 123.py")
        return False
    
    # 创建测试脚本
    create_test_script()
    
    # 执行修复打包
    success = build_with_phone_data()
    
    if success:
        print("\n🎉 修复完成！")
        print("📁 新的exe文件位置: 发布版本_修复版/号码归属地查询助手.exe")
        print("\n💡 建议测试步骤:")
        print("1. 先运行 test_phone.py 验证phone库功能")
        print("2. 然后测试新生成的exe文件")
        
        # 尝试打开输出目录
        try:
            output_dir = os.path.abspath("发布版本_修复版")
            subprocess.Popen(f'explorer "{output_dir}"')
            print("📂 已自动打开输出目录")
        except:
            pass
    else:
        print("\n❌ 修复失败")
        print("请检查:")
        print("1. phone库是否正确安装")
        print("2. PyInstaller是否正确安装")
        print("3. 是否有足够的磁盘空间")
    
    return success

if __name__ == "__main__":
    success = main()
    print("\n" + "="*50)
    input("按回车键退出...")
    sys.exit(0 if success else 1)