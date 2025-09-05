#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
号码归属地查询助手 - 智能安装程序
检测Python环境并自动安装所需依赖
"""

import os
import sys
import subprocess
import urllib.request
import tempfile
import shutil
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time

class InstallerGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("📱 号码归属地查询助手 - 安装程序")
        self.root.geometry("600x500")
        self.root.resizable(False, False)
        
        # 居中显示
        self.center_window()
        
        # 创建界面
        self.create_ui()
        
        # 检查状态
        self.python_installed = False
        self.dependencies_installed = False
        
    def center_window(self):
        """窗口居中"""
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() - 600) // 2
        y = (self.root.winfo_screenheight() - 500) // 2
        self.root.geometry(f"600x500+{x}+{y}")
    
    def create_ui(self):
        """创建用户界面"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题
        title_label = tk.Label(
            main_frame, 
            text="📱 号码归属地查询助手",
            font=("Arial", 18, "bold"),
            fg="#2E86C1"
        )
        title_label.pack(pady=(0, 10))
        
        subtitle_label = tk.Label(
            main_frame,
            text="智能安装程序 - 自动检测并安装所需环境",
            font=("Arial", 12),
            fg="#5D6D7E"
        )
        subtitle_label.pack(pady=(0, 30))
        
        # 安装步骤显示
        steps_frame = ttk.LabelFrame(main_frame, text="安装步骤", padding="15")
        steps_frame.pack(fill=tk.X, pady=(0, 20))
        
        # 步骤1: Python检测
        self.step1_frame = self.create_step_frame(steps_frame, "1. Python环境检测")
        
        # 步骤2: 依赖安装
        self.step2_frame = self.create_step_frame(steps_frame, "2. 安装程序依赖")
        
        # 步骤3: 程序部署
        self.step3_frame = self.create_step_frame(steps_frame, "3. 部署应用程序")
        
        # 进度条
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            main_frame, 
            variable=self.progress_var, 
            maximum=100,
            length=500
        )
        self.progress_bar.pack(pady=(0, 20))
        
        # 日志显示
        log_frame = ttk.LabelFrame(main_frame, text="安装日志", padding="10")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # 创建日志文本框和滚动条
        log_container = ttk.Frame(log_frame)
        log_container.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = tk.Text(
            log_container, 
            height=8, 
            font=("Consolas", 10),
            wrap=tk.WORD
        )
        
        scrollbar = ttk.Scrollbar(log_container, orient=tk.VERTICAL, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scrollbar.set)
        
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        self.install_btn = ttk.Button(
            button_frame, 
            text="🚀 开始安装", 
            command=self.start_installation,
            style="Accent.TButton"
        )
        self.install_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.cancel_btn = ttk.Button(
            button_frame, 
            text="❌ 取消", 
            command=self.root.quit
        )
        self.cancel_btn.pack(side=tk.LEFT)
        
        # 状态标签
        self.status_label = tk.Label(
            button_frame,
            text="准备安装...",
            font=("Arial", 10),
            fg="#5D6D7E"
        )
        self.status_label.pack(side=tk.RIGHT)
    
    def create_step_frame(self, parent, step_text):
        """创建步骤框架"""
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, pady=5)
        
        # 状态图标
        icon_label = tk.Label(frame, text="⏳", font=("Arial", 14))
        icon_label.pack(side=tk.LEFT, padx=(0, 10))
        
        # 步骤文本
        text_label = tk.Label(frame, text=step_text, font=("Arial", 11))
        text_label.pack(side=tk.LEFT)
        
        # 保存引用以便更新
        frame.icon_label = icon_label
        frame.text_label = text_label
        
        return frame
    
    def update_step_status(self, step_frame, status, message=None):
        """更新步骤状态"""
        icons = {
            "waiting": "⏳",
            "running": "🔄", 
            "success": "✅",
            "error": "❌"
        }
        
        colors = {
            "waiting": "#95A5A6",
            "running": "#F39C12",
            "success": "#27AE60", 
            "error": "#E74C3C"
        }
        
        step_frame.icon_label.config(text=icons.get(status, "⏳"))
        step_frame.icon_label.config(fg=colors.get(status, "#95A5A6"))
        
        if message:
            step_frame.text_label.config(text=message)
    
    def log(self, message, level="info"):
        """写入日志"""
        timestamp = time.strftime("[%H:%M:%S] ")
        
        icons = {
            "info": "💬",
            "success": "✅", 
            "warning": "⚠️",
            "error": "❌"
        }
        
        icon = icons.get(level, "💬")
        formatted_msg = f"{timestamp}{icon} {message}\n"
        
        self.log_text.insert(tk.END, formatted_msg)
        self.log_text.see(tk.END)
        self.root.update()
    
    def update_progress(self, value):
        """更新进度条"""
        self.progress_var.set(value)
        self.root.update()
    
    def update_status(self, message):
        """更新状态标签"""
        self.status_label.config(text=message)
        self.root.update()
    
    def check_python(self):
        """检查Python环境"""
        self.log("正在检查Python环境...")
        self.update_step_status(self.step1_frame, "running", "1. 检查Python环境...")
        
        try:
            # 检查Python版本
            result = subprocess.run([sys.executable, "--version"], 
                                  capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                version = result.stdout.strip()
                self.log(f"Python环境检测成功: {version}", "success")
                
                # 检查版本是否合适
                version_info = sys.version_info
                if version_info.major >= 3 and version_info.minor >= 7:
                    self.update_step_status(self.step1_frame, "success", 
                                          f"1. Python环境正常 ({version})")
                    self.python_installed = True
                    return True
                else:
                    self.log("Python版本过低，需要Python 3.7+", "warning")
                    self.update_step_status(self.step1_frame, "error", 
                                          "1. Python版本过低（需要3.7+）")
                    return False
            else:
                self.log("Python环境检测失败", "error")
                self.update_step_status(self.step1_frame, "error", "1. 未找到Python环境")
                return False
                
        except Exception as e:
            self.log(f"Python检测出错: {e}", "error")
            self.update_step_status(self.step1_frame, "error", "1. Python检测失败")
            return False
    
    def install_dependencies(self):
        """安装依赖包"""
        if not self.python_installed:
            self.log("Python环境不可用，跳过依赖安装", "warning")
            return False
        
        self.log("开始安装程序依赖...")
        self.update_step_status(self.step2_frame, "running", "2. 正在安装依赖包...")
        
        # 需要安装的包
        packages = [
            "customtkinter",
            "xlwings", 
            "openpyxl",
            "pywin32",
            "phone"
        ]
        
        total_packages = len(packages)
        
        for i, package in enumerate(packages):
            try:
                self.log(f"安装 {package}...")
                self.update_progress(20 + (i + 1) * 15)  # 20-95%
                
                # 执行安装
                result = subprocess.run([
                    sys.executable, "-m", "pip", "install", package, "--upgrade"
                ], capture_output=True, text=True, timeout=120)
                
                if result.returncode == 0:
                    self.log(f"{package} 安装成功", "success")
                else:
                    self.log(f"{package} 安装失败: {result.stderr}", "error")
                    self.update_step_status(self.step2_frame, "error", 
                                          f"2. 依赖安装失败 ({package})")
                    return False
                    
            except subprocess.TimeoutExpired:
                self.log(f"{package} 安装超时", "error")
                self.update_step_status(self.step2_frame, "error", "2. 安装超时")
                return False
            except Exception as e:
                self.log(f"{package} 安装出错: {e}", "error")
                self.update_step_status(self.step2_frame, "error", "2. 安装出错")
                return False
        
        self.update_step_status(self.step2_frame, "success", "2. 依赖包安装完成")
        self.dependencies_installed = True
        return True
    
    def deploy_application(self):
        """部署应用程序"""
        self.log("开始部署应用程序...")
        self.update_step_status(self.step3_frame, "running", "3. 正在部署程序...")
        
        try:
            # 检查主程序文件
            if not os.path.exists("123.py"):
                self.log("未找到主程序文件 123.py", "error")
                self.update_step_status(self.step3_frame, "error", "3. 缺少程序文件")
                return False
            
            # 创建程序目录
            app_dir = os.path.join(os.path.expanduser("~"), "Desktop", "号码归属地查询助手")
            os.makedirs(app_dir, exist_ok=True)
            
            # 复制程序文件
            files_to_copy = [
                "123.py",
                "快速访问功能说明.md",
                "首次注册功能说明.md", 
                "文件历史记录功能说明.md"
            ]
            
            for file_name in files_to_copy:
                if os.path.exists(file_name):
                    shutil.copy2(file_name, app_dir)
                    self.log(f"复制文件: {file_name}")
            
            # 创建启动脚本
            launcher_content = f'''@echo off
cd /d "{app_dir}"
python 123.py
pause
'''
            
            launcher_path = os.path.join(app_dir, "启动程序.bat")
            with open(launcher_path, 'w', encoding='gbk') as f:
                f.write(launcher_content)
            
            self.log(f"程序已部署到: {app_dir}", "success")
            self.update_step_status(self.step3_frame, "success", "3. 程序部署完成")
            
            return True
            
        except Exception as e:
            self.log(f"程序部署失败: {e}", "error")
            self.update_step_status(self.step3_frame, "error", "3. 部署失败")
            return False
    
    def start_installation(self):
        """开始安装过程"""
        self.install_btn.config(state="disabled")
        
        def install_thread():
            try:
                self.update_status("正在安装...")
                self.update_progress(10)
                
                # 步骤1: 检查Python
                if not self.check_python():
                    self.show_python_install_guide()
                    return
                
                self.update_progress(20)
                
                # 步骤2: 安装依赖
                if not self.install_dependencies():
                    return
                
                self.update_progress(95)
                
                # 步骤3: 部署程序
                if not self.deploy_application():
                    return
                
                # 完成
                self.update_progress(100)
                self.update_status("安装完成")
                self.log("🎉 安装完成！程序已就绪。", "success")
                
                # 显示完成对话框
                self.show_completion_dialog()
                
            except Exception as e:
                self.log(f"安装过程出错: {e}", "error")
                self.update_status("安装失败")
            finally:
                self.install_btn.config(state="normal")
        
        # 在新线程中执行安装
        threading.Thread(target=install_thread, daemon=True).start()
    
    def show_python_install_guide(self):
        """显示Python安装指南"""
        guide_window = tk.Toplevel(self.root)
        guide_window.title("Python安装指南")
        guide_window.geometry("500x400")
        guide_window.resizable(False, False)
        guide_window.transient(self.root)
        guide_window.grab_set()
        
        # 居中显示
        x = self.root.winfo_x() + 50
        y = self.root.winfo_y() + 50
        guide_window.geometry(f"500x400+{x}+{y}")
        
        frame = ttk.Frame(guide_window, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        title = tk.Label(frame, text="🐍 Python环境安装", 
                        font=("Arial", 16, "bold"), fg="#2E86C1")
        title.pack(pady=(0, 20))
        
        guide_text = """程序需要Python 3.7或更高版本才能运行。

安装步骤：
1. 访问Python官网: https://www.python.org/downloads/
2. 下载最新版本的Python（推荐3.9+）
3. 运行安装程序
4. ⚠️ 重要：勾选"Add Python to PATH"选项
5. 选择"Install Now"进行安装
6. 安装完成后重启此安装程序

或者，您可以：
• 使用Microsoft Store安装Python
• 使用Anaconda发行版

安装完成后，请重新运行此安装程序。"""
        
        text_widget = tk.Text(frame, height=15, wrap=tk.WORD, font=("Arial", 10))
        text_widget.insert("1.0", guide_text)
        text_widget.config(state="disabled")
        text_widget.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        btn_frame = ttk.Frame(frame)
        btn_frame.pack()
        
        ttk.Button(btn_frame, text="确定", command=guide_window.destroy).pack()
    
    def show_completion_dialog(self):
        """显示安装完成对话框"""
        app_dir = os.path.join(os.path.expanduser("~"), "Desktop", "号码归属地查询助手")
        
        messagebox.showinfo(
            "安装完成",
            f"🎉 安装成功！\n\n程序已安装到:\n{app_dir}\n\n请运行 '启动程序.bat' 来启动应用程序。\n\n感谢使用！"
        )
    
    def run(self):
        """运行安装程序"""
        self.root.mainloop()

def main():
    """主函数"""
    print("启动安装程序...")
    
    try:
        installer = InstallerGUI()
        installer.run()
    except Exception as e:
        print(f"安装程序启动失败: {e}")
        input("按回车键退出...")

if __name__ == "__main__":
    main()