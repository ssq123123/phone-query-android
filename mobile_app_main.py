#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
号码归属地查询助手 - 移动版
基于Kivy框架的Android应用
"""

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserIconView
from kivy.uix.scrollview import ScrollView
from kivy.clock import Clock
import json
import os
import datetime
import threading
from functools import partial

# 尝试导入phone库
try:
    from phone import Phone
    PHONE_AVAILABLE = True
    print("✅ phone库可用")
except ImportError:
    PHONE_AVAILABLE = False
    print("⚠️ phone库未安装，使用模拟数据")
except Exception as e:
    PHONE_AVAILABLE = False
    print(f"⚠️ phone库初始化失败: {e}，使用模拟数据")

class PhoneQueryApp(App):
    def __init__(self):
        super().__init__()
        self.title = "📱 号码归属地查询助手"
        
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
        
        # 历史记录
        self.query_history = []
        
    def build(self):
        """构建主界面"""
        # 创建主布局
        self.main_layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # 检查登录状态
        if not self.is_logged_in:
            self.show_login_screen()
        else:
            self.show_main_screen()
        
        return self.main_layout
    
    def show_login_screen(self):
        """显示登录界面"""
        self.main_layout.clear_widgets()
        
        # 标题
        title_label = Label(
            text='📱 号码归属地查询助手\nMobile Edition',
            font_size='24sp',
            size_hint_y=0.3,
            halign='center'
        )
        title_label.bind(size=title_label.setter('text_size'))
        
        # 登录表单
        form_layout = GridLayout(cols=2, size_hint_y=0.4, spacing=10, row_force_default=True, row_default_height=60)
        
        # 邮箱输入
        form_layout.add_widget(Label(text='邮箱:', size_hint_x=0.3))
        self.email_input = TextInput(
            hint_text='输入邮箱或使用 ssq 快速访问',
            multiline=False,
            size_hint_x=0.7
        )
        form_layout.add_widget(self.email_input)
        
        # 密码输入
        form_layout.add_widget(Label(text='密码:', size_hint_x=0.3))
        self.password_input = TextInput(
            hint_text='输入密码',
            password=True,
            multiline=False,
            size_hint_x=0.7
        )
        form_layout.add_widget(self.password_input)
        
        # 按钮布局
        button_layout = BoxLayout(size_hint_y=0.2, spacing=10)
        
        login_btn = Button(
            text='🚀 登录',
            background_color=[0.2, 0.8, 0.4, 1]
        )
        login_btn.bind(on_press=self.handle_login)
        
        register_btn = Button(
            text='📝 注册',
            background_color=[0.4, 0.6, 0.8, 1]
        )
        register_btn.bind(on_press=self.handle_register)
        
        button_layout.add_widget(login_btn)
        button_layout.add_widget(register_btn)
        
        # 提示信息
        tip_label = Label(
            text='💡 快速访问：邮箱输入 ssq 可直接进入',
            font_size='14sp',
            size_hint_y=0.1,
            color=[0.7, 0.7, 0.7, 1]
        )
        
        # 添加到主布局
        self.main_layout.add_widget(title_label)
        self.main_layout.add_widget(form_layout)
        self.main_layout.add_widget(button_layout)
        self.main_layout.add_widget(tip_label)
    
    def show_main_screen(self):
        """显示主功能界面"""
        self.main_layout.clear_widgets()
        
        # 顶部工具栏
        toolbar = BoxLayout(size_hint_y=0.1, spacing=10)
        
        app_title = Label(
            text='📱 号码归属地查询',
            font_size='20sp',
            size_hint_x=0.7
        )
        
        logout_btn = Button(
            text='退出',
            size_hint_x=0.3,
            background_color=[0.8, 0.3, 0.3, 1]
        )
        logout_btn.bind(on_press=self.handle_logout)
        
        toolbar.add_widget(app_title)
        toolbar.add_widget(logout_btn)
        
        # 查询区域
        query_layout = BoxLayout(orientation='vertical', size_hint_y=0.3, spacing=5)
        
        query_label = Label(text='🔍 手机号码查询', font_size='18sp', size_hint_y=0.3)
        
        input_layout = BoxLayout(size_hint_y=0.4, spacing=10)
        self.phone_input = TextInput(
            hint_text='请输入手机号码',
            input_filter='int',
            multiline=False,
            size_hint_x=0.7
        )
        
        query_btn = Button(
            text='查询',
            size_hint_x=0.3,
            background_color=[0.2, 0.7, 0.9, 1]
        )
        query_btn.bind(on_press=self.handle_query)
        
        input_layout.add_widget(self.phone_input)
        input_layout.add_widget(query_btn)
        
        # 结果显示
        self.result_label = Label(
            text='查询结果将显示在这里',
            text_size=(None, None),
            halign='left',
            valign='top',
            size_hint_y=0.3
        )
        
        query_layout.add_widget(query_label)
        query_layout.add_widget(input_layout)
        query_layout.add_widget(self.result_label)
        
        # 历史记录区域
        history_layout = BoxLayout(orientation='vertical', size_hint_y=0.5, spacing=5)
        
        history_label = Label(text='📋 查询历史', font_size='18sp', size_hint_y=0.1)
        
        # 历史记录列表
        self.history_scroll = ScrollView(size_hint_y=0.8)
        self.history_list = BoxLayout(orientation='vertical', size_hint_y=None, spacing=5)
        self.history_list.bind(minimum_height=self.history_list.setter('height'))
        self.history_scroll.add_widget(self.history_list)
        
        clear_btn = Button(
            text='🗑 清除历史',
            size_hint_y=0.1,
            background_color=[0.7, 0.5, 0.5, 1]
        )
        clear_btn.bind(on_press=self.clear_history)
        
        history_layout.add_widget(history_label)
        history_layout.add_widget(self.history_scroll)
        history_layout.add_widget(clear_btn)
        
        # 添加到主布局
        self.main_layout.add_widget(toolbar)
        self.main_layout.add_widget(query_layout)
        self.main_layout.add_widget(history_layout)
        
        # 加载历史记录
        self.load_history()
    
    def handle_login(self, instance):
        """处理登录"""
        email = self.email_input.text.strip()
        password = self.password_input.text.strip()
        
        # 快速访问检查
        if email.lower() == 'ssq':
            self.quick_login()
            return
        
        # 验证输入
        if not email or not password:
            self.show_popup('错误', '请输入邮箱和密码')
            return
        
        # 检查用户数据
        if email in self.user_data:
            if self.user_data[email]['password'] == password:
                self.current_user = email
                self.is_logged_in = True
                self.show_main_screen()
                self.show_popup('成功', f'欢迎回来！{email}')
            else:
                self.show_popup('错误', '密码错误')
        else:
            self.show_popup('错误', '用户不存在，请先注册')
    
    def handle_register(self, instance):
        """处理注册"""
        email = self.email_input.text.strip()
        password = self.password_input.text.strip()
        
        # 快速访问检查
        if email.lower() == 'ssq':
            self.quick_login()
            return
        
        # 验证输入
        if not email or not password:
            self.show_popup('错误', '请输入邮箱和密码')
            return
        
        if '@' not in email:
            self.show_popup('错误', '请输入有效的邮箱地址')
            return
        
        if len(password) < 6:
            self.show_popup('错误', '密码长度至少6位')
            return
        
        # 检查用户是否已存在
        if email in self.user_data:
            self.show_popup('错误', '用户已存在，请直接登录')
            return
        
        # 创建新用户
        self.user_data[email] = {
            'password': password,
            'registration_time': datetime.datetime.now().isoformat(),
            'version': 'Mobile-V1.0'
        }
        
        self.save_user_data()
        self.current_user = email
        self.is_logged_in = True
        self.show_main_screen()
        self.show_popup('成功', f'注册成功！欢迎 {email}')
    
    def quick_login(self):
        """ssq快速登录"""
        admin_email = "ssq@mobile.com"
        self.user_data[admin_email] = {
            'password': 'mobile123',
            'registration_time': datetime.datetime.now().isoformat(),
            'version': 'Mobile-V1.0',
            'is_admin': True
        }
        
        self.current_user = admin_email
        self.is_logged_in = True
        self.show_main_screen()
        self.show_popup('快速访问', '已使用管理员身份登录')
    
    def handle_query(self, instance):
        """处理号码查询"""
        phone_number = self.phone_input.text.strip()
        
        if not phone_number:
            self.show_popup('错误', '请输入手机号码')
            return
        
        if len(phone_number) != 11 or not phone_number.startswith(('13', '14', '15', '16', '17', '18', '19')):
            self.show_popup('错误', '请输入正确的11位手机号码')
            return
        
        # 在后台线程执行查询
        threading.Thread(target=self.perform_query, args=(phone_number,), daemon=True).start()
    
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
                provinces = ['北京', '上海', '广东', '江苏', '浙江']
                cities = ['北京', '上海', '广州', '南京', '杭州']
                
                import random
                query_result = {
                    'phone': phone_number,
                    'province': random.choice(provinces),
                    'city': random.choice(cities),
                    'operator': random.choice(operators),
                    'area_code': '010'
                }
            
            # 在主线程更新UI
            Clock.schedule_once(partial(self.update_query_result, query_result), 0)
            
        except Exception as e:
            error_msg = f"查询失败: {str(e)}"
            Clock.schedule_once(partial(self.show_query_error, error_msg), 0)
    
    def update_query_result(self, result, dt):
        """更新查询结果"""
        result_text = f"""📱 查询结果：

手机号码: {result['phone']}
归属地: {result['province']} - {result['city']}
运营商: {result['operator']}
区号: {result['area_code']}
查询时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"""
        
        self.result_label.text = result_text
        self.result_label.text_size = (self.result_label.width, None)
        
        # 添加到历史记录
        self.add_to_history(result)
        
        # 清空输入框
        self.phone_input.text = ''
    
    def show_query_error(self, error_msg, dt):
        """显示查询错误"""
        self.show_popup('查询失败', error_msg)
    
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
            if os.path.exists('mobile_query_history.json'):
                with open('mobile_query_history.json', 'r', encoding='utf-8') as f:
                    self.query_history = json.load(f)
        except Exception as e:
            print(f"加载历史记录失败: {e}")
            self.query_history = []
        
        self.update_history_display()
    
    def update_history_display(self):
        """更新历史记录显示"""
        self.history_list.clear_widgets()
        
        for item in self.query_history:
            history_btn = Button(
                text=f"{item['phone']} - {item['province']}{item['city']} {item['operator']} ({item['time']})",
                size_hint_y=None,
                height=50,
                background_color=[0.9, 0.9, 0.9, 1],
                color=[0, 0, 0, 1]
            )
            history_btn.bind(on_press=partial(self.requery_from_history, item['phone']))
            self.history_list.add_widget(history_btn)
        
        # 保存历史记录
        self.save_history()
    
    def requery_from_history(self, phone, instance):
        """从历史记录重新查询"""
        self.phone_input.text = phone
        self.handle_query(None)
    
    def clear_history(self, instance):
        """清除历史记录"""
        self.query_history = []
        self.update_history_display()
        self.show_popup('完成', '历史记录已清除')
    
    def save_history(self):
        """保存历史记录"""
        try:
            with open('mobile_query_history.json', 'w', encoding='utf-8') as f:
                json.dump(self.query_history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存历史记录失败: {e}")
    
    def handle_logout(self, instance):
        """处理退出"""
        self.is_logged_in = False
        self.current_user = None
        self.show_login_screen()
        self.show_popup('退出', '已安全退出')
    
    def load_user_data(self):
        """加载用户数据"""
        try:
            if os.path.exists('mobile_user_data.json'):
                with open('mobile_user_data.json', 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"加载用户数据失败: {e}")
        return {}
    
    def save_user_data(self):
        """保存用户数据"""
        try:
            with open('mobile_user_data.json', 'w', encoding='utf-8') as f:
                json.dump(self.user_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存用户数据失败: {e}")
    
    def show_popup(self, title, message):
        """显示弹窗"""
        content = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        message_label = Label(
            text=message,
            text_size=(300, None),
            halign='center',
            valign='middle'
        )
        
        close_btn = Button(
            text='确定',
            size_hint_y=0.3,
            background_color=[0.3, 0.7, 0.9, 1]
        )
        
        content.add_widget(message_label)
        content.add_widget(close_btn)
        
        popup = Popup(
            title=title,
            content=content,
            size_hint=(0.8, 0.4),
            auto_dismiss=False
        )
        
        close_btn.bind(on_press=popup.dismiss)
        popup.open()

if __name__ == '__main__':
    PhoneQueryApp().run()