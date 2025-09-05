#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
号码归属地查询助手 - 简化移动版
基于tkinter的移动界面风格，兼容性更好
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
import datetime
import threading
from functools import partial

# 尝试导入phone库
try:
    from phone import Phone
    PHONE_AVAILABLE = True
except ImportError:
    PHONE_AVAILABLE = False
    print("警告: phone库未安装，使用模拟数据")

class SimpleMobileApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("📱 号码归属地查询助手 - 移动版")
        self.root.geometry("400x600")
        self.root.resizable(True, True)
        
        # 设置移动风格的配色
        self.setup_mobile_theme()
        
        # 初始化phone查询器
        if PHONE_AVAILABLE:
            try:
                self.phone_query = Phone()
            except Exception as e:
                print(f"Phone初始化失败: {e}")
                self.phone_query = None
        else:
            self.phone_query = None
        
        # 用户数据
        self.user_data = self.load_user_data()
        self.is_logged_in = False
        self.current_user = None
        
        # 历史记录
        self.query_history = []
        
        # 创建界面
        self.create_ui()
        
    def setup_mobile_theme(self):
        """设置移动风格主题"""
        style = ttk.Style()
        
        # 配置移动风格颜色
        self.colors = {
            'primary': '#2196F3',      # 蓝色主色调
            'primary_dark': '#1976D2',
            'accent': '#FF4081',       # 粉红强调色
            'background': '#FAFAFA',   # 浅灰背景
            'surface': '#FFFFFF',      # 白色表面
            'text_primary': '#212121', # 深灰文字
            'text_secondary': '#757575' # 浅灰文字
        }
        
        # 设置窗口背景
        self.root.configure(bg=self.colors['background'])
        
    def create_ui(self):
        """创建用户界面"""
        # 主容器
        self.main_frame = tk.Frame(self.root, bg=self.colors['background'])
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 检查登录状态
        if not self.is_logged_in:
            self.show_login_screen()
        else:
            self.show_main_screen()
    
    def show_login_screen(self):
        """显示登录界面"""
        # 清除现有控件
        for widget in self.main_frame.winfo_children():
            widget.destroy()
        
        # 应用标题
        title_frame = tk.Frame(self.main_frame, bg=self.colors['surface'], relief='flat')
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = tk.Label(
            title_frame,
            text="📱 号码归属地查询助手\nMobile Edition",
            font=('Arial', 18, 'bold'),
            bg=self.colors['surface'],
            fg=self.colors['primary'],
            justify=tk.CENTER,
            pady=20
        )
        title_label.pack()
        
        # 登录表单
        form_frame = tk.Frame(self.main_frame, bg=self.colors['surface'], relief='raised', bd=1)
        form_frame.pack(fill=tk.X, pady=(0, 20), padx=10)
        
        # 表单内容
        form_content = tk.Frame(form_frame, bg=self.colors['surface'])
        form_content.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # 邮箱输入
        tk.Label(
            form_content, 
            text="邮箱地址:",
            font=('Arial', 12),
            bg=self.colors['surface'],
            fg=self.colors['text_primary']
        ).pack(anchor='w', pady=(0, 5))
        
        self.email_var = tk.StringVar()
        self.email_entry = tk.Entry(
            form_content,
            textvariable=self.email_var,
            font=('Arial', 12),
            relief='solid',
            bd=1,
            highlightthickness=2,
            highlightcolor=self.colors['primary']
        )
        self.email_entry.pack(fill=tk.X, pady=(0, 15), ipady=8)
        self.email_entry.insert(0, "输入邮箱或使用 ssq 快速访问")
        self.email_entry.bind('<FocusIn>', self.on_email_focus_in)
        self.email_entry.bind('<FocusOut>', self.on_email_focus_out)
        
        # 密码输入
        tk.Label(
            form_content,
            text="密码:",
            font=('Arial', 12),
            bg=self.colors['surface'],
            fg=self.colors['text_primary']
        ).pack(anchor='w', pady=(0, 5))
        
        self.password_var = tk.StringVar()
        self.password_entry = tk.Entry(
            form_content,
            textvariable=self.password_var,
            show='*',
            font=('Arial', 12),
            relief='solid',
            bd=1,
            highlightthickness=2,
            highlightcolor=self.colors['primary']
        )
        self.password_entry.pack(fill=tk.X, pady=(0, 20), ipady=8)
        
        # 按钮区域
        button_frame = tk.Frame(form_content, bg=self.colors['surface'])
        button_frame.pack(fill=tk.X)
        
        # 登录按钮
        login_btn = tk.Button(
            button_frame,
            text="🚀 登录",
            font=('Arial', 12, 'bold'),
            bg=self.colors['primary'],
            fg='white',
            relief='flat',
            cursor='hand2',
            pady=10,
            command=self.handle_login
        )
        login_btn.pack(fill=tk.X, pady=(0, 10))
        
        # 注册按钮
        register_btn = tk.Button(
            button_frame,
            text="📝 注册",
            font=('Arial', 12),
            bg=self.colors['surface'],
            fg=self.colors['primary'],
            relief='solid',
            bd=1,
            cursor='hand2',
            pady=8,
            command=self.handle_register
        )
        register_btn.pack(fill=tk.X)
        
        # 提示信息
        tip_frame = tk.Frame(self.main_frame, bg=self.colors['background'])
        tip_frame.pack(fill=tk.X, pady=10)
        
        tip_label = tk.Label(
            tip_frame,
            text="💡 快速访问提示：邮箱输入 ssq 可直接进入",
            font=('Arial', 10),
            bg=self.colors['background'],
            fg=self.colors['text_secondary'],
            justify=tk.CENTER
        )
        tip_label.pack()
    
    def show_main_screen(self):
        """显示主功能界面"""
        # 清除现有控件
        for widget in self.main_frame.winfo_children():
            widget.destroy()
        
        # 顶部栏
        header_frame = tk.Frame(self.main_frame, bg=self.colors['primary'], height=60)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        header_frame.pack_propagate(False)
        
        # 标题和退出按钮
        header_content = tk.Frame(header_frame, bg=self.colors['primary'])
        header_content.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        app_title = tk.Label(
            header_content,
            text="📱 号码归属地查询",
            font=('Arial', 16, 'bold'),
            bg=self.colors['primary'],
            fg='white'
        )
        app_title.pack(side=tk.LEFT, pady=8)
        
        logout_btn = tk.Button(
            header_content,
            text="退出",
            font=('Arial', 10),
            bg='white',
            fg=self.colors['primary'],
            relief='flat',
            cursor='hand2',
            padx=15,
            command=self.handle_logout
        )
        logout_btn.pack(side=tk.RIGHT, pady=5)
        
        # 查询区域
        query_frame = tk.Frame(self.main_frame, bg=self.colors['surface'], relief='raised', bd=1)
        query_frame.pack(fill=tk.X, pady=(0, 10), padx=5)
        
        query_content = tk.Frame(query_frame, bg=self.colors['surface'])
        query_content.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # 查询标题
        query_title = tk.Label(
            query_content,
            text="🔍 手机号码查询",
            font=('Arial', 14, 'bold'),
            bg=self.colors['surface'],
            fg=self.colors['text_primary']
        )
        query_title.pack(anchor='w', pady=(0, 10))
        
        # 号码输入
        input_frame = tk.Frame(query_content, bg=self.colors['surface'])
        input_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.phone_var = tk.StringVar()
        self.phone_entry = tk.Entry(
            input_frame,
            textvariable=self.phone_var,
            font=('Arial', 14),
            relief='solid',
            bd=1,
            highlightthickness=2,
            highlightcolor=self.colors['primary']
        )
        self.phone_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=10)
        self.phone_entry.insert(0, "请输入11位手机号码")
        self.phone_entry.bind('<FocusIn>', self.on_phone_focus_in)
        self.phone_entry.bind('<FocusOut>', self.on_phone_focus_out)
        
        query_btn = tk.Button(
            input_frame,
            text="查询",
            font=('Arial', 12, 'bold'),
            bg=self.colors['accent'],
            fg='white',
            relief='flat',
            cursor='hand2',
            padx=20,
            pady=10,
            command=self.handle_query
        )
        query_btn.pack(side=tk.RIGHT, padx=(10, 0))
        
        # 结果显示区域
        result_frame = tk.Frame(query_content, bg=self.colors['background'], relief='solid', bd=1)
        result_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.result_text = tk.Text(
            result_frame,
            height=6,
            font=('Arial', 11),
            wrap=tk.WORD,
            relief='flat',
            bg=self.colors['background'],
            fg=self.colors['text_primary'],
            padx=10,
            pady=10,
            state='disabled'
        )
        self.result_text.pack(fill=tk.BOTH, expand=True)
        
        # 初始显示
        self.update_result_display("📝 查询结果将显示在这里\\n\\n💡 支持的运营商：移动、联通、电信\\n🎯 支持全国所有地区查询")
        
        # 历史记录区域
        history_frame = tk.Frame(self.main_frame, bg=self.colors['surface'], relief='raised', bd=1)
        history_frame.pack(fill=tk.BOTH, expand=True, padx=5)
        
        history_content = tk.Frame(history_frame, bg=self.colors['surface'])
        history_content.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # 历史记录标题
        history_header = tk.Frame(history_content, bg=self.colors['surface'])
        history_header.pack(fill=tk.X, pady=(0, 10))
        
        history_title = tk.Label(
            history_header,
            text="📋 查询历史",
            font=('Arial', 14, 'bold'),
            bg=self.colors['surface'],
            fg=self.colors['text_primary']
        )
        history_title.pack(side=tk.LEFT)
        
        clear_btn = tk.Button(
            history_header,
            text="🗑 清除",
            font=('Arial', 10),
            bg=self.colors['background'],
            fg=self.colors['text_secondary'],
            relief='flat',
            cursor='hand2',
            padx=10,
            command=self.clear_history
        )
        clear_btn.pack(side=tk.RIGHT)
        
        # 历史记录列表
        self.history_listbox = tk.Listbox(
            history_content,
            font=('Arial', 10),
            relief='solid',
            bd=1,
            selectmode=tk.SINGLE,
            bg=self.colors['background'],
            fg=self.colors['text_primary']
        )
        self.history_listbox.pack(fill=tk.BOTH, expand=True)
        self.history_listbox.bind('<Double-1>', self.on_history_select)
        
        # 加载历史记录
        self.load_history()
    
    def on_email_focus_in(self, event):
        """邮箱输入框获得焦点"""
        if self.email_var.get() == "输入邮箱或使用 ssq 快速访问":
            self.email_var.set("")
    
    def on_email_focus_out(self, event):
        """邮箱输入框失去焦点"""
        if not self.email_var.get():
            self.email_var.set("输入邮箱或使用 ssq 快速访问")
    
    def on_phone_focus_in(self, event):
        """号码输入框获得焦点"""
        if self.phone_var.get() == "请输入11位手机号码":
            self.phone_var.set("")
    
    def on_phone_focus_out(self, event):
        """号码输入框失去焦点"""
        if not self.phone_var.get():
            self.phone_var.set("请输入11位手机号码")
    
    def handle_login(self):
        """处理登录"""
        email = self.email_var.get().strip()
        password = self.password_var.get().strip()
        
        # 清除占位符文本
        if email == "输入邮箱或使用 ssq 快速访问":
            email = ""
        
        # 快速访问检查
        if email.lower() == 'ssq':
            self.quick_login()
            return
        
        # 验证输入
        if not email or not password:
            messagebox.showerror('错误', '请输入邮箱和密码')
            return
        
        # 检查用户数据
        if email in self.user_data:
            if self.user_data[email]['password'] == password:
                self.current_user = email
                self.is_logged_in = True
                self.show_main_screen()
                messagebox.showinfo('成功', f'欢迎回来！{email}')
            else:
                messagebox.showerror('错误', '密码错误')
        else:
            messagebox.showerror('错误', '用户不存在，请先注册')
    
    def handle_register(self):
        """处理注册"""
        email = self.email_var.get().strip()
        password = self.password_var.get().strip()
        
        # 清除占位符文本
        if email == "输入邮箱或使用 ssq 快速访问":
            email = ""
        
        # 快速访问检查
        if email.lower() == 'ssq':
            self.quick_login()
            return
        
        # 验证输入
        if not email or not password:
            messagebox.showerror('错误', '请输入邮箱和密码')
            return
        
        if '@' not in email:
            messagebox.showerror('错误', '请输入有效的邮箱地址')
            return
        
        if len(password) < 6:
            messagebox.showerror('错误', '密码长度至少6位')
            return
        
        # 检查用户是否已存在
        if email in self.user_data:
            messagebox.showerror('错误', '用户已存在，请直接登录')
            return
        
        # 创建新用户
        self.user_data[email] = {
            'password': password,
            'registration_time': datetime.datetime.now().isoformat(),
            'version': 'Simple-Mobile-V1.0'
        }
        
        self.save_user_data()
        self.current_user = email
        self.is_logged_in = True
        self.show_main_screen()
        messagebox.showinfo('成功', f'注册成功！欢迎 {email}')
    
    def quick_login(self):
        """ssq快速登录"""
        admin_email = "ssq@simplemobile.com"
        self.user_data[admin_email] = {
            'password': 'simplemobile123',
            'registration_time': datetime.datetime.now().isoformat(),
            'version': 'Simple-Mobile-V1.0',
            'is_admin': True
        }
        
        self.current_user = admin_email
        self.is_logged_in = True
        self.show_main_screen()
        messagebox.showinfo('快速访问', '已使用管理员身份登录')
    
    def handle_query(self):
        """处理号码查询"""
        phone_number = self.phone_var.get().strip()
        
        # 清除占位符文本
        if phone_number == "请输入11位手机号码":
            phone_number = ""
        
        if not phone_number:
            messagebox.showerror('错误', '请输入手机号码')
            return
        
        if len(phone_number) != 11 or not phone_number.startswith(('13', '14', '15', '16', '17', '18', '19')):
            messagebox.showerror('错误', '请输入正确的11位手机号码')
            return
        
        # 在后台线程执行查询
        threading.Thread(target=self.perform_query, args=(phone_number,), daemon=True).start()
        
        # 显示查询中状态
        self.update_result_display("🔍 正在查询中，请稍候...")
    
    def perform_query(self, phone_number):
        """执行查询操作"""
        try:
            if self.phone_query and PHONE_AVAILABLE:
                # 使用真实的phone库
                result = self.phone_query.find(phone_number)
                query_result = {
                    'phone': phone_number,
                    'province': result.get('province', '未知'),
                    'city': result.get('city', '未知'),
                    'operator': result.get('phone_type', '未知'),
                    'area_code': result.get('area_code', '未知')
                }
            else:
                # 使用模拟数据
                operators = ['移动', '联通', '电信']
                provinces = ['北京', '上海', '广东', '江苏', '浙江', '山东', '四川']
                cities = ['北京', '上海', '广州', '深圳', '南京', '杭州', '济南', '成都']
                
                import random
                query_result = {
                    'phone': phone_number,
                    'province': random.choice(provinces),
                    'city': random.choice(cities),
                    'operator': random.choice(operators),
                    'area_code': '010'
                }
            
            # 在主线程更新UI
            self.root.after(0, self.update_query_result, query_result)
            
        except Exception as e:
            error_msg = f"查询失败: {str(e)}"
            self.root.after(0, self.show_query_error, error_msg)
    
    def update_query_result(self, result):
        """更新查询结果"""
        result_text = f"""📱 查询结果

手机号码: {result['phone']}
归属省份: {result['province']}
归属城市: {result['city']}
运营商: {result['operator']}
区号: {result['area_code']}

查询时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

✅ 查询完成"""
        
        self.update_result_display(result_text)
        
        # 添加到历史记录
        self.add_to_history(result)
        
        # 清空输入框
        self.phone_var.set("请输入11位手机号码")
    
    def update_result_display(self, text):
        """更新结果显示"""
        self.result_text.config(state='normal')
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(1.0, text)
        self.result_text.config(state='disabled')
    
    def show_query_error(self, error_msg):
        """显示查询错误"""
        self.update_result_display(f"❌ 查询失败\\n\\n{error_msg}\\n\\n💡 请检查网络连接或稍后重试")
        messagebox.showerror('查询失败', error_msg)
    
    def add_to_history(self, result):
        """添加到历史记录"""
        history_item = {
            'phone': result['phone'],
            'province': result['province'],
            'city': result['city'],
            'operator': result['operator'],
            'time': datetime.datetime.now().strftime('%m-%d %H:%M')
        }
        
        # 添加到列表开头
        self.query_history.insert(0, history_item)
        
        # 保持最多20条记录
        if len(self.query_history) > 20:
            self.query_history = self.query_history[:20]
        
        # 更新界面
        self.update_history_display()
    
    def load_history(self):
        """加载历史记录"""
        try:
            if os.path.exists('simple_mobile_history.json'):
                with open('simple_mobile_history.json', 'r', encoding='utf-8') as f:
                    self.query_history = json.load(f)
        except Exception as e:
            print(f"加载历史记录失败: {e}")
            self.query_history = []
        
        self.update_history_display()
    
    def update_history_display(self):
        """更新历史记录显示"""
        self.history_listbox.delete(0, tk.END)
        
        for item in self.query_history:
            display_text = f"{item['phone']} - {item['province']}{item['city']} {item['operator']} ({item['time']})"
            self.history_listbox.insert(tk.END, display_text)
        
        # 保存历史记录
        self.save_history()
    
    def on_history_select(self, event):
        """历史记录选择事件"""
        selection = self.history_listbox.curselection()
        if selection:
            index = selection[0]
            if index < len(self.query_history):
                phone = self.query_history[index]['phone']
                self.phone_var.set(phone)
                self.handle_query()
    
    def clear_history(self):
        """清除历史记录"""
        if messagebox.askyesno('确认', '确定要清除所有历史记录吗？'):
            self.query_history = []
            self.update_history_display()
            messagebox.showinfo('完成', '历史记录已清除')
    
    def save_history(self):
        """保存历史记录"""
        try:
            with open('simple_mobile_history.json', 'w', encoding='utf-8') as f:
                json.dump(self.query_history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存历史记录失败: {e}")
    
    def handle_logout(self):
        """处理退出"""
        if messagebox.askyesno('确认', '确定要退出吗？'):
            self.is_logged_in = False
            self.current_user = None
            self.show_login_screen()
    
    def load_user_data(self):
        """加载用户数据"""
        try:
            if os.path.exists('simple_mobile_users.json'):
                with open('simple_mobile_users.json', 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"加载用户数据失败: {e}")
        return {}
    
    def save_user_data(self):
        """保存用户数据"""
        try:
            with open('simple_mobile_users.json', 'w', encoding='utf-8') as f:
                json.dump(self.user_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存用户数据失败: {e}")
    
    def run(self):
        """运行应用程序"""
        self.root.mainloop()

if __name__ == '__main__':
    try:
        app = SimpleMobileApp()
        app.run()
    except Exception as e:
        print(f"应用程序启动失败: {e}")
        input("按回车键退出...")