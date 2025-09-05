#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试CustomTkinter UI的简单示例
"""

import customtkinter as ctk

def test_customtkinter():
    # 设置外观模式
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    
    # 创建主窗口
    root = ctk.CTk()
    root.title("🎨 CustomTkinter 测试")
    root.geometry("400x300")
    
    # 居中显示窗口
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width - 400) // 2
    y = (screen_height - 300) // 2
    root.geometry(f"400x300+{x}+{y}")
    
    # 主容器
    main_frame = ctk.CTkFrame(root, corner_radius=20)
    main_frame.pack(expand=True, fill="both", padx=20, pady=20)
    
    # 标题
    title_label = ctk.CTkLabel(
        main_frame, 
        text="🚀 CustomTkinter 测试成功！", 
        font=ctk.CTkFont(size=20, weight="bold")
    )
    title_label.pack(pady=30)
    
    # 描述
    desc_label = ctk.CTkLabel(
        main_frame, 
        text="现代化UI库工作正常", 
        font=ctk.CTkFont(size=14),
        text_color=("gray60", "gray40")
    )
    desc_label.pack(pady=10)
    
    # 测试按钮
    test_btn = ctk.CTkButton(
        main_frame, 
        text="✅ 测试按钮", 
        command=lambda: print("CustomTkinter 按钮点击测试成功！"),
        width=200,
        height=50,
        font=ctk.CTkFont(size=14, weight="bold"),
        corner_radius=25
    )
    test_btn.pack(pady=20)
    
    # 关闭按钮
    close_btn = ctk.CTkButton(
        main_frame, 
        text="❌ 关闭", 
        command=root.quit,
        width=150,
        height=40,
        font=ctk.CTkFont(size=12),
        fg_color=("red", "darkred"),
        corner_radius=20
    )
    close_btn.pack(pady=10)
    
    print("CustomTkinter 界面已启动！")
    root.mainloop()

if __name__ == "__main__":
    test_customtkinter()