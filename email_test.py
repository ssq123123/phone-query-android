#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
邮件发送测试程序
测试发送邮件到 1962478886@qq.com
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
import datetime

def send_test_email():
    """发送测试邮件"""
    
    # 目标邮箱
    target_email = "1962478886@qq.com"
    
    # 邮件内容
    subject = "📧 测试邮件 - 号码归属地查询助手"
    content = f"""
🎉 这是一封测试邮件

📝 测试内容：123

📅 发送时间：{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

💻 发送来源：号码归属地查询助手 V2.0

✨ 如果您收到这封邮件，说明邮件发送功能正常工作！

---
此邮件由系统自动发送，请勿回复。
    """.strip()
    
    print("🚀 正在测试邮件发送功能...")
    print(f"📧 目标邮箱: {target_email}")
    print(f"📋 主题: {subject}")
    print(f"📝 内容预览:\n{content}")
    print("-" * 50)
    
    # 方法1: 使用免费的SMTP服务（126邮箱）
    try:
        print("🔧 尝试方法1: 使用126邮箱SMTP服务...")
        
        # 发送方邮箱配置（需要真实的邮箱账号）
        sender_email = "test_sender@126.com"  # 这里需要替换为真实邮箱
        sender_password = "your_password"      # 这里需要替换为真实密码或授权码
        
        # 创建邮件
        msg = MIMEMultipart()
        msg['From'] = Header(f"号码查询助手 <{sender_email}>", 'utf-8')
        msg['To'] = Header(target_email, 'utf-8')
        msg['Subject'] = Header(subject, 'utf-8')
        
        # 添加邮件正文
        msg.attach(MIMEText(content, 'plain', 'utf-8'))
        
        # 连接SMTP服务器并发送
        server = smtplib.SMTP('smtp.126.com', 25)
        server.starttls()  # 启用TLS加密
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, target_email, msg.as_string())
        server.quit()
        
        print("✅ 方法1成功: 邮件已通过126邮箱发送!")
        return True
        
    except Exception as e:
        print(f"❌ 方法1失败: {e}")
    
    # 方法2: 使用QQ邮箱SMTP服务
    try:
        print("🔧 尝试方法2: 使用QQ邮箱SMTP服务...")
        
        # QQ邮箱配置（需要真实的QQ邮箱账号）
        sender_email = "your_qq@qq.com"       # 这里需要替换为真实QQ邮箱
        sender_password = "your_auth_code"    # 这里需要替换为QQ邮箱授权码
        
        # 创建邮件
        msg = MIMEMultipart()
        msg['From'] = Header(f"号码查询助手 <{sender_email}>", 'utf-8')
        msg['To'] = Header(target_email, 'utf-8')
        msg['Subject'] = Header(subject, 'utf-8')
        
        # 添加邮件正文
        msg.attach(MIMEText(content, 'plain', 'utf-8'))
        
        # 连接QQ邮箱SMTP服务器并发送
        server = smtplib.SMTP_SSL('smtp.qq.com', 465)
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, target_email, msg.as_string())
        server.quit()
        
        print("✅ 方法2成功: 邮件已通过QQ邮箱发送!")
        return True
        
    except Exception as e:
        print(f"❌ 方法2失败: {e}")
    
    # 方法3: 使用163邮箱SMTP服务
    try:
        print("🔧 尝试方法3: 使用163邮箱SMTP服务...")
        
        # 163邮箱配置（需要真实的163邮箱账号）
        sender_email = "your_163@163.com"     # 这里需要替换为真实163邮箱
        sender_password = "your_auth_code"    # 这里需要替换为163邮箱授权码
        
        # 创建邮件
        msg = MIMEMultipart()
        msg['From'] = Header(f"号码查询助手 <{sender_email}>", 'utf-8')
        msg['To'] = Header(target_email, 'utf-8')
        msg['Subject'] = Header(subject, 'utf-8')
        
        # 添加邮件正文
        msg.attach(MIMEText(content, 'plain', 'utf-8'))
        
        # 连接163邮箱SMTP服务器并发送
        server = smtplib.SMTP('smtp.163.com', 25)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, target_email, msg.as_string())
        server.quit()
        
        print("✅ 方法3成功: 邮件已通过163邮箱发送!")
        return True
        
    except Exception as e:
        print(f"❌ 方法3失败: {e}")
    
    # 如果所有方法都失败
    print("\n❌ 所有邮件发送方法都失败了!")
    print("\n💡 可能的解决方案:")
    print("1. 配置真实的发送方邮箱账号和密码/授权码")
    print("2. 检查网络连接")
    print("3. 确认邮箱服务商的SMTP设置")
    print("4. 检查防火墙设置")
    
    return False

def show_smtp_setup_guide():
    """显示SMTP配置指南"""
    print("\n" + "="*60)
    print("📧 SMTP邮箱配置指南")
    print("="*60)
    
    print("\n🔧 QQ邮箱配置:")
    print("1. 登录QQ邮箱 -> 设置 -> 账户")
    print("2. 开启 'SMTP服务' 和 'POP3/SMTP服务'")
    print("3. 生成授权码（不是QQ密码）")
    print("4. SMTP服务器: smtp.qq.com, 端口: 465 (SSL)")
    
    print("\n🔧 163邮箱配置:")
    print("1. 登录163邮箱 -> 设置 -> POP3/SMTP/IMAP")
    print("2. 开启 'SMTP服务'")
    print("3. 设置客户端授权密码")
    print("4. SMTP服务器: smtp.163.com, 端口: 25")
    
    print("\n🔧 126邮箱配置:")
    print("1. 登录126邮箱 -> 设置 -> POP3/SMTP/IMAP")
    print("2. 开启 'SMTP服务'")
    print("3. 设置客户端授权密码")
    print("4. SMTP服务器: smtp.126.com, 端口: 25")
    
    print("\n⚠️ 注意事项:")
    print("• 使用授权码而不是登录密码")
    print("• 确保开启了SMTP服务")
    print("• 检查网络和防火墙设置")
    print("• 某些邮箱需要验证发送方身份")

if __name__ == "__main__":
    print("🎯 邮件发送测试程序")
    print("目标: 发送测试内容'123'到 1962478886@qq.com")
    print("="*50)
    
    # 显示配置指南
    show_smtp_setup_guide()
    
    print("\n" + "="*60)
    print("开始测试邮件发送...")
    print("="*60)
    
    # 执行邮件发送测试
    success = send_test_email()
    
    if success:
        print("\n🎉 测试成功! 请检查目标邮箱是否收到邮件。")
    else:
        print("\n💡 测试失败，请根据上方指南配置邮箱后重试。")
        print("如需技术支持，请提供错误信息。")
    
    input("\n按回车键退出...")