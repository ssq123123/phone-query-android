#!/usr/bin/env python3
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
