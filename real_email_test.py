#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
真实邮件发送测试程序
使用配置好的SMTP服务发送邮件到 1962478886@qq.com
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
import datetime
import ssl

def send_email_with_gmail():
    """使用Gmail SMTP发送邮件（需要应用密码）"""
    
    target_email = "1962478886@qq.com"
    
    # Gmail配置 - 您需要替换这些信息
    sender_email = "your_gmail@gmail.com"  # 替换为您的Gmail地址
    sender_password = "your_app_password"   # 替换为Gmail应用密码（不是登录密码）
    
    subject = "📧 测试邮件 - 123"
    content = f"""
🎉 这是来自号码归属地查询助手的测试邮件

📝 测试内容：123

📅 发送时间：{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

💻 发送来源：号码归属地查询助手 V2.0

如果您收到这封邮件，说明邮件发送功能正常工作！

---
此邮件由系统自动发送，请勿回复。
    """.strip()
    
    try:
        print("🚀 正在使用Gmail SMTP发送邮件...")
        
        # 创建邮件
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = target_email
        msg['Subject'] = subject
        
        # 添加邮件内容
        msg.attach(MIMEText(content, 'plain', 'utf-8'))
        
        # 创建SSL上下文
        context = ssl.create_default_context()
        
        # 连接Gmail SMTP服务器
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, target_email, msg.as_string())
        
        print("✅ 邮件发送成功！")
        print(f"📧 已发送到：{target_email}")
        return True
        
    except Exception as e:
        print(f"❌ Gmail发送失败：{e}")
        return False

def send_email_with_163():
    """使用163邮箱SMTP发送邮件"""
    
    target_email = "1962478886@qq.com"
    
    # 163邮箱配置 - 您需要替换这些信息
    sender_email = "your_163@163.com"      # 替换为您的163邮箱
    sender_password = "your_auth_code"     # 替换为163邮箱授权码
    
    subject = "📧 测试邮件 - 123"
    content = f"""
🎉 这是来自号码归属地查询助手的测试邮件

📝 测试内容：123

📅 发送时间：{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

💻 发送来源：号码归属地查询助手 V2.0

如果您收到这封邮件，说明邮件发送功能正常工作！

---
此邮件由系统自动发送，请勿回复。
    """.strip()
    
    try:
        print("🚀 正在使用163邮箱SMTP发送邮件...")
        
        # 创建邮件
        msg = MIMEText(content, 'plain', 'utf-8')
        msg['From'] = Header(f"号码查询助手 <{sender_email}>", 'utf-8')
        msg['To'] = Header(target_email, 'utf-8')
        msg['Subject'] = Header(subject, 'utf-8')
        
        # 连接163 SMTP服务器
        server = smtplib.SMTP('smtp.163.com', 25)
        server.starttls()  # 启用TLS加密
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, target_email, msg.as_string())
        server.quit()
        
        print("✅ 邮件发送成功！")
        print(f"📧 已发送到：{target_email}")
        return True
        
    except Exception as e:
        print(f"❌ 163邮箱发送失败：{e}")
        return False

def send_email_with_qq():
    """使用QQ邮箱SMTP发送邮件"""
    
    target_email = "1962478886@qq.com"
    
    # QQ邮箱配置 - 您需要替换这些信息
    sender_email = "your_qq@qq.com"        # 替换为您的QQ邮箱
    sender_password = "your_auth_code"     # 替换为QQ邮箱授权码
    
    subject = "📧 测试邮件 - 123"
    content = f"""
🎉 这是来自号码归属地查询助手的测试邮件

📝 测试内容：123

📅 发送时间：{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

💻 发送来源：号码归属地查询助手 V2.0

如果您收到这封邮件，说明邮件发送功能正常工作！

---
此邮件由系统自动发送，请勿回复。
    """.strip()
    
    try:
        print("🚀 正在使用QQ邮箱SMTP发送邮件...")
        
        # 创建邮件
        msg = MIMEText(content, 'plain', 'utf-8')
        msg['From'] = Header(f"号码查询助手 <{sender_email}>", 'utf-8')
        msg['To'] = Header(target_email, 'utf-8')
        msg['Subject'] = Header(subject, 'utf-8')
        
        # 连接QQ邮箱SMTP服务器（使用SSL）
        server = smtplib.SMTP_SSL('smtp.qq.com', 465)
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, target_email, msg.as_string())
        server.quit()
        
        print("✅ 邮件发送成功！")
        print(f"📧 已发送到：{target_email}")
        return True
        
    except Exception as e:
        print(f"❌ QQ邮箱发送失败：{e}")
        return False

def show_setup_instructions():
    """显示邮箱配置说明"""
    print("\n" + "="*50)
    print("📧 邮箱配置说明")
    print("="*50)
    
    print("\n🔧 QQ邮箱配置步骤：")
    print("1. 登录QQ邮箱网页版")
    print("2. 设置 → 账户 → 开启SMTP服务")
    print("3. 生成授权码（16位字符）")
    print("4. 将QQ邮箱和授权码填入代码")
    
    print("\n🔧 163邮箱配置步骤：")
    print("1. 登录163邮箱网页版")
    print("2. 设置 → POP3/SMTP/IMAP → 开启SMTP")
    print("3. 设置客户端授权密码")
    print("4. 将163邮箱和授权密码填入代码")
    
    print("\n🔧 Gmail配置步骤：")
    print("1. 开启Google账户两步验证")
    print("2. 生成应用专用密码")
    print("3. 将Gmail和应用密码填入代码")
    
    print("\n⚠️ 重要提示：")
    print("• 使用授权码/应用密码，不是登录密码")
    print("• 确保开启了相应的邮箱服务")
    print("• 检查防火墙和网络设置")

def main():
    """主函数"""
    print("🎯 真实邮件发送测试程序")
    print("目标：发送测试内容'123'到 1962478886@qq.com")
    print("="*50)
    
    # 显示配置说明
    show_setup_instructions()
    
    print("\n" + "="*50)
    print("开始邮件发送测试...")
    print("="*50)
    
    # 尝试多种邮箱服务发送
    success = False
    
    # 尝试163邮箱
    if not success:
        success = send_email_with_163()
    
    # 尝试QQ邮箱
    if not success:
        success = send_email_with_qq()
    
    # 尝试Gmail
    if not success:
        success = send_email_with_gmail()
    
    # 结果提示
    if success:
        print("\n🎉 测试成功！请检查 1962478886@qq.com 邮箱")
        print("📬 邮件可能会进入垃圾邮件文件夹，请注意查看")
    else:
        print("\n❌ 所有邮箱服务都配置失败")
        print("💡 请根据上方说明配置至少一个邮箱服务")
        print("📝 配置完成后重新运行此程序")

if __name__ == "__main__":
    main()
    input("\n按回车键退出...")