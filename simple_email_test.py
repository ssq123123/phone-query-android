#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化版邮件发送测试
使用真实SMTP服务发送测试邮件
"""

import smtplib
from email.mime.text import MIMEText
from email.header import Header
import datetime

def send_simple_email():
    """发送简单测试邮件"""
    
    # 邮件配置
    target_email = "1962478886@qq.com"
    
    # 测试内容
    subject = "测试邮件 - 123"
    content = f"""
测试内容：123

发送时间：{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

来自：号码归属地查询助手

如果您收到这封邮件，说明邮件发送功能正常！
    """.strip()
    
    print("📧 准备发送测试邮件...")
    print(f"目标邮箱: {target_email}")
    print(f"测试内容: 123")
    
    # 使用本地SMTP服务器或第三方服务
    try:
        # 方法1: 尝试使用系统本地SMTP（如果有的话）
        print("\n🔧 尝试本地SMTP服务...")
        
        msg = MIMEText(content, 'plain', 'utf-8')
        msg['From'] = Header("号码查询助手 <system@localhost>", 'utf-8')
        msg['To'] = Header(target_email, 'utf-8') 
        msg['Subject'] = Header(subject, 'utf-8')
        
        # 连接本地SMTP服务器
        server = smtplib.SMTP('localhost', 25)
        server.sendmail('system@localhost', target_email, msg.as_string())
        server.quit()
        
        print("✅ 邮件发送成功!")
        return True
        
    except Exception as e:
        print(f"❌ 本地SMTP失败: {e}")
    
    # 如果本地SMTP不可用，显示配置指南
    print("\n💡 需要配置邮箱SMTP服务才能发送邮件")
    print("请按照以下步骤配置：")
    print("\n1️⃣ 获取发送邮箱:")
    print("   • 注册一个163/126/QQ邮箱作为发送方")
    print("   • 开启邮箱的SMTP服务")
    print("   • 获取授权码（不是登录密码）")
    
    print("\n2️⃣ 修改代码配置:")
    print("   • 将发送方邮箱和授权码填入代码")
    print("   • 选择对应的SMTP服务器")
    
    print("\n3️⃣ 常用SMTP配置:")
    print("   QQ邮箱：smtp.qq.com:465 (SSL)")
    print("   163邮箱：smtp.163.com:25")
    print("   126邮箱：smtp.126.com:25")
    
    return False

if __name__ == "__main__":
    print("🎯 简化版邮件发送测试")
    print("目标: 发送 '123' 到 1962478886@qq.com")
    print("="*40)
    
    success = send_simple_email()
    
    if not success:
        print("\n📋 下一步操作:")
        print("1. 配置真实的SMTP邮箱服务")
        print("2. 修改程序中的邮箱配置")
        print("3. 重新运行测试")
    
    input("\n按回车键退出...")