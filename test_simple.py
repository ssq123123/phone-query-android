#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化版文件接管测试程序
"""

import os
import xlwings as xw

try:
    import win32com.client as win32
except ImportError:
    win32 = None

def simple_test():
    """简化的文件接管测试"""
    
    print("🔧 简化版文件接管测试")
    print("=" * 40)
    
    # 目标文件
    test_file_path = r"C:\Users\苏世奇\Desktop\号码查询.xlsx"
    target_filename = os.path.basename(test_file_path).lower()
    
    print(f"🔍 目标文件: {target_filename}")
    
    # 步骤1: 连接到Excel
    print("\n📋 步骤1: 连接Excel应用程序")
    if not win32:
        print("❌ 未安装pywin32库")
        return
    
    try:
        xl = win32.GetActiveObject("Excel.Application")
        print("✅ 找到Excel应用程序")
    except:
        print("❌ 未找到Excel应用程序")
        return
    
    # 步骤2: 直接通过COM访问工作簿
    print("\n📋 步骤2: 通过COM直接访问工作簿")
    try:
        workbooks = xl.Workbooks
        count = workbooks.Count
        print(f"✅ 找到 {count} 个已打开的工作簿")
        
        if count == 0:
            print("❌ 没有打开的工作簿")
            return
        
        # 列出所有工作簿
        for i in range(1, count + 1):
            try:
                wb = workbooks.Item(i)
                wb_name = wb.Name
                wb_path = wb.FullName
                wb_filename = os.path.basename(wb_path).lower()
                
                print(f"\n   工作簿 {i}:")
                print(f"   名称: {wb_name}")
                print(f"   路径: {wb_path}")
                print(f"   文件名: {wb_filename}")
                
                # 检查匹配
                if wb_filename == target_filename:
                    print(f"   ✅ 匹配目标文件!")
                    
                    # 检查状态
                    try:
                        readonly = wb.ReadOnly
                        print(f"   状态: {'只读' if readonly else '可编辑'}")
                    except:
                        print("   状态: 无法检测")
                    
                    # 测试工作表访问
                    try:
                        ws = wb.Worksheets.Item(1)
                        ws_name = ws.Name
                        print(f"   工作表: {ws_name}")
                        
                        # 测试读取单元格
                        cell_value = ws.Cells(1, 1).Value
                        print(f"   A1单元格: {cell_value}")
                        
                        print("   🎉 COM直接访问完全成功!")
                        return True
                    except Exception as e:
                        print(f"   ❌ 工作表访问失败: {e}")
                else:
                    print(f"   ❌ 不匹配 (期望: {target_filename})")
                    
            except Exception as e:
                print(f"   ❌ 工作簿 {i} 访问失败: {e}")
        
        print("\n❌ 未找到匹配的文件")
        return False
        
    except Exception as e:
        print(f"❌ COM访问失败: {e}")
        return False

if __name__ == "__main__":
    simple_test()
    input("\n按回车键退出...")