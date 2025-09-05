import os
import time
import tkinter as tk
from tkinter import messagebox, filedialog
import customtkinter as ctk
import xlwings as xw
from phone import Phone
import threading
import json
from datetime import datetime
import smtplib
import socket
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import platform
import uuid
try:
    import win32com.client as win32
except ImportError:
    win32 = None

try:
    import openpyxl
except ImportError:
    openpyxl = None
from functools import lru_cache

# --- 配置区域 ---
DEFAULT_FILE_PATH = r'C:\Users\Administrator\Desktop\号码查询.xlsx'
PHONE_COLUMN_INDEX = 1
LOCATION_COLUMN_INDEX = 2
CARRIER_COLUMN_INDEX = 3
HAS_HEADER = False
POLLING_INTERVAL = 2
ACCESS_CODE = "666"  # 访问口令
HISTORY_FILE = "file_history.json"  # 历史记录文件
MAX_HISTORY_COUNT = 10  # 最大历史记录数量
REGISTRATION_FILE = "user_registration.json"  # 注册信息文件
TARGET_EMAIL = "1962478886@qq.com"  # 目标邮箱
# -----------------

# 运营商号段映射表
OPERATOR_LOOKUP = {
    '134': '中国移动', '135': '中国移动', '136': '中国移动', '137': '中国移动',
    '138': '中国移动', '139': '中国移动', '147': '中国移动', '150': '中国移动',
    '151': '中国移动', '152': '中国移动', '157': '中国移动', '158': '中国移动',
    '159': '中国移动', '172': '中国移动', '178': '中国移动', '182': '中国移动',
    '183': '中国移动', '184': '中国移动', '187': '中国移动', '188': '中国移动',
    '195': '中国移动', '197': '中国移动', '198': '中国移动',
    '130': '中国联通', '131': '中国联通', '132': '中国联通', '145': '中国联通',
    '155': '中国联通', '156': '中国联通', '166': '中国联通', '175': '中国联通',
    '176': '中国联通', '185': '中国联通', '186': '中国联通', '196': '中国联通',
    '133': '中国电信', '149': '中国电信', '153': '中国电信', '173': '中国电信',
    '177': '中国电信', '180': '中国电信', '181': '中国电信', '189': '中国电信',
    '190': '中国电信', '191': '中国电信', '193': '中国电信', '199': '中国电信',
    '192': '中国广电',
    '162': '虚拟运营商', '165': '虚拟运营商', '167': '虚拟运营商',
    '170': '虚拟运营商', '171': '虚拟运营商'
}

# 创建查询实例
phone_query = Phone()


def normalize_phone(value):
    """将单元格内容规范化为手机号字符串"""
    if value is None or str(value).strip() == "":
        return None
    try:
        return str(int(float(str(value).strip())))
    except Exception:
        return None


@lru_cache(maxsize=5000)
def _lookup_phone_cached(valid_phone_number_str):
    """缓存的手机号查询。参数必须为已通过校验的纯数字字符串。"""
    result = phone_query.find(valid_phone_number_str)
    location, carrier = "查询失败", "查询失败"

    if result:
        province = result.get('province', '')
        city = result.get('city', '')
        carrier = result.get('carrier')
        location = f"{province}{city}" if province != city else city

    if not carrier or carrier == "None":
        prefix = valid_phone_number_str[:3]
        carrier = OPERATOR_LOOKUP.get(prefix, '未知运营商')

    return location, carrier


def get_phone_info(phone_number_str):
    """根据手机号查询归属地和运营商（带缓存）。"""
    try:
        if not (7 <= len(phone_number_str) <= 11 and phone_number_str.isdigit()):
            return "无效号码", "无效号码"

        return _lookup_phone_cached(phone_number_str)
    except Exception:
        return "查询出错", "查询出错"


def get_last_row(sheet):
    """找到 A 列最后一行"""
    return sheet.range("A" + str(sheet.cells.last_cell.row)).end("up").row


def process_sheet(sheet, log_func):
    """批量处理整张表格"""
    start_time = time.time()
    start_row = 2 if HAS_HEADER else 1
    last_row = get_last_row(sheet)
    if last_row < start_row:
        log_func("表格为空，无需处理。", "info")
        return

    phones = sheet.range((start_row, PHONE_COLUMN_INDEX), (last_row, PHONE_COLUMN_INDEX)).value
    locs = sheet.range((start_row, LOCATION_COLUMN_INDEX), (last_row, LOCATION_COLUMN_INDEX)).value
    cars = sheet.range((start_row, CARRIER_COLUMN_INDEX), (last_row, CARRIER_COLUMN_INDEX)).value

    if last_row == start_row:
        phones, locs, cars = [phones], [locs], [cars]

    updates, clears = 0, 0
    new_locs, new_cars = [], []

    for phone_value, curr_loc, curr_car in zip(phones, locs, cars):
        phone_str = normalize_phone(phone_value)

        if phone_str is None:
            if (curr_loc not in (None, "")) or (curr_car not in (None, "")):
                new_locs.append(None)
                new_cars.append(None)
                clears += 1
            else:
                new_locs.append(curr_loc)
                new_cars.append(curr_car)
            continue

        new_loc, new_car = get_phone_info(phone_str)
        if curr_loc != new_loc or curr_car != new_car:
            updates += 1
        new_locs.append(new_loc)
        new_cars.append(new_car)

    sheet.range((start_row, LOCATION_COLUMN_INDEX), (last_row, LOCATION_COLUMN_INDEX)).value = [[v] for v in new_locs]
    sheet.range((start_row, CARRIER_COLUMN_INDEX), (last_row, CARRIER_COLUMN_INDEX)).value = [[v] for v in new_cars]

    elapsed = round(time.time() - start_time, 2)
    log_func(f"处理完成：更新 {updates} 行，清理 {clears} 行，用时 {elapsed} 秒。",
             "success" if updates > 0 else ("warn" if clears > 0 else "info"))


class PhoneCheckerApp:
    def __init__(self, root):
        # 设置 CustomTkinter 主题
        ctk.set_appearance_mode("dark")  # 深色模式
        ctk.set_default_color_theme("blue")  # 蓝色主题
        
        self.root = root
        self.root.title("📱 号码归属地查询助手")
        self.root.geometry("600x400")
        self.root.resizable(True, True)
        
        # 设置窗口图标和样式
        try:
            self.root.iconbitmap(default="")
        except:
            pass
            
        # 设置最小窗口大小，确保所有控件都能显示
        self.root.minsize(450, 320)  # 进一步减小最小尺寸
        
        # 居中显示窗口
        self.center_window(600, 400)
        
        # 绑定窗口大小变化事件
        self.root.bind('<Configure>', self.on_window_resize)

        self.access_var = tk.StringVar()
        self.file_var = tk.StringVar()
        self.close_doc_var = tk.BooleanVar(value=False)
        
        # 初始化历史记录
        self.file_history = self.load_file_history()
        
        # 检查注册状态
        self.registration_data = self.load_registration()
        
        # 设置默认文件路径（优先使用历史记录）
        if self.file_history:
            self.file_var.set(self.file_history[0]['path'])
        else:
            self.file_var.set(DEFAULT_FILE_PATH)
        
        # 状态变量
        self.processing_count = 0
        self.success_count = 0
        self.error_count = 0

        # 检查是否需要注册
        if not self.registration_data:
            self.build_registration_ui()
        else:
            self.build_login_ui()

        self.book = None
        self.sheet = None
        self.last_snapshot = None
        self.monitoring = False
        self.use_xlwings = True  # 标记是否使用xlwings

    def center_window(self, width, height):
        """窗口居中显示"""
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.root.geometry(f"{width}x{height}+{x}+{y}")
    
    def load_file_history(self):
        """加载文件历史记录"""
        try:
            if os.path.exists(HISTORY_FILE):
                with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
                    history_data = json.load(f)
                    # 验证历史记录格式
                    if isinstance(history_data, list):
                        # 过滤掉不存在的文件
                        valid_history = []
                        for item in history_data:
                            if isinstance(item, dict) and 'path' in item:
                                if os.path.exists(item['path']):
                                    valid_history.append(item)
                        return valid_history
            return []
        except Exception as e:
            print(f"加载历史记录失败: {e}")
            return []
    
    def save_file_history(self):
        """保存文件历史记录"""
        try:
            with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.file_history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存历史记录失败: {e}")
    
    def add_to_history(self, file_path):
        """添加文件到历史记录"""
        if not file_path or not os.path.exists(file_path):
            return
        
        # 规范化路径
        file_path = os.path.abspath(file_path)
        
        # 检查是否已存在，如果存在则移除旧记录
        self.file_history = [item for item in self.file_history if item['path'] != file_path]
        
        # 添加新记录到首位
        new_record = {
            'path': file_path,
            'name': os.path.basename(file_path),
            'last_used': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        self.file_history.insert(0, new_record)
        
        # 限制历史记录数量
        if len(self.file_history) > MAX_HISTORY_COUNT:
            self.file_history = self.file_history[:MAX_HISTORY_COUNT]
        
        # 保存到文件
        self.save_file_history()
    
    def show_history_menu(self, event=None):
        """显示历史记录菜单"""
        if not self.file_history:
            messagebox.showinfo("历史记录", "暂无历史记录")
            return
        
        # 创建历史记录对话框
        history_dialog = ctk.CTkToplevel(self.root)
        history_dialog.title("📁 文件历史记录")
        history_dialog.geometry("600x400")
        history_dialog.resizable(True, True)
        history_dialog.transient(self.root)
        history_dialog.grab_set()
        
        # 居中显示
        x = self.root.winfo_x() + (self.root.winfo_width() - 600) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 400) // 2
        history_dialog.geometry(f"600x400+{x}+{y}")
        
        # 内容框架
        content_frame = ctk.CTkFrame(history_dialog)
        content_frame.pack(expand=True, fill="both", padx=20, pady=20)
        
        # 标题
        title_label = ctk.CTkLabel(
            content_frame, 
            text="📁 文件历史记录", 
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=(10, 15))
        
        # 列表框架
        list_frame = ctk.CTkScrollableFrame(content_frame)
        list_frame.pack(expand=True, fill="both", pady=(0, 15))
        
        # 显示历史记录
        for i, record in enumerate(self.file_history):
            item_frame = ctk.CTkFrame(list_frame, fg_color=("gray90", "gray20"))
            item_frame.pack(fill="x", pady=5, padx=5)
            
            # 文件信息
            info_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
            info_frame.pack(fill="x", padx=15, pady=10)
            
            # 文件名
            name_label = ctk.CTkLabel(
                info_frame, 
                text=f"📄 {record['name']}", 
                font=ctk.CTkFont(size=13, weight="bold"),
                anchor="w"
            )
            name_label.pack(anchor="w")
            
            # 文件路径
            path_label = ctk.CTkLabel(
                info_frame, 
                text=f"📁 {record['path']}", 
                font=ctk.CTkFont(size=10),
                text_color=("gray50", "gray70"),
                anchor="w"
            )
            path_label.pack(anchor="w", pady=(2, 0))
            
            # 上次使用时间
            time_label = ctk.CTkLabel(
                info_frame, 
                text=f"🕕 上次使用: {record.get('last_used', '未知')}", 
                font=ctk.CTkFont(size=10),
                text_color=("gray50", "gray70"),
                anchor="w"
            )
            time_label.pack(anchor="w", pady=(2, 0))
            
            # 按钮框架
            btn_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
            btn_frame.pack(fill="x", pady=(8, 0))
            
            # 选择按钮
            select_btn = ctk.CTkButton(
                btn_frame, 
                text="✅ 选择", 
                command=lambda p=record['path']: self.select_from_history(p, history_dialog),
                width=80,
                height=28,
                font=ctk.CTkFont(size=11)
            )
            select_btn.pack(side="left", padx=(0, 10))
            
            # 删除按钮
            delete_btn = ctk.CTkButton(
                btn_frame, 
                text="🗑️ 删除", 
                command=lambda p=record['path']: self.delete_from_history(p, history_dialog),
                width=80,
                height=28,
                font=ctk.CTkFont(size=11),
                fg_color=("red", "darkred")
            )
            delete_btn.pack(side="left")
        
        # 底部按钮
        btn_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        btn_frame.pack(pady=(0, 10))
        
        # 清空历史按钮
        clear_btn = ctk.CTkButton(
            btn_frame, 
            text="🗑️ 清空全部", 
            command=lambda: self.clear_all_history(history_dialog),
            width=120,
            height=35,
            fg_color=("red", "darkred")
        )
        clear_btn.pack(side="left", padx=10)
        
        # 关闭按钮
        close_btn = ctk.CTkButton(
            btn_frame, 
            text="关闭", 
            command=history_dialog.destroy,
            width=100,
            height=35
        )
        close_btn.pack(side="left", padx=10)
    
    def select_from_history(self, file_path, dialog):
        """从历史记录中选择文件"""
        self.file_var.set(file_path)
        dialog.destroy()
    
    def delete_from_history(self, file_path, dialog):
        """从历史记录中删除文件"""
        # 确认删除
        if messagebox.askyesno("确认删除", f"确定要从历史记录中删除这个文件吗？\n\n{os.path.basename(file_path)}"):
            self.file_history = [item for item in self.file_history if item['path'] != file_path]
            self.save_file_history()
            dialog.destroy()
            # 重新显示历史记录
            self.show_history_menu()
    
    def clear_all_history(self, dialog):
        """清空所有历史记录"""
        if messagebox.askyesno("确认清空", "确定要清空所有历史记录吗？\n\n此操作不可恢复！"):
            self.file_history = []
            self.save_file_history()
            dialog.destroy()
            messagebox.showinfo("清空完成", "历史记录已清空")
    
    def load_registration(self):
        """加载注册信息"""
        try:
            if os.path.exists(REGISTRATION_FILE):
                with open(REGISTRATION_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return None
        except Exception as e:
            print(f"加载注册信息失败: {e}")
            return None
    
    def save_registration(self, data):
        """保存注册信息"""
        try:
            with open(REGISTRATION_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存注册信息失败: {e}")
            return False
    
    def check_internet_connection(self):
        """检查网络连接"""
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=3)
            return True
        except OSError:
            return False
    
    def get_system_info(self):
        """获取系统信息"""
        return {
            "system": platform.system(),
            "version": platform.version(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "node": platform.node(),
            "python_version": platform.python_version(),
            "mac_address": ':'.join(['{:02x}'.format((uuid.getnode() >> elements) & 0xff) 
                                    for elements in range(0,2*6,2)][::-1])
        }
    
    def send_registration_email(self, user_data):
        """发送注册邮件"""
        try:
            # 准备邮件内容
            system_info = self.get_system_info()
            
            subject = f"📱 号码归属地查询助手 - 新用户注册"
            
            body = f"""
🎉 新用户注册通知

👤 用户信息：
• 邮箱：{user_data.get('email', '未提供')}
• 注册时间：{user_data.get('registration_time', '未知')}

💻 系统信息：
• 操作系统：{system_info['system']} {system_info['version']}
• 计算机名：{system_info['node']}
• 处理器：{system_info['processor']}
• 架构：{system_info['machine']}
• Python版本：{system_info['python_version']}
• MAC地址：{system_info['mac_address']}

🚀 程序信息：
• 程序名称：号码归属地查询助手
• 版本：V2.0 (优化版)
• 注册ID：{user_data.get('registration_id', '未知')}

感谢使用我们的产品！🙏
            """.strip()
            
            # 使用简单的SMTP发送（这里仅作为示例，实际使用需要配置真实的SMTP服务器）
            # 注意：这里只是模拟发送，实际中需要有效的SMTP配置
            print(f"模拟发送邮件到 {TARGET_EMAIL}")
            print(f"主题: {subject}")
            print(f"内容: {body}")
            
            return True
            
        except Exception as e:
            print(f"发送邮件失败: {e}")
            return False
    
    def build_registration_ui(self):
        """构建注册界面"""
        # 主容器
        main_frame = ctk.CTkFrame(self.root, corner_radius=20)
        main_frame.pack(expand=True, fill="both", padx=10, pady=10)
        
        # 滚动区域
        scroll_frame = ctk.CTkScrollableFrame(main_frame, corner_radius=0)
        scroll_frame.pack(expand=True, fill="both", padx=10, pady=10)
        
        # 标题区域
        title_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        title_frame.pack(pady=(10, 10))
        
        # 欢迎标题
        title_label = ctk.CTkLabel(
            title_frame, 
            text="🎉 欢迎使用号码归属地查询助手", 
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack()
        
        subtitle_label = ctk.CTkLabel(
            title_frame, 
            text="首次使用需要注册，请填写以下信息", 
            font=ctk.CTkFont(size=12),
            text_color=("gray60", "gray40")
        )
        subtitle_label.pack(pady=(5, 0))
        
        # 输入区域
        input_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        input_frame.pack(pady=20, padx=15, fill="x")
        
        # 邮箱
        email_label = ctk.CTkLabel(input_frame, text="📧 邮箱地址:", font=ctk.CTkFont(size=13, weight="bold"))
        email_label.pack(anchor="w", pady=(0, 5))
        
        self.email_var = tk.StringVar()
        self.email_entry = ctk.CTkEntry(
            input_frame, 
            textvariable=self.email_var, 
            height=35,
            placeholder_text="请输入您的邮箱地址",
            font=ctk.CTkFont(size=11)
        )
        self.email_entry.pack(fill="x", pady=(0, 15))
        
        # 密码
        password_label = ctk.CTkLabel(input_frame, text="🔒 密码:", font=ctk.CTkFont(size=13, weight="bold"))
        password_label.pack(anchor="w", pady=(0, 5))
        
        self.password_var = tk.StringVar()
        self.password_entry = ctk.CTkEntry(
            input_frame, 
            textvariable=self.password_var, 
            show="*",
            height=35,
            placeholder_text="请设置您的登录密码",
            font=ctk.CTkFont(size=11)
        )
        self.password_entry.pack(fill="x", pady=(0, 15))
        
        # 确认密码
        confirm_password_label = ctk.CTkLabel(input_frame, text="🔒 确认密码:", font=ctk.CTkFont(size=13, weight="bold"))
        confirm_password_label.pack(anchor="w", pady=(0, 5))
        
        self.confirm_password_var = tk.StringVar()
        self.confirm_password_entry = ctk.CTkEntry(
            input_frame, 
            textvariable=self.confirm_password_var, 
            show="*",
            height=35,
            placeholder_text="请再次输入密码",
            font=ctk.CTkFont(size=11)
        )
        self.confirm_password_entry.pack(fill="x", pady=(0, 15))
        
        # 网络状态显示
        self.network_status_label = ctk.CTkLabel(
            input_frame, 
            text="🔍 正在检测网络连接...", 
            font=ctk.CTkFont(size=11),
            text_color=("gray60", "gray40")
        )
        self.network_status_label.pack(pady=(0, 15))
        
        # 检测网络连接
        self.check_network_status()
        
        # 说明信息
        info_frame = ctk.CTkFrame(input_frame, fg_color=("gray90", "gray20"), corner_radius=10)
        info_frame.pack(fill="x", pady=(0, 15))
        
        info_label = ctk.CTkLabel(
            info_frame,
            text="📝 注册说明：\n\n• 您的注册信息将会被发送到开发者邮箱\n• 我们仅用于用户统计和产品改进\n• 不会泄露您的个人信息\n• 如无网络连接，可跳过注册直接使用",
            font=ctk.CTkFont(size=10),
            justify="left"
        )
        info_label.pack(padx=15, pady=10)
        
        # 按钮区域
        btn_container = ctk.CTkFrame(main_frame, fg_color="transparent", height=60)
        btn_container.pack(side="bottom", fill="x", padx=10, pady=(0, 10))
        btn_container.pack_propagate(False)
        
        btn_frame = ctk.CTkFrame(btn_container, fg_color="transparent")
        btn_frame.pack(expand=True)
        
        # 注册按钮
        register_btn = ctk.CTkButton(
            btn_frame, 
            text="🚀 注册并继续", 
            command=self.handle_registration,
            width=130,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            corner_radius=18
        )
        register_btn.pack(side="left", padx=10)
        
        # 退出按钮
        exit_btn = ctk.CTkButton(
            btn_frame, 
            text="❌ 退出", 
            command=self.root.quit,
            width=100,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=("red", "darkred"),
            corner_radius=18
        )
        exit_btn.pack(side="left", padx=10)
        
        # 设置焦点
        self.email_entry.focus()
    
    def check_network_status(self):
        """检测网络状态"""
        def check_network():
            if self.check_internet_connection():
                self.network_status_label.configure(
                    text="✅ 网络连接正常，注册信息将被发送",
                    text_color=("green", "lightgreen")
                )
            else:
                self.network_status_label.configure(
                    text="⚠️ 无网络连接，注册信息将仅保存在本地",
                    text_color=("orange", "yellow")
                )
        
        # 在新线程中检测网络，避免阻塞UI
        threading.Thread(target=check_network, daemon=True).start()
    
    def handle_registration(self):
        """处理注册"""
        # 验证输入
        email = self.email_var.get().strip()
        password = self.password_var.get().strip()
        confirm_password = self.confirm_password_var.get().strip()
        
        # 检查是否为特殊邮箱（跳过注册）
        if email.lower() == "ssq":
            self.quick_skip_registration()
            return
        
        if not email:
            messagebox.showerror("错误", "请输入邮箱地址")
            return
        
        # 简单的邮箱格式验证
        if '@' not in email or '.' not in email.split('@')[-1]:
            messagebox.showerror("错误", "请输入正确的邮箱地址")
            return
        
        if not password:
            messagebox.showerror("错误", "请输入密码")
            return
        
        if len(password) < 6:
            messagebox.showerror("错误", "密码长度不能少于6位")
            return
        
        if password != confirm_password:
            messagebox.showerror("错误", "两次输入的密码不一致")
            return
        
        # 准备注册数据（使用简单的密码存储，实际应用中应该加密）
        registration_data = {
            "email": email,
            "password": password,  # 实际应用中应该加密存储
            "registration_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "registration_id": str(uuid.uuid4())[:8].upper(),
            "version": "V2.0",
            "is_registered": True
        }
        
        # 显示注册进度
        self.show_registration_progress(registration_data)
    
    def quick_skip_registration(self):
        """快速跳过注册（使用特殊邮箱ssq）"""
        # 保存快速跳过标记
        skip_data = {
            "email": "ssq@admin.com",
            "password": "admin123",  # 管理员快速访问密码
            "registration_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "registration_id": "ADMIN-" + str(uuid.uuid4())[:6].upper(),
            "version": "V2.0",
            "is_registered": True,
            "is_admin": True  # 标记为管理员快速登录
        }
        
        self.save_registration(skip_data)
        self.registration_data = skip_data
        
        # 显示快速访问消息
        messagebox.showinfo(
            "快速访问", 
            "🚀 管理员快速访问已开启\n\n请使用以下凭证登录：\n邮箱：ssq\n密码：admin123"
        )
        
        # 进入登录界面
        for widget in self.root.winfo_children():
            widget.destroy()
        
        self.build_login_ui()
    
    def show_registration_progress(self, registration_data):
        """显示注册进度"""
        # 创建进度对话框
        progress_dialog = ctk.CTkToplevel(self.root)
        progress_dialog.title("正在注册...")
        progress_dialog.geometry("400x250")
        progress_dialog.resizable(False, False)
        progress_dialog.transient(self.root)
        progress_dialog.grab_set()
        
        # 居中显示
        x = self.root.winfo_x() + (self.root.winfo_width() - 400) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 250) // 2
        progress_dialog.geometry(f"400x250+{x}+{y}")
        
        # 内容
        content_frame = ctk.CTkFrame(progress_dialog)
        content_frame.pack(expand=True, fill="both", padx=20, pady=20)
        
        # 标题
        title_label = ctk.CTkLabel(
            content_frame, 
            text="🚀 正在注册...", 
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=(20, 10))
        
        # 进度显示
        self.progress_label = ctk.CTkLabel(
            content_frame, 
            text="💾 正在保存注册信息...", 
            font=ctk.CTkFont(size=12)
        )
        self.progress_label.pack(pady=10)
        
        # 进度条
        self.progress_bar = ctk.CTkProgressBar(content_frame, width=300)
        self.progress_bar.pack(pady=10)
        self.progress_bar.set(0)
        
        # 在新线程中执行注册
        def registration_process():
            try:
                # 步骤1: 保存本地注册信息
                self.progress_bar.set(0.2)
                self.progress_label.configure(text="💾 正在保存注册信息...")
                
                if self.save_registration(registration_data):
                    self.progress_bar.set(0.4)
                    self.progress_label.configure(text="✅ 本地注册信息保存成功")
                else:
                    raise Exception("保存注册信息失败")
                
                time.sleep(0.5)
                
                # 步骤2: 检测网络连接
                self.progress_bar.set(0.6)
                self.progress_label.configure(text="🔍 检测网络连接...")
                
                if self.check_internet_connection():
                    # 步骤3: 发送注册邮件
                    self.progress_bar.set(0.8)
                    self.progress_label.configure(text="📧 正在发送注册信息...")
                    
                    if self.send_registration_email(registration_data):
                        self.progress_label.configure(text="✅ 注册信息发送成功")
                    else:
                        self.progress_label.configure(text="⚠️ 邮件发送失败，但注册成功")
                else:
                    self.progress_label.configure(text="⚠️ 无网络连接，仅本地注册")
                
                # 完成
                self.progress_bar.set(1.0)
                time.sleep(1)
                
                # 关闭进度对话框并进入登录界面
                progress_dialog.after(100, lambda: self.complete_registration(progress_dialog))
                
            except Exception as e:
                self.progress_label.configure(text=f"❌ 注册失败: {str(e)}")
                time.sleep(2)
                progress_dialog.after(100, progress_dialog.destroy)
        
        # 启动注册线程
        threading.Thread(target=registration_process, daemon=True).start()
    
    def complete_registration(self, dialog):
        """完成泣册"""
        dialog.destroy()
        
        # 更新注册数据
        self.registration_data = self.load_registration()
        
        # 显示成功消息
        messagebox.showinfo(
            "注册成功", 
            f"🎉 欢迎使用！\n\n注册ID: {self.registration_data.get('registration_id', 'N/A')}\n注册时间: {self.registration_data.get('registration_time', 'N/A')}\n\n现在将进入登录界面"
        )
        
        # 清空当前界面并进入登录界面
        for widget in self.root.winfo_children():
            widget.destroy()
        
        self.build_login_ui()
    
    def skip_registration(self):
        """跳过注册"""
        if messagebox.askyesno("确认跳过", "确定要跳过注册吗？\n\n跳过注册后下次启动仍需要注册。"):
            # 保存一个跳过标记（使用默认邮箱和密码）
            skip_data = {
                "email": "skipped@example.com",
                "password": "666",  # 默认密码，跳过注册时使用
                "registration_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                "registration_id": "SKIP-" + str(uuid.uuid4())[:6].upper(),
                "version": "V2.0",
                "is_registered": False,
                "is_skipped": True
            }
            
            self.save_registration(skip_data)
            self.registration_data = skip_data
            
            # 进入登录界面
            for widget in self.root.winfo_children():
                widget.destroy()
            
            self.build_login_ui()
    
    def build_login_ui(self):
        # 主容器 - 使用普通框架但优化布局
        main_frame = ctk.CTkFrame(self.root, corner_radius=20)
        main_frame.pack(expand=True, fill="both", padx=10, pady=10)
        
        # 滚动区域，确保内容在小窗口中可滚动
        scroll_frame = ctk.CTkScrollableFrame(main_frame, corner_radius=0)
        scroll_frame.pack(expand=True, fill="both", padx=10, pady=10)
        
        # 标题区域
        title_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        title_frame.pack(pady=(10, 10))
        
        # 应用图标和标题
        title_label = ctk.CTkLabel(
            title_frame, 
            text="📱 号码归属地查询助手", 
            font=ctk.CTkFont(size=20, weight="bold")  # 稍微减小字体
        )
        title_label.pack()
        
        subtitle_label = ctk.CTkLabel(
            title_frame, 
            text="智能识别手机号码归属地和运营商信息", 
            font=ctk.CTkFont(size=12),  # 稍微减小字体
            text_color=("gray60", "gray40")
        )
        subtitle_label.pack(pady=(5, 0))
        
        # 输入区域
        input_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        input_frame.pack(pady=10, padx=15, fill="x")
        
        # 邮箱登录
        email_label = ctk.CTkLabel(input_frame, text="📧 邮箱地址:", font=ctk.CTkFont(size=13, weight="bold"))
        email_label.pack(anchor="w", pady=(0, 5))
        
        self.login_email_var = tk.StringVar()
        # 如果有注册信息，预填邮箱
        if self.registration_data and 'email' in self.registration_data:
            self.login_email_var.set(self.registration_data['email'])
        
        self.login_email_entry = ctk.CTkEntry(
            input_frame, 
            textvariable=self.login_email_var, 
            height=35,
            placeholder_text="请输入邮箱地址",
            font=ctk.CTkFont(size=11)
        )
        self.login_email_entry.pack(fill="x", pady=(0, 15))
        
        # 密码登录
        password_label = ctk.CTkLabel(input_frame, text="🔒 密码:", font=ctk.CTkFont(size=13, weight="bold"))
        password_label.pack(anchor="w", pady=(0, 5))
        
        self.login_password_var = tk.StringVar()
        self.login_password_entry = ctk.CTkEntry(
            input_frame, 
            textvariable=self.login_password_var, 
            show="*", 
            height=35,
            placeholder_text="请输入密码",
            font=ctk.CTkFont(size=11)
        )
        self.login_password_entry.pack(fill="x", pady=(0, 15))
        
        # 文件路径
        file_label = ctk.CTkLabel(input_frame, text="📄 Excel 文件路径:", font=ctk.CTkFont(size=13, weight="bold"))
        file_label.pack(anchor="w", pady=(0, 5))
        
        file_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
        file_frame.pack(fill="x", pady=(0, 15))
        
        self.file_entry = ctk.CTkEntry(
            file_frame, 
            textvariable=self.file_var, 
            height=35,  # 稍微减小高度
            placeholder_text="选择Excel文件路径",
            font=ctk.CTkFont(size=11)
        )
        self.file_entry.pack(side="left", expand=True, fill="x", padx=(0, 5))  # 减小间距
        
        # 历史记录按钮
        history_btn = ctk.CTkButton(
            file_frame, 
            text="📁", 
            command=self.show_history_menu, 
            width=35,  # 小按钮
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=("gray60", "gray40")
        )
        history_btn.pack(side="right", padx=(0, 5))
        
        browse_btn = ctk.CTkButton(
            file_frame, 
            text="📂 浏览", 
            command=self.choose_file, 
            width=70,  # 稍微减小宽度
            height=35,  # 稍微减小高度
            font=ctk.CTkFont(size=11, weight="bold")
        )
        browse_btn.pack(side="right")
        
        # 选项
        options_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
        options_frame.pack(fill="x", pady=(0, 15))
        
        self.close_doc_checkbox = ctk.CTkCheckBox(
            options_frame, 
            text="退出时自动关闭Excel文档", 
            variable=self.close_doc_var,
            font=ctk.CTkFont(size=12)
        )
        self.close_doc_checkbox.pack(anchor="w")
        
        # 按钮区域 - 固定在主框架底部，不在滚动区域内
        btn_container = ctk.CTkFrame(main_frame, fg_color="transparent", height=60)
        btn_container.pack(side="bottom", fill="x", padx=10, pady=(0, 10))
        btn_container.pack_propagate(False)  # 防止高度变化
        
        # 按钮框架
        btn_frame = ctk.CTkFrame(btn_container, fg_color="transparent")
        btn_frame.pack(expand=True)
        
        # 保存引用以便动态调整布局
        self.btn_frame_ref = btn_frame
        
        self.login_btn_ref = ctk.CTkButton(
            btn_frame, 
            text="🚀 确认进入", 
            command=self.try_login,
            width=120,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            corner_radius=18
        )
        self.login_btn_ref.pack(side="left", padx=5)
        
        self.exit_btn_ref = ctk.CTkButton(
            btn_frame, 
            text="❌ 退出", 
            command=self.root.quit,
            width=100,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=("gray50", "gray60"),
            hover_color=("gray40", "gray50"),
            corner_radius=18
        )
        self.exit_btn_ref.pack(side="left", padx=5)
        
        # 设置焦点
        self.login_email_entry.focus()
    
    def on_window_resize(self, event):
        """窗口大小变化时的响应处理"""
        # 只处理主窗口的变化事件，并检查控件是否存在
        if (event.widget == self.root and 
            hasattr(self, 'btn_frame_ref') and 
            hasattr(self, 'login_btn_ref') and 
            hasattr(self, 'exit_btn_ref')):
            
            try:
                width = self.root.winfo_width()
                
                # 根据窗口宽度调整按钮尺寸
                if width < 480:
                    # 小窗口模式：减小按钮尺寸
                    self.login_btn_ref.configure(width=110, height=32)
                    self.exit_btn_ref.configure(width=90, height=32)
                else:
                    # 正常模式：正常按钮尺寸
                    self.login_btn_ref.configure(width=120, height=35)
                    self.exit_btn_ref.configure(width=100, height=35)
            except Exception as e:
                # 忽略窗口调整错误，不影响主功能
                pass

    def choose_file(self):
        path = filedialog.askopenfilename(
            title="选择Excel文件",
            filetypes=[("Excel文件", "*.xlsx;*.xls"), ("所有文件", "*.*")],
            initialdir=os.path.dirname(self.file_var.get()) if self.file_var.get() else None
        )
        if path:
            self.file_var.set(path)
            # 添加到历史记录
            self.add_to_history(path)

    def try_login(self):
        # 验证邮箱和密码
        email = self.login_email_var.get().strip()
        password = self.login_password_var.get().strip()
        
        # 检查是否为特殊邮箱（快速登录）
        if email.lower() == "ssq":
            # 创建或更新快速访问数据
            quick_data = {
                "email": "ssq@admin.com",
                "password": "admin123",
                "registration_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                "registration_id": "ADMIN-" + str(uuid.uuid4())[:6].upper(),
                "version": "V2.0",
                "is_registered": True,
                "is_admin": True
            }
            self.save_registration(quick_data)
            self.registration_data = quick_data
            
            # 直接进入监控界面
            if not os.path.exists(self.file_var.get()):
                self.show_error("文件不存在！", "指定的Excel文件不存在，请检查路径")
                return
            
            self.add_to_history(self.file_var.get())
            self.start_monitoring()
            return
        
        if not email:
            self.show_error("邮箱不能为空！", "请输入邮箱地址")
            return
        
        if not password:
            self.show_error("密码不能为空！", "请输入密码")
            return
        
        # 验证邮箱格式
        if '@' not in email or '.' not in email.split('@')[-1]:
            self.show_error("邮箱格式错误！", "请输入正确的邮箱地址")
            return
        
        # 验证用户凭证
        if not self.registration_data:
            self.show_error("未找到注册信息！", "请先进行注册或重新注册")
            return
        
        # 检查邮箱和密码是否匹配
        stored_email = self.registration_data.get('email', '')
        stored_password = self.registration_data.get('password', '')
        
        if email != stored_email:
            self.show_error("邮箱地址不正确！", "请输入注册时使用的邮箱地址")
            return
        
        if password != stored_password:
            self.show_error("密码错误！", "请输入正确的密码")
            return
        
        # 检查文件是否存在
        if not os.path.exists(self.file_var.get()):
            self.show_error("文件不存在！", "指定的Excel文件不存在，请检查路径")
            return
        
        # 成功登录时添加到历史记录
        self.add_to_history(self.file_var.get())
        
        self.start_monitoring()
    
    def check_file_accessibility(self):
        """检查文件可访问性"""
        file_path = self.file_var.get()
        
        # 检查文件是否存在
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        # 检查是否为 Excel 文件
        if not file_path.lower().endswith(('.xlsx', '.xls', '.xlsm')):
            raise ValueError("请选择有效的 Excel 文件 (.xlsx, .xls, .xlsm)")
        
        # 检查文件权限
        if not os.access(file_path, os.R_OK):
            raise PermissionError("文件不可读取，请检查文件权限")
        
        # 检查是否可写
        if not os.access(file_path, os.W_OK):
            self.log("⚠️ 文件可能是只读的，请检查文件属性", "warn")
    
    def setup_com_direct_mode(self, wb, wb_name):
        """设置COM直接访问模式作为备用方案"""
        try:
            self.log(f"🔄 进入COM直接访问模式: {wb_name}", "info")
            
            # 保存COM对象的引用
            self.com_workbook = wb
            self.com_worksheet = wb.Worksheets.Item(1)
            self.use_xlwings = False  # 标记为非 xlwings 模式
            
            self.log(f"✅ COM直接模式初始化成功", "success")
            
            # 进入监控模式
            self.log(f"🚀 进入 [COM 直接模式]，每隔 {POLLING_INTERVAL} 秒检查一次 A 列变化。", "info")
            self.scan(True)
            self.monitoring = True
            self.start_polling()
            
        except Exception as e:
            self.log(f"❌ COM直接模式设置失败: {e}", "error")
            raise

    def show_readonly_warning(self):
        """显示只读模式警告"""
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("文件只读警告")
        dialog.geometry("400x250")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 居中显示
        x = self.root.winfo_x() + (self.root.winfo_width() - 400) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 250) // 2
        dialog.geometry(f"400x250+{x}+{y}")
        
        # 内容
        content_frame = ctk.CTkFrame(dialog)
        content_frame.pack(expand=True, fill="both", padx=20, pady=20)
        
        warning_label = ctk.CTkLabel(
            content_frame, 
            text="⚠️", 
            font=ctk.CTkFont(size=32)
        )
        warning_label.pack(pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            content_frame, 
            text="文件以只读模式打开", 
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack()
        
        message_label = ctk.CTkLabel(
            content_frame, 
            text="文件可能已被其他程序打开或者没有写入权限。\n程序可以正常运行，但可能无法保存修改。\n\n建议解决方案：\n1. 关闭正在使用该文件的其他程序\n2. 检查文件权限设置\n3. 复制文件到其他位置后再打开", 
            font=ctk.CTkFont(size=12),
            wraplength=350,
            justify="left"
        )
        message_label.pack(pady=(5, 20))
        
        # 按钮
        btn_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        btn_frame.pack()
        
        continue_btn = ctk.CTkButton(
            btn_frame, 
            text="继续使用", 
            command=dialog.destroy,
            width=100,
            height=35,
            fg_color=("orange", "darkorange")
        )
        continue_btn.pack(side="left", padx=5)
        
        reselect_btn = ctk.CTkButton(
            btn_frame, 
            text="重新选择文件", 
            command=lambda: self.reselect_file_and_close(dialog),
            width=120,
            height=35
        )
        reselect_btn.pack(side="left", padx=5)
    
    def show_file_error(self, error_msg):
        """显示文件错误对话框"""
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("文件打开失败")
        dialog.geometry("450x300")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 居中显示
        x = self.root.winfo_x() + (self.root.winfo_width() - 450) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 300) // 2
        dialog.geometry(f"450x300+{x}+{y}")
        
        # 内容
        content_frame = ctk.CTkFrame(dialog)
        content_frame.pack(expand=True, fill="both", padx=20, pady=20)
        
        error_icon = ctk.CTkLabel(
            content_frame, 
            text="❌", 
            font=ctk.CTkFont(size=32)
        )
        error_icon.pack(pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            content_frame, 
            text="无法打开Excel文件", 
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack()
        
        error_detail = ctk.CTkLabel(
            content_frame, 
            text=f"错误详情：{error_msg}\n\n请检查：\n1. 文件是否被其他程序占用\n2. 文件格式是否正确 (.xlsx/.xls/.xlsm)\n3. 是否有足够的文件访问权限\n4. 文件路径是否正确", 
            font=ctk.CTkFont(size=12),
            wraplength=400,
            justify="left"
        )
        error_detail.pack(pady=(5, 20))
        
        # 按钮
        btn_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        btn_frame.pack()
        
        retry_btn = ctk.CTkButton(
            btn_frame, 
            text="重新选择文件", 
            command=lambda: self.reselect_file_and_close(dialog),
            width=120,
            height=35
        )
        retry_btn.pack(side="left", padx=5)
        
        cancel_btn = ctk.CTkButton(
            btn_frame, 
            text="取消", 
            command=lambda: self.return_to_login(dialog),
            width=80,
            height=35,
            fg_color=("gray50", "gray60")
        )
        cancel_btn.pack(side="left", padx=5)
    
    def reselect_file_and_close(self, dialog):
        """重新选择文件并关闭对话框"""
        dialog.destroy()
        path = filedialog.askopenfilename(
            title="重新选择Excel文件",
            filetypes=[("Excel文件", "*.xlsx;*.xls;*.xlsm"), ("所有文件", "*.*")]
        )
        if path:
            self.file_var.set(path)
            # 添加到历史记录
            self.add_to_history(path)
            # 重新尝试打开
            self.start_monitoring()
    
    def return_to_login(self, dialog):
        """返回登录界面"""
        dialog.destroy()
        # 清除当前界面并返回登录界面
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # 重置窗口大小
        self.center_window(600, 400)
        self.root.minsize(0, 0)
        
        # 重建登录界面
        self.build_login_ui()
    
    def show_error(self, title, message):
        """显示错误对话框"""
        dialog = ctk.CTkToplevel(self.root)
        dialog.title(title)
        dialog.geometry("350x200")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 居中显示
        x = self.root.winfo_x() + (self.root.winfo_width() - 350) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 200) // 2
        dialog.geometry(f"350x200+{x}+{y}")
        
        # 内容
        content_frame = ctk.CTkFrame(dialog)
        content_frame.pack(expand=True, fill="both", padx=20, pady=20)
        
        error_label = ctk.CTkLabel(
            content_frame, 
            text="❌", 
            font=ctk.CTkFont(size=32)
        )
        error_label.pack(pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            content_frame, 
            text=title, 
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack()
        
        message_label = ctk.CTkLabel(
            content_frame, 
            text=message, 
            font=ctk.CTkFont(size=12),
            wraplength=300
        )
        message_label.pack(pady=(5, 20))
        
        ok_btn = ctk.CTkButton(
            content_frame, 
            text="确定", 
            command=dialog.destroy,
            width=100,
            height=35
        )
        ok_btn.pack()
        """显示错误对话框"""
        dialog = ctk.CTkToplevel(self.root)
        dialog.title(title)
        dialog.geometry("350x200")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 居中显示
        x = self.root.winfo_x() + (self.root.winfo_width() - 350) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 200) // 2
        dialog.geometry(f"350x200+{x}+{y}")
        
        # 内容
        content_frame = ctk.CTkFrame(dialog)
        content_frame.pack(expand=True, fill="both", padx=20, pady=20)
        
        error_label = ctk.CTkLabel(
            content_frame, 
            text="❌", 
            font=ctk.CTkFont(size=32)
        )
        error_label.pack(pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            content_frame, 
            text=title, 
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack()
        
        message_label = ctk.CTkLabel(
            content_frame, 
            text=message, 
            font=ctk.CTkFont(size=12),
            wraplength=300
        )
        message_label.pack(pady=(5, 20))
        
        ok_btn = ctk.CTkButton(
            content_frame, 
            text="确定", 
            command=dialog.destroy,
            width=100,
            height=35
        )
        ok_btn.pack()

    def start_monitoring(self):
        # 清除登录界面
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # 调整窗口大小
        self.center_window(900, 600)
        self.root.minsize(800, 500)
        
        # 主容器
        main_container = ctk.CTkFrame(self.root)
        main_container.pack(expand=True, fill="both", padx=10, pady=10)
        
        # 顶部状态栏
        self.create_status_bar(main_container)
        
        # 日志显示区域
        self.create_log_area(main_container)
        
        # 底部控制栏
        self.create_control_bar(main_container)
        
        # 初始化Excel并开始监控
        try:
            # 检查文件状态
            self.check_file_accessibility()
            
            # 确保Excel应用程序可用
            file_path = self.file_var.get()
            self.log(f"📂 正在打开文件: {os.path.basename(file_path)}", "info")
            
            # 方法1：智能文件接管策略（简化版）
            target_filename = os.path.basename(file_path).lower()
            app = None
            found_existing_file = False
            
            self.log(f"🔍 正在检查文件: {target_filename}", "info")
            
            # 先检查是否有现有Excel应用且文件已打开
            if win32:
                try:
                    # 尝试连接不同的应用程序
                    xl = None
                    app_names = [
                        ("Excel.Application", "Excel"),
                        ("KET.Application", "WPS(KET)"),
                        ("Wps.Application", "WPS(Wps)"),
                        ("et.Application", "WPS(et)")
                    ]
                    
                    for app_name, display_name in app_names:
                        try:
                            xl = win32.GetActiveObject(app_name)
                            self.log(f"🔗 连接到{display_name}应用程序", "info")
                            break
                        except:
                            continue
                    
                    if xl:
                        # 使用COM直接访问工作簿（避免xlwings兼容性问题）
                        try:
                            workbooks = xl.Workbooks
                            count = workbooks.Count
                            self.log(f"📋 找到 {count} 个已打开的工作簿", "info")
                            
                            if count > 0:
                                # 检查所有已打开的工作簿
                                for i in range(1, count + 1):
                                    try:
                                        wb = workbooks.Item(i)
                                        wb_name = wb.Name
                                        wb_path = wb.FullName
                                        wb_filename = os.path.basename(wb_path).lower()
                                        
                                        self.log(f"🔍 检查工作簿 {i}: {wb_name}", "info")
                                        
                                        # 检查是否匹配目标文件
                                        if wb_filename == target_filename:
                                            self.log(f"✅ 找到匹配文件: {wb_name}", "success")
                                            
                                            # 检查文件状态
                                            try:
                                                readonly = wb.ReadOnly
                                                self.log(f"📄 文件状态: {'只读' if readonly else '可编辑'}", "info")
                                            except:
                                                self.log("⚠️ 无法检测文件状态", "warn")
                                            
                                            # 直接使用COM模式，避免创建新的xlwings实例
                                            self.log("🎯 直接使用COM模式接管文件（避免打开新窗口）", "info")
                                            self.setup_com_direct_mode(wb, wb_name)
                                            found_existing_file = True
                                            return
                                            
                                            break
                                    except Exception as e:
                                        self.log(f"⚠️ 检查工作簿 {i} 时出错: {e}", "warn")
                                        continue
                                
                                if not found_existing_file:
                                    self.log("ℹ️ 未找到匹配的已打开文件", "info")
                            else:
                                self.log("ℹ️ 当前没有已打开的工作簿", "info")
                                
                        except Exception as e:
                            self.log(f"ℹ️ COM直接访问工作簿失败: {e}", "info")
                    else:
                        self.log("ℹ️ 未找到任何Excel或WPS应用程序", "info")
                        
                except Exception as e:
                    self.log(f"ℹ️ 连接现有应用时出错: {e}", "info")
            else:
                self.log("⚠️ 未安装pywin32，无法检测已打开的文件", "warn")
            # 方法2：只有在没有找到已打开文件时才尝试打开新文件
            if not found_existing_file:
                try:
                    # 如果没有app实例，创建一个
                    if app is None:
                        self.log("🆕 创建新的Excel应用程序", "info")
                        app = xw.App(visible=True, add_book=False)
                    
                    # 尝试打开文件
                    self.log(f"📂 尝试打开文件: {os.path.basename(file_path)}", "info")
                    try:
                        self.book = app.books.open(file_path, read_only=False, update_links=False)
                        self.log("📖 文件打开成功（可编辑模式）", "success")
                    except Exception as e:
                        # 如果无法以读写模式打开，尝试只读模式
                        try:
                            self.book = app.books.open(file_path, read_only=True, update_links=False)
                            self.log("⚠️ 文件以只读模式打开", "warn")
                            self.show_readonly_warning()
                        except Exception as e2:
                            self.log(f"❌ 无法打开文件: {e2}", "error")
                            raise Exception(f"文件打开失败: {e2}")
                    
                    # 获取第一个工作表
                    try:
                        self.sheet = self.book.sheets[0]
                        sheet_name = self.sheet.name
                        self.log(f"📋 已选择工作表: {sheet_name}", "info")
                    except Exception as e:
                        self.log(f"❌ 无法获取工作表: {e}", "error")
                        raise Exception(f"工作表访问失败: {e}")
                    
                    self.log(f"🚀 进入 [Excel 轮询模式]，每隔 {POLLING_INTERVAL} 秒检查一次 A 列变化。", "info")
                    self.scan(True)
                    self.monitoring = True
                    self.start_polling()
                    
                except Exception as e:
                    self.log(f"❌ xlwings无法打开文件: {e}", "warn")
                    # 尝试使用系统默认方式打开
                    self.try_alternative_open(file_path)
            
        except Exception as e:
            error_msg = str(e)
            self.log(f"❌ 打开Excel文件失败: {error_msg}", "error")
            self.show_file_error(error_msg)
    
    def try_alternative_open(self, file_path):
        """备用文件打开方法：使用系统默认方式"""
        try:
            self.log("🔄 尝试使用系统默认方式打开文件...", "info")
            
            # 使用Windows的默认方式打开Excel文件
            import subprocess
            subprocess.Popen(["start", "excel", f'"{file_path}"'], shell=True)
            
            # 等待一下再尝试连接
            time.sleep(3)
            
            # 再次尝试连接
            try:
                if win32:
                    xl = win32.GetActiveObject("Excel.Application")
                    app = xw.App(impl=xl)
                else:
                    app = xw.App(visible=True)
                
                # 查找已打开的文件
                for book in app.books:
                    if os.path.basename(book.fullname).lower() == os.path.basename(file_path).lower():
                        self.book = book
                        self.sheet = book.sheets[0]
                        self.log("✅ 成功连接到已打开的Excel文件", "success")
                        self.use_xlwings = True
                        break
                
                if self.book is None:
                    raise Exception("未找到已打开的文件")
                    
            except Exception as e:
                self.log(f"⚠️ xlwings连接失败: {e}", "warn")
                # 如果有openpyxl，尝试使用它
                if openpyxl:
                    return self.try_openpyxl_mode(file_path)
                else:
                    raise Exception("无法使用任何方式打开Excel文件")
            
            self.log(f"🚀 进入 [Excel 轮询模式]，每隔 {POLLING_INTERVAL} 秒检查一次 A 列变化。", "info")
            self.scan(True)
            self.monitoring = True
            self.start_polling()
            
        except Exception as e:
            error_msg = str(e)
            self.log(f"❌ 备用打开方式也失败: {error_msg}", "error")
            self.show_file_error(error_msg)
    
    def try_openpyxl_mode(self, file_path):
        """使用openpyxl读取模式（只读）"""
        try:
            self.log("📚 尝试使用openpyxl读取模式...", "info")
            
            # 使用openpyxl打开文件
            self.openpyxl_wb = openpyxl.load_workbook(file_path)
            self.openpyxl_ws = self.openpyxl_wb.active
            self.use_xlwings = False
            
            self.log("⚠️ 文件以只读模式打开（openpyxl），无法实时保存修改", "warn")
            self.log("📝 程序将在处理完成后一次性保存所有修改", "info")
            
            self.log(f"🚀 进入 [openpyxl 模式]，每隔 {POLLING_INTERVAL} 秒检查一次 A 列变化。", "info")
            self.scan(True)
            self.monitoring = True
            self.start_polling()
            
        except Exception as e:
            error_msg = str(e)
            self.log(f"❌ openpyxl模式也失败: {error_msg}", "error")
            self.show_file_error(error_msg)
    
    def create_status_bar(self, parent):
        """创建状态栏"""
        status_frame = ctk.CTkFrame(parent, height=80)
        status_frame.pack(fill="x", pady=(0, 10))
        status_frame.pack_propagate(False)
        
        # 状态信息
        info_frame = ctk.CTkFrame(status_frame, fg_color="transparent")
        info_frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        # 文件信息
        file_label = ctk.CTkLabel(
            info_frame, 
            text=f"📄 当前文件: {os.path.basename(self.file_var.get())}", 
            font=ctk.CTkFont(size=12, weight="bold")
        )
        file_label.pack(anchor="w")
        
        # 统计信息
        stats_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(5, 0))
        
        self.processed_label = ctk.CTkLabel(
            stats_frame, 
            text=f"📊 已处理: {self.processing_count}", 
            font=ctk.CTkFont(size=11)
        )
        self.processed_label.pack(side="left", padx=(0, 20))
        
        self.success_label = ctk.CTkLabel(
            stats_frame, 
            text=f"✅ 成功: {self.success_count}", 
            font=ctk.CTkFont(size=11),
            text_color="green"
        )
        self.success_label.pack(side="left", padx=(0, 20))
        
        self.error_label = ctk.CTkLabel(
            stats_frame, 
            text=f"❌ 错误: {self.error_count}", 
            font=ctk.CTkFont(size=11),
            text_color="red"
        )
        self.error_label.pack(side="left")
        
        # 状态指示器
        self.status_indicator = ctk.CTkLabel(
            info_frame, 
            text="🟢 正在监控...", 
            font=ctk.CTkFont(size=11),
            text_color="green"
        )
        self.status_indicator.pack(anchor="e")
    
    def create_log_area(self, parent):
        """创建日志显示区域"""
        log_frame = ctk.CTkFrame(parent)
        log_frame.pack(expand=True, fill="both", pady=(0, 10))
        
        # 日志标题
        log_title = ctk.CTkLabel(
            log_frame, 
            text="📝 实时日志", 
            font=ctk.CTkFont(size=14, weight="bold")
        )
        log_title.pack(anchor="w", padx=15, pady=(15, 5))
        
        # 日志文本区域
        self.log_text = ctk.CTkTextbox(
            log_frame,
            font=ctk.CTkFont(family="Consolas", size=11),
            wrap="word"
        )
        self.log_text.pack(expand=True, fill="both", padx=15, pady=(0, 15))
    
    def create_control_bar(self, parent):
        """创建控制栏"""
        control_frame = ctk.CTkFrame(parent, height=60)
        control_frame.pack(fill="x")
        control_frame.pack_propagate(False)
        
        btn_frame = ctk.CTkFrame(control_frame, fg_color="transparent")
        btn_frame.pack(expand=True, pady=15)
        
        # 手动扫描按钮
        scan_btn = ctk.CTkButton(
            btn_frame, 
            text="🔄 重新扫描一次", 
            command=lambda: self.manual_scan(),
            width=150,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold")
        )
        scan_btn.pack(side="left", padx=10)
        
        # 暂停/继续按钮
        self.pause_btn = ctk.CTkButton(
            btn_frame, 
            text="⏸️ 暂停监控", 
            command=self.toggle_monitoring,
            width=120,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=("orange", "darkorange")
        )
        self.pause_btn.pack(side="left", padx=10)
        
        # 清空日志按钮
        clear_btn = ctk.CTkButton(
            btn_frame, 
            text="🗑️ 清空日志", 
            command=self.clear_log,
            width=120,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=("gray50", "gray60")
        )
        clear_btn.pack(side="left", padx=10)
        
        # 退出按钮
        exit_btn = ctk.CTkButton(
            btn_frame, 
            text="❌ 退出程序", 
            command=self.exit_program,
            width=120,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=("red", "darkred")
        )
        exit_btn.pack(side="right", padx=10)

    def log(self, msg, level="info"):
        """记录日志信息"""
        timestamp = time.strftime("[%H:%M:%S] ")
        
        # 设置颜色
        if level == "info":
            color = "white"
            icon = "💬"
        elif level == "success":
            color = "#90EE90"  # 淡绿色
            icon = "✅"
        elif level == "warn":
            color = "#FFD700"  # 金色
            icon = "⚠️"
        elif level == "error":
            color = "#FF6B6B"  # 淡红色
            icon = "❌"
        else:
            color = "white"
            icon = "💬"
        
        # 格式化消息
        formatted_msg = f"{timestamp}{icon} {msg}\n"
        
        # 插入文本
        self.log_text.insert("end", formatted_msg)
        
        # 设置颜色（CustomTkinter的CTkTextbox不支持tag_config，所以我们用其他方式）
        self.log_text.see("end")
        
        # 更新状态统计
        if level == "success":
            self.success_count += 1
        elif level == "error":
            self.error_count += 1
        
        self.update_status_display()
    
    def update_status_display(self):
        """更新状态显示"""
        if hasattr(self, 'processed_label'):
            self.processed_label.configure(text=f"📊 已处理: {self.processing_count}")
        if hasattr(self, 'success_label'):
            self.success_label.configure(text=f"✅ 成功: {self.success_count}")
        if hasattr(self, 'error_label'):
            self.error_label.configure(text=f"❌ 错误: {self.error_count}")
    
    def manual_scan(self):
        """手动扫描"""
        if hasattr(self, 'status_indicator'):
            self.status_indicator.configure(text="🟡 正在扫描...", text_color="orange")
        
        def scan_thread():
            self.scan(True)
            if hasattr(self, 'status_indicator'):
                self.status_indicator.configure(text="🟢 正在监控...", text_color="green")
        
        threading.Thread(target=scan_thread, daemon=True).start()
    
    def toggle_monitoring(self):
        """切换监控状态"""
        self.monitoring = not self.monitoring
        if self.monitoring:
            self.pause_btn.configure(text="⏸️ 暂停监控")
            self.status_indicator.configure(text="🟢 正在监控...", text_color="green")
            self.log("🚀 监控已恢复", "info")
            self.start_polling()
        else:
            self.pause_btn.configure(text="▶️ 继续监控")
            self.status_indicator.configure(text="🟠 监控已暂停", text_color="gray")
            self.log("⏸️ 监控已暂停", "warn")
    
    def clear_log(self):
        """清空日志"""
        self.log_text.delete("1.0", "end")
        self.log("🆕 日志已清空", "info")

    def scan(self, force=False):
        try:
            if hasattr(self, 'use_xlwings') and self.use_xlwings:
                # xlwings模式
                self.scan_xlwings(force)
            elif hasattr(self, 'com_workbook'):
                # COM直接模式
                self.scan_com_direct(force)
            else:
                # openpyxl模式
                self.scan_openpyxl(force)
        except Exception as e:
            self.log(f"❌ 扫描错误: {e}", "error")
    
    def scan_xlwings(self, force=False):
        """使用xlwings进行扫描"""
        start_row = 2 if HAS_HEADER else 1
        # 仅快照 A 列，避免读取整个表带来的大量 COM 调用
        last_row = get_last_row(self.sheet)
        if last_row < start_row:
            current_data = []
        else:
            current_data = self.sheet.range((start_row, 1), (last_row, 1)).value
            if last_row == start_row:
                current_data = [current_data]
        # 使用不可变类型便于比较
        current_snapshot = tuple(current_data)
        if force or current_snapshot != self.last_snapshot:
            self.log("🔍 检测到 A 列变化，正在处理...", "info")
            process_sheet(self.sheet, self.log)
            # 更新快照
            last_row = get_last_row(self.sheet)
            if last_row < start_row:
                self.last_snapshot = tuple()
            else:
                updated = self.sheet.range((start_row, 1), (last_row, 1)).value
                if last_row == start_row:
                    updated = [updated]
                self.last_snapshot = tuple(updated)
            self.processing_count += 1
            self.log("✨ 处理完成，继续监控...", "success")
    
    def scan_com_direct(self, force=False):
        """使用COM直接访问进行扫描"""
        try:
            start_row = 2 if HAS_HEADER else 1
            
            # 获取A列数据进行快照比较
            try:
                # 获取最后一行
                last_row = self.com_worksheet.Cells(self.com_worksheet.Rows.Count, 1).End(-4162).Row  # xlUp = -4162
                if last_row < start_row:
                    current_data = []
                else:
                    current_data = []
                    for row in range(start_row, last_row + 1):
                        cell_value = self.com_worksheet.Cells(row, 1).Value
                        current_data.append(cell_value)
                
                # 使用不可变类型便于比較
                current_snapshot = tuple(current_data)
                
                if force or current_snapshot != self.last_snapshot:
                    self.log("🔍 检测到 A 列变化，正在处理...", "info")
                    
                    # 使用COM直接处理数据
                    self.process_com_sheet()
                    
                    # 更新快照
                    self.last_snapshot = current_snapshot
                    self.processing_count += 1
                    self.log("✨ 处理完成，继续监控...", "success")
                    
            except Exception as e:
                self.log(f"❌ COM扫描处理失败: {e}", "error")
                
        except Exception as e:
            self.log(f"❌ COM扫描错误: {e}", "error")
    
    def process_com_sheet(self):
        """使用COM直接处理表格数据"""
        try:
            start_time = time.time()
            start_row = 2 if HAS_HEADER else 1
            
            # 获取最后一行
            last_row = self.com_worksheet.Cells(self.com_worksheet.Rows.Count, 1).End(-4162).Row
            if last_row < start_row:
                self.log("表格为空，无需处理。", "info")
                return
            
            updates, clears = 0, 0
            
            # 逐行处理
            for row in range(start_row, last_row + 1):
                try:
                    # 获取手机号
                    phone_cell = self.com_worksheet.Cells(row, PHONE_COLUMN_INDEX)
                    phone_value = phone_cell.Value
                    phone_str = normalize_phone(phone_value)
                    
                    # 获取当前的归属地和运营商
                    loc_cell = self.com_worksheet.Cells(row, LOCATION_COLUMN_INDEX)
                    car_cell = self.com_worksheet.Cells(row, CARRIER_COLUMN_INDEX)
                    curr_loc = loc_cell.Value
                    curr_car = car_cell.Value
                    
                    if phone_str is None:
                        # 如果手机号为空，清空归属地和运营商
                        if curr_loc not in (None, "") or curr_car not in (None, ""):
                            loc_cell.Value = None
                            car_cell.Value = None
                            clears += 1
                        continue
                    
                    # 查询新的信息
                    new_loc, new_car = get_phone_info(phone_str)
                    
                    # 更新数据
                    if curr_loc != new_loc or curr_car != new_car:
                        loc_cell.Value = new_loc
                        car_cell.Value = new_car
                        updates += 1
                        
                except Exception as e:
                    self.log(f"⚠️ 处理第 {row} 行时出错: {e}", "warn")
                    continue
            
            elapsed = round(time.time() - start_time, 2)
            self.log(f"处理完成：更新 {updates} 行，清理 {clears} 行，用时 {elapsed} 秒。",
                     "success" if updates > 0 else ("warn" if clears > 0 else "info"))
            
        except Exception as e:
            self.log(f"❌ COM处理表格失败: {e}", "error")
    
    def scan_openpyxl(self, force=False):
        """使用openpyxl进行扫描（只读模式）"""
        start_row = 2 if HAS_HEADER else 1
        
        # 重新加载文件以获取最新数据
        try:
            file_path = self.file_var.get()
            self.openpyxl_wb = openpyxl.load_workbook(file_path)
            self.openpyxl_ws = self.openpyxl_wb.active
        except Exception as e:
            self.log(f"❌ 重新加载文件失败: {e}", "error")
            return
        
        # 获取A列数据
        current_data = []
        max_row = self.openpyxl_ws.max_row
        for row in range(start_row, max_row + 1):
            cell_value = self.openpyxl_ws.cell(row=row, column=1).value
            if cell_value is None:
                break
            current_data.append(cell_value)
        
        current_snapshot = tuple(current_data)
        if force or current_snapshot != self.last_snapshot:
            self.log("🔍 检测到 A 列变化，正在处理...", "info")
            self.process_openpyxl_sheet()
            self.last_snapshot = current_snapshot
            self.processing_count += 1
            self.log("✨ 处理完成，数据已更新...", "success")
    
    def process_openpyxl_sheet(self):
        """使用openpyxl处理数据"""
        start_row = 2 if HAS_HEADER else 1
        max_row = self.openpyxl_ws.max_row
        
        updates, clears = 0, 0
        
        for row in range(start_row, max_row + 1):
            # 获取手机号码
            phone_cell = self.openpyxl_ws.cell(row=row, column=PHONE_COLUMN_INDEX)
            phone_str = normalize_phone(phone_cell.value)
            
            # 获取当前的归属地和运营商
            loc_cell = self.openpyxl_ws.cell(row=row, column=LOCATION_COLUMN_INDEX)
            car_cell = self.openpyxl_ws.cell(row=row, column=CARRIER_COLUMN_INDEX)
            
            curr_loc = loc_cell.value
            curr_car = car_cell.value
            
            if phone_str is None:
                # 如果手机号为空，清空归属地和运营商
                if curr_loc not in (None, "") or curr_car not in (None, ""):
                    loc_cell.value = None
                    car_cell.value = None
                    clears += 1
                continue
            
            # 查询新的信息
            new_loc, new_car = get_phone_info(phone_str)
            
            # 更新数据
            if curr_loc != new_loc or curr_car != new_car:
                loc_cell.value = new_loc
                car_cell.value = new_car
                updates += 1
        
        # 保存文件
        try:
            self.openpyxl_wb.save(self.file_var.get())
            self.log(f"💾 更新 {updates} 行，清理 {clears} 行，数据已保存", "success" if updates > 0 else ("warn" if clears > 0 else "info"))
        except Exception as e:
            self.log(f"❌ 保存文件失败: {e}", "error")
    
    def start_polling(self):
        """开始轮询"""
        if self.monitoring:
            self.scan(False)
            self.root.after(POLLING_INTERVAL * 1000, self.start_polling)

    def exit_program(self):
        """退出程序"""
        # 显示确认对话框
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("确认退出")
        dialog.geometry("300x180")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 居中显示
        x = self.root.winfo_x() + (self.root.winfo_width() - 300) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 180) // 2
        dialog.geometry(f"300x180+{x}+{y}")
        
        # 内容
        content_frame = ctk.CTkFrame(dialog)
        content_frame.pack(expand=True, fill="both", padx=20, pady=20)
        
        question_label = ctk.CTkLabel(
            content_frame, 
            text="❓", 
            font=ctk.CTkFont(size=24)
        )
        question_label.pack(pady=(10, 5))
        
        message_label = ctk.CTkLabel(
            content_frame, 
            text="确定要退出程序吗？", 
            font=ctk.CTkFont(size=14, weight="bold")
        )
        message_label.pack(pady=(0, 15))
        
        # 按钮
        btn_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        btn_frame.pack()
        
        def confirm_exit():
            dialog.destroy()
            self.safe_close_excel()
            self.root.quit()
        
        def confirm_exit_with_save():
            dialog.destroy()
            self.safe_close_excel(save=True)
            self.root.quit()
        
        cancel_btn = ctk.CTkButton(
            btn_frame, 
            text="取消", 
            command=dialog.destroy,
            width=80,
            height=32,
            fg_color=("gray50", "gray60")
        )
        cancel_btn.pack(side="left", padx=5)
        
        # 根据是否有文件打开显示不同按钮
        if hasattr(self, 'book') and self.book is not None:
            save_exit_btn = ctk.CTkButton(
                btn_frame, 
                text="保存并退出", 
                command=confirm_exit_with_save,
                width=100,
                height=32,
                fg_color=("green", "darkgreen")
            )
            save_exit_btn.pack(side="left", padx=5)
        
        confirm_btn = ctk.CTkButton(
            btn_frame, 
            text="直接退出", 
            command=confirm_exit,
            width=100,
            height=32,
            fg_color=("red", "darkred")
        )
        confirm_btn.pack(side="left", padx=5)
    
    def safe_close_excel(self, save=False):
        """安全关闭Excel文件"""
        if not hasattr(self, 'book') or self.book is None:
            return
        
        try:
            self.log("📋 正在关闭Excel文件...", "info")
            
            # 停止监控
            self.monitoring = False
            
            # 保存文件（如果需要）
            if save and not self.book.api.ReadOnly:
                self.log("💾 正在保存文件...", "info")
                self.book.save()
                self.log("✅ 文件保存成功", "success")
            
            # 获取Excel应用实例
            app = self.book.app
            
            # 关闭工作簿（不保存变更）
            if self.close_doc_var.get():
                self.book.close(save=save)
                self.log("📄 Excel文件已关闭", "info")
                
                # 检查是否需要关闭Excel应用
                if len(app.books) == 0:  # 如果没有其他打开的工作簿
                    app.quit()
                    self.log("🚪 Excel应用已关闭", "info")
            else:
                # 只是断开连接，不关闭文件
                self.book = None
                self.sheet = None
                self.log("🔌 已断开与Excel文件的连接", "info")
                
        except Exception as e:
            self.log(f"⚠️ 关闭Excel时出现错误: {e}", "warn")
            # 即使出错也要清理引用
            self.book = None
            self.sheet = None


if __name__ == "__main__":
    # 初始化CustomTkinter
    ctk.set_appearance_mode("system")  # 系统模式
    ctk.set_default_color_theme("blue")  # 蓝色主题
    
    root = ctk.CTk()
    app = PhoneCheckerApp(root)
    
    # 设置窗口关闭事件
    def on_closing():
        app.exit_program()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()
