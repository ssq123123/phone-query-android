#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
专门测试文件接管功能的独立程序
"""

import os
import xlwings as xw

try:
    import win32com.client as win32
except ImportError:
    win32 = None

def test_file_takeover():
    """测试文件接管功能"""
    
    print("🔧 文件接管功能测试程序")
    print("=" * 50)
    
    # 让用户手动输入文件路径
    print("📝 请输入您在WPS/Excel中已经打开的文件的完整路径：")
    print("例如： C:\\Users\\YourName\\Desktop\\号码查询.xlsx")
    print()
    test_file_path = input("文件路径: ").strip()
    
    # 处理引号
    if test_file_path.startswith('"') and test_file_path.endswith('"'):
        test_file_path = test_file_path[1:-1]
    
    print()
    print(f"📂 目标文件: {os.path.basename(test_file_path)}")
    print(f"📁 完整路径: {test_file_path}")
    print()
    
    if not os.path.exists(test_file_path):
        print(f"❌ 错误: 文件不存在 - {test_file_path}")
        print("请修改代码中的test_file_path变量为您的实际文件路径")
        return
    
    target_filename = os.path.basename(test_file_path).lower()
    target_fullpath = os.path.abspath(test_file_path).lower()
    
    print(f"🔍 正在检查文件: {target_filename}")
    print(f"🔍 标准化路径: {target_fullpath}")
    print()
    
    # 测试1: 检测Excel/WPS应用程序
    print("📋 测试1: 检测Excel/WPS应用程序")
    xl = None
    app_type = None
    
    if win32:
        try:
            xl = win32.GetActiveObject("Excel.Application")
            app_type = "Excel"
            print("✅ 找到Excel应用程序")
        except:
            try:
                xl = win32.GetActiveObject("KET.Application")
                app_type = "WPS(KET)"
                print("✅ 找到WPS应用程序(KET)")
            except:
                try:
                    xl = win32.GetActiveObject("Wps.Application")
                    app_type = "WPS(Wps)"
                    print("✅ 找到WPS应用程序(Wps)")
                except:
                    print("❌ 未找到任何Excel或WPS应用程序")
                    return
    else:
        print("❌ 未安装pywin32库")
        return
    
    print(f"🔗 连接到: {app_type}")
    print()
    
    # 测试2: 获取xlwings应用实例
    print("📋 测试2: 创建xlwings应用实例")
    app = None
    success_method = None
    
    try:
        # 方法1：直接使用COM对象
        app = xw.App(impl=xl)
        success_method = "方法1：直接使用COM对象"
        print("✅ xlwings应用实例创建成功（方法1）")
    except Exception as e:
        print(f"⚠️ 方法1失败: {e}")
        try:
            # 方法2：尝试不同的创建方式
            app = xw.apps.active
            success_method = "方法2：使用active"
            print("✅ xlwings应用实例创建成功（方法2：使用active）")
        except Exception as e2:
            print(f"⚠️ 方法2失败: {e2}")
            try:
                # 方法3：创建新的App实例
                app = xw.App(visible=True, add_book=False)
                success_method = "方法3：新建实例"
                print("✅ xlwings应用实例创建成功（方法3：新建实例）")
            except Exception as e3:
                print(f"❌ 所有xlwings方法都失败了")
                print(f"   方法1错误: {e}")
                print(f"   方法2错误: {e2}")
                print(f"   方法3错误: {e3}")
                
                # 尝试直接使用COM对象
                print("\n📋 降级到COM直接访问模式")
                try:
                    workbooks = xl.Workbooks
                    count = workbooks.Count
                    print(f"✅ COM直接访问成功，找到 {count} 个工作簿")
                    
                    if count == 0:
                        print("❌ 没有打开的工作簿")
                        return
                    
                    for i in range(1, count + 1):
                        try:
                            wb = workbooks.Item(i)
                            wb_name = wb.Name
                            wb_path = wb.FullName
                            print(f"   工作簿 {i}: {wb_name}")
                            print(f"   路径: {wb_path}")
                            
                            # 检查是否匹配目标文件
                            wb_filename = os.path.basename(wb_path).lower()
                            wb_fullpath = wb_path.lower()
                            
                            match_by_filename = wb_filename == target_filename
                            match_by_fullpath = wb_fullpath == target_fullpath
                            match_by_name = wb_name.lower() == target_filename
                            
                            print(f"     - 文件名匹配: {match_by_filename}")
                            print(f"     - 完整路径匹配: {match_by_fullpath}")
                            print(f"     - 工作簿名称匹配: {match_by_name}")
                            
                            if match_by_filename or match_by_fullpath or match_by_name:
                                print(f"✅ 找到匹配文件: {wb_name}")
                                try:
                                    readonly = wb.ReadOnly
                                    print(f"   文件状态: {'只读' if readonly else '可编辑'}")
                                except:
                                    print("   无法检测文件状态")
                                
                                try:
                                    ws = wb.Worksheets.Item(1)
                                    print(f"   成功访问工作表: {ws.Name}")
                                except Exception as ws_e:
                                    print(f"   无法访问工作表: {ws_e}")
                                
                                print("🎉 COM直接访问测试成功!")
                                return
                        except Exception as ex:
                            print(f"   工作簿 {i} 访问失败: {ex}")
                    
                    print("❌ 未找到匹配的文件")
                    return
                except Exception as e4:
                    print(f"❌ COM直接访问也失败: {e4}")
                    return
    
    if app is None:
        print("❌ 无法创建xlwings应用实例")
        return
    
    print(f"✅ 使用 {success_method} 成功创建应用实例")
    
    print()
    
    # 测试3: 列出所有已打开的工作簿
    print("📋 测试3: 列出所有已打开的工作簿")
    open_books = []
    
    try:
        for i, book in enumerate(app.books, 1):
            try:
                book_name = book.name
                book_fullname = book.fullname
                open_books.append((book_name, book_fullname, book))
                print(f"   {i}. 工作簿名称: {book_name}")
                print(f"      完整路径: {book_fullname}")
                print()
            except Exception as e:
                print(f"   {i}. 工作簿信息获取失败: {e}")
        
        if not open_books:
            print("❌ 当前没有已打开的工作簿")
            return
            
    except Exception as e:
        print(f"❌ 获取工作簿列表失败: {e}")
        return
    
    # 测试4: 文件匹配测试
    print("📋 测试4: 文件匹配测试")
    found_match = False
    
    for book_name, book_fullname, book in open_books:
        print(f"🔍 检查工作簿: {book_name}")
        
        # 多种匹配方式
        book_filename = os.path.basename(book_fullname).lower()
        book_fullpath = book_fullname.lower()
        book_display_name = book_name.lower()
        
        match_by_filename = book_filename == target_filename
        match_by_fullpath = book_fullpath == target_fullpath
        match_by_name = book_display_name == target_filename
        
        print(f"   - 文件名匹配: {match_by_filename}")
        print(f"     ({book_filename} vs {target_filename})")
        print(f"   - 完整路径匹配: {match_by_fullpath}")
        print(f"   - 工作簿名称匹配: {match_by_name}")
        
        if match_by_filename or match_by_fullpath or match_by_name:
            print(f"✅ 找到匹配的文件: {book_name}")
            found_match = True
            
            # 测试文件状态
            try:
                is_readonly = book.api.ReadOnly
                if is_readonly:
                    print(f"⚠️  文件状态: 只读模式")
                else:
                    print(f"✅ 文件状态: 可编辑")
            except Exception as e:
                print(f"⚠️  无法检测文件状态: {e}")
            
            # 测试工作表访问
            try:
                sheet = book.sheets[0]
                print(f"✅ 成功访问工作表: {sheet.name}")
            except Exception as e:
                print(f"❌ 无法访问工作表: {e}")
            
            break
        else:
            print("   ❌ 无匹配")
        
        print()
    
    if not found_match:
        print("❌ 未找到匹配的文件")
        print()
        print("💡 可能的原因:")
        print("   1. 文件路径不一致")
        print("   2. 文件名不一致（包括扩展名）")
        print("   3. 文件实际未在Excel/WPS中打开")
        print()
        print("🔧 建议:")
        print("   1. 确保在Excel/WPS中打开了正确的文件")
        print("   2. 检查文件路径是否完全一致")
        print("   3. 尝试重新保存文件到明确的路径")
    else:
        print("🎉 文件接管测试成功!")

if __name__ == "__main__":
    test_file_takeover()
    input("\n按回车键退出...")