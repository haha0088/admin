# -*-coding:Utf-8 -*-
# Author: 阿尔法
from ttkbootstrap.constants import *
import tkinter as tk, threading
from pymongo import MongoClient
from tkinter import messagebox
from datetime import datetime, timedelta
from threading import Thread
import ttkbootstrap as ttk
import queue, hashlib, base64


class Spider(object):
    def __init__(self):
        self.root = ttk.Window(
            title="阿尔法权限工具",
            themename='solar',
            size=(950, 550),
            position=(500, 200),
            resizable=None,
            alpha=1.0
        )
        # 管理员账密
        self.u = "数据库账号"
        self.p = "数据库密码"
        self.host = "服务器地址"
        # 加载UI界面
        self._init_ui()
        # 数据库登录对象
        self.admin_db = None
        # 链接数据库
        self.parse_client_mongo_db()
        # 创建任务队列----表格数据更新
        self.task_queue = queue.Queue()
        # 创建线程锁-----表格数据更新--线程锁
        self.task_lock = threading.Lock()
        # 每500毫秒监控更新一次
        self.root.after(500, self.process_task_queue)
        # 所有账号状态
        self.disable_type = True
    # UI总函数
    def _init_ui(self):
        """
        :return:
        """
        # 表格、日志
        frame1 = ttk.Frame(self.root, width=400, height=275, padding=0, borderwidth=0, relief='sunken')
        frame1.grid(row=0, column=0, sticky=(N, W, E, S), padx=0, pady=0)
        self.parse_ui_button_treeview_layout(frame1)
        # 管理员功能界面
        iframe2 = ttk.Labelframe(self.root, text="管理员功能界面")
        iframe2.grid(row=0, column=1, sticky=(N, W, E, S), padx=(2, 0), pady=(0, 0))
        self.parse_admin_ui_button_treeview_layout(iframe2)
    # UI布局：iframe布局-管理员功能
    def parse_admin_ui_button_treeview_layout(self, iframe):
        """
        :param iframe:
        :return:
        """
        # 1、管理员登录
        iframe1 = ttk.Labelframe(iframe, text="管理员登录")
        iframe1.grid(row=0, column=0, sticky=(N, W, E, S), padx=(2, 2), pady=(5, 5))
        self.parse_admin_login_layout(iframe1)

        # 2、管理员充值与查询
        iframe2 = ttk.Labelframe(iframe, text="用户充值与查询")
        iframe2.grid(row=1, column=0, sticky=(N, W, E, S), padx=(5, 5), pady=(15, 5))
        self.parse_user_iframe_del_layout(iframe2)

        # 3、用户开户
        iframe3 = ttk.Labelframe(iframe, text="账号开户")
        iframe3.grid(row=2, column=0, sticky=(N, W, E, S), padx=(5, 5), pady=(15, 5))
        self.parse_create_user_layout(iframe3)

        # 4、链接数据库、一键封禁/解封
        frame4 = ttk.Frame(iframe)
        frame4.grid(row=3, column=0, sticky=(N, W, E, S), padx=0, pady=(2,0))
        self.parse_button_db_disable(frame4)
    # UI按钮布局：连接数据库、一键封禁/解封
    def parse_button_db_disable(self, iframe):
        """
        :param iframe:
        :return:
        """
        b1 = ttk.Button(iframe, text='连接数据库', bootstyle=PRIMARY,
                        command=lambda: Thread(target=self.parse_client_mongo_db, daemon=True).start())
        b1.grid(row=0, column=0, pady=(0, 0), padx=(30, 0))

        b1 = ttk.Button(iframe, text='一键封禁/解封', bootstyle=PRIMARY,
                        command=lambda: Thread(target=self.parse_disable_all_user, daemon=True).start())
        b1.grid(row=0, column=1, pady=(0, 0), padx=(20, 0))
    # UI布局：管理员登录
    def parse_admin_login_layout(self, iframe):
        """
        :param iframe:
        :return:
        """
        # 管理员账号
        self.user_number = ttk.StringVar()
        b1 = ttk.Label(iframe, text='管理员账号:')
        b1.grid(row=0, column=0, sticky=ttk.W, padx=0, pady=(5, 0))
        b2 = ttk.Entry(iframe, textvariable=self.user_number, show=None, width=25, bootstyle=DARK)
        b2.grid(row=0, column=1, sticky=ttk.W, padx=(0, 0), pady=(5, 0))
        self.user_number.set(self.u)
        # 管理员密码
        self.user_pwd = ttk.StringVar()
        b1 = ttk.Label(iframe, text='权限密码:')
        b1.grid(row=1, column=0, sticky=ttk.W, padx=0, pady=(5, 0))
        # 缓存账号与登录按钮
        button_iframe = ttk.Frame(iframe, width=400, height=275, padding=0, borderwidth=0, relief='sunken')
        button_iframe.grid(row=1, column=1, sticky=(N, W, E, S), padx=0, pady=(5, 5))

        b2 = ttk.Entry(button_iframe, textvariable=self.user_pwd, show='x', width=15, bootstyle=DARK)
        b2.grid(row=0, column=0, sticky=ttk.W, padx=(0, 0), pady=(0, 0))
        self.user_pwd.set(self.p)

        button2 = ttk.Button(button_iframe, text='登    录', bootstyle=PRIMARY,
                        command=lambda: Thread(target=self.parse_login_read_db_user, daemon=True).start())
        button2.grid(row=0, column=1, pady=(0, 0), padx=(5, 0))
    # UI布局：用户充值与查询容器、删除与封禁容器
    def parse_user_iframe_del_layout(self, iframe):
        """
        :param iframe:
        :return:
        """
        # 容器占位，用户充值与查询
        iframe1 = ttk.Frame(iframe)
        iframe1.grid(row=0, column=0, sticky=(N, W, E, S), padx=(0, 0), pady=(0, 0))
        self.parse_query_user_layout(iframe1)
        # 容器占位，删除与封禁容器
        iframe1 = ttk.Frame(iframe)
        iframe1.grid(row=1, column=0, sticky=(N, W, E, S), padx=(0, 0), pady=(5, 5))
        self.parse_delete_remove_disable(iframe1)
    # UI布局：用户充值与查询
    def parse_query_user_layout(self, iframe):
        """
        :param iframe:
        :return:
        """
        # 1、输入账号、查询
        self.query_user = ttk.StringVar()
        b1 = ttk.Label(iframe, text='输入账号:')
        b1.grid(row=0, column=0, sticky=ttk.E, padx=0, pady=(0, 0))
        b2 = ttk.Entry(iframe, textvariable=self.query_user, show=None, width=16, bootstyle=DARK)
        b2.grid(row=0, column=1, sticky=ttk.W, padx=(0, 0), pady=(0, 0))

        b3 = ttk.Button(iframe, text='查询', bootstyle=PRIMARY,
                        command=lambda: Thread(target=self.parse_query_user_result, daemon=True).start())
        b3.grid(row=0, column=2, pady=(0, 0), padx=(5, 0))
        # 2、充值天数、充值
        self.add_date_num = ttk.StringVar()
        b4 = ttk.Label(iframe, text='充值天数:')
        b4.grid(row=1, column=0, sticky=ttk.E, padx=(0, 0), pady=(5, 0))
        b5 = ttk.Entry(iframe, textvariable=self.add_date_num, show=None, width=16, bootstyle=DARK)
        b5.grid(row=1, column=1, sticky=ttk.W, padx=(0, 0), pady=(5, 0))

        b6 = ttk.Button(iframe, text='充值', bootstyle=PRIMARY,
                        command=lambda: Thread(target=self.parse_query_user_add_num, daemon=True).start())
        b6.grid(row=1, column=2, pady=(5, 0), padx=(5, 0))

        # 3、充值使用次数、充值
        self.add_num = ttk.StringVar()
        b4 = ttk.Label(iframe, text='充值使用次数:')
        b4.grid(row=2, column=0, sticky=ttk.W, padx=(0, 0), pady=(5, 0))
        b5 = ttk.Entry(iframe, textvariable=self.add_num, show=None, width=16, bootstyle=DARK)
        b5.grid(row=2, column=1, sticky=ttk.W, padx=(0, 0), pady=(5, 0))

        b6 = ttk.Button(iframe, text='充值', bootstyle=PRIMARY,
                        command=lambda: Thread(target=self.parse_query_user_update_num, daemon=True).start())
        b6.grid(row=2, column=2, pady=(5, 0), padx=(5, 0))
    # UI布局：删除与封禁
    def parse_delete_remove_disable(self, iframe):
        """
        :param iframe:
        :return:
        """
        # 4、封禁账号
        self.disable_user = ttk.StringVar()
        b1 = ttk.Label(iframe, text='封禁账号:')
        b1.grid(row=0, column=0, sticky=ttk.E, padx=(0, 0), pady=(0, 0))
        b2 = ttk.Entry(iframe, textvariable=self.disable_user, show=None, width=12, bootstyle=DARK)
        b2.grid(row=0, column=1, sticky=ttk.W, padx=(0, 0), pady=(0, 0))

        b3 = ttk.Button(iframe, text='封禁', bootstyle=PRIMARY,
                        command=lambda: Thread(target=self.parse_disable_false_user, daemon=True).start())
        b3.grid(row=0, column=2, pady=(0, 0), padx=(5, 0))

        b4 = ttk.Button(iframe, text='删除', bootstyle=PRIMARY,
                        command=lambda: Thread(target=self.parse_delete_user_run, daemon=True).start())
        b4.grid(row=0, column=3, pady=(0, 0), padx=(5, 0))
    # UI布局：账号开户
    def parse_create_user_layout(self, iframe):
        """
        :param iframe:
        :return:
        """
        # 1、创建新账号
        self.create_user = ttk.StringVar()
        b1 = ttk.Label(iframe, text='创建新账号:')
        b1.grid(row=0, column=0, sticky=ttk.E, padx=0, pady=(0, 0))
        b2 = ttk.Entry(iframe, textvariable=self.create_user, show=None, width=20, bootstyle=DARK)
        b2.grid(row=0, column=1, sticky=ttk.W, padx=(0, 0), pady=(0, 0))
        # 2、新账号的密码
        self.create_pwd = ttk.StringVar()
        b3 = ttk.Label(iframe, text='新账号的密码:')
        b3.grid(row=1, column=0, sticky=ttk.E, padx=(0, 0), pady=(5, 0))
        b4 = ttk.Entry(iframe, textvariable=self.create_pwd, show=None, width=20, bootstyle=DARK)
        b4.grid(row=1, column=1, sticky=ttk.W, padx=(0, 0), pady=(5, 0))
        # 3、新账号到期时间
        self.create_date = ttk.StringVar()
        b5 = ttk.Label(iframe, text='新账号到期时间:')
        b5.grid(row=2, column=0, sticky=ttk.W, padx=(0, 0), pady=(5, 0))
        b6 = ttk.Entry(iframe, textvariable=self.create_date, show=None, width=20, bootstyle=DARK)
        b6.grid(row=2, column=1, sticky=ttk.W, padx=(0, 0), pady=(5, 0))

        # 4、新账号使用次数
        self.create_num = ttk.StringVar()
        b5 = ttk.Label(iframe, text='新账号使用次数:')
        b5.grid(row=3, column=0, sticky=ttk.W, padx=(0, 0), pady=(5, 5))

        # 容器占位
        iframe_frame = ttk.Frame(iframe)
        iframe_frame.grid(row=3, column=1, sticky=(N, W, E, S), padx=(0, 0), pady=(5, 5))
        b6 = ttk.Entry(iframe_frame, textvariable=self.create_num, show=None, width=12, bootstyle=DARK)
        b6.grid(row=0, column=0, sticky=ttk.W, padx=(0, 0), pady=(0, 0))
        # 容器占位与按钮
        b7 = ttk.Button(iframe_frame, text='创建', bootstyle=PRIMARY,
                        command=lambda: Thread(target=self.parse_create_user_to_db, daemon=True).start())
        b7.grid(row=0, column=1, pady=(0, 0), padx=(5, 0))
    # UI布局：iframe布局-表格、日志
    def parse_ui_button_treeview_layout(self, iframe):
        """
        :param iframe:
        :return:
        """
        # 用户表格
        frame1 = ttk.Labelframe(iframe, text="用户信息表")
        frame1.grid(row=0, column=0, sticky=(N, W, E, S), padx=0, pady=0)
        self.parse_result_treeview_layout(frame1)
        # 日志界面
        iframe2 = ttk.Labelframe(iframe, text="软件运行日志记录")
        iframe2.grid(row=1, column=0, sticky=(N, W, E, S), padx=0, pady=(0, 0))
        self.parse_spider_logging_info_layout(iframe2)
    # UI布局：用户表格
    def parse_result_treeview_layout(self, iframe):
        """
        :param iframe:
        :return:
        """
        # 定义用户信息表格控件
        self.user_treeview = ttk.Treeview(iframe,
                                          columns=['num', 'user', 'pwd', 'number', 'date_time', 'disable'],
                                          show='headings', height=14)
        self.user_treeview.column('num', width=50, anchor='center')  # 配置复选框列的宽度和对齐方式
        # 创建树视图， 指定列，显示元素，行数
        self.user_treeview.column('user', anchor='center', width=150)
        self.user_treeview.column('pwd', anchor='center', width=150)
        self.user_treeview.column('number', anchor='center', width=100)
        self.user_treeview.column('date_time', anchor='center', width=100)
        self.user_treeview.column('disable', anchor='center', width=100)
        # 设置列的标题
        self.user_treeview.heading("num", text='序号')
        self.user_treeview.heading('user', text='账号')
        self.user_treeview.heading('pwd', text='密码')
        self.user_treeview.heading('number', text='使用次数')
        self.user_treeview.heading('date_time', text='到期时间')
        self.user_treeview.heading('disable', text='账号状态')
        # 表格在界面的显示位置
        self.user_treeview.grid(row=0, column=0, sticky=(N, W, E, S))
        # 添加滚动条
        user_scroll_bar = ttk.Scrollbar(iframe, orient='vertical', command=self.user_treeview.yview)
        # 滚动条绑定表格
        self.user_treeview.configure(yscrollcommand=user_scroll_bar.set)
        # 定义滚动条的位置
        user_scroll_bar.grid(row=0, column=1, sticky='ns')
    # UI布局：日志
    def parse_spider_logging_info_layout(self, iframe):
        """
        :param iframe:
        :return:
        """
        self.spider_logging_box = tk.Text(
            iframe,
            width=71,
            height=10,
            wrap=tk.WORD,
            font=('微软雅黑', 12),
            padx=5,
            pady=5
        )
        self.spider_logging_box.grid(row=0, column=0, sticky=(N, S, E, W))
        # 滚动条
        scroll_bar = ttk.Scrollbar(iframe, orient='vertical', command=self.spider_logging_box.yview)
        self.spider_logging_box.configure(yscrollcommand=scroll_bar.set)
        scroll_bar.grid(row=0, column=1, sticky='ns')
        # 初始说明文本
        text1 = """就绪！"""
        self.spider_logging_box.tag_config("time_color", foreground="yellow")
        self.spider_logging_box.insert(tk.END, f"{text1}\n\n", "time_color")
    # 功能函数：启动运行
    def run(self):
        self.root.place_window_center()
        self.root.resizable(False, False)
        self.root.mainloop()
    """===========================================功能函数============================================================"""
    # 功能函数：表格更新线程队列
    def process_task_queue(self):
        """
        :return:
        """
        with self.task_lock:
            try:
                while True:
                    # 获取队列数据
                    task = self.task_queue.get_nowait()
                    if task.get('type') == 'user_treeview':
                        # 获取表格数据数量
                        data_num = len(self.user_treeview.get_children())
                        data_list = task.get('data')
                        data_list[0] = data_num + 1
                        # 执行表格更新操作
                        self.user_treeview.insert("", "end", values=data_list)
                        self.user_treeview.yview_moveto(1)  # 滚动到底部
            except queue.Empty:
                pass
        # 每500毫秒监控更新一次
        self.root.after(500, self.process_task_queue)
    # 功能函数：日志显示
    def parse_spider_log_show(self, text, show_type=False):
        """
        :param text:
        :param show_type:
        :return:
        """
        self.spider_logging_box.tag_config("time", foreground="yellow")
        self.spider_logging_box.tag_config("error", foreground="red")
        time_str = f"[{datetime.now().strftime('%H:%M:%S')}] "

        self.spider_logging_box.insert(tk.END, time_str, "time")
        if show_type:
            self.spider_logging_box.insert(tk.END, f"{text}\n", "error")
        else:
            self.spider_logging_box.insert(tk.END, f"{text}\n")
        self.spider_logging_box.see(tk.END)  # 滚动到最新内容
    # 功能函数：连接数据库
    def parse_client_mongo_db(self):
        """
        :return:
        """
        try:
            client = MongoClient(
                host=self.host,
                port=27017,
                username=self.u,
                password=self.p,
                authSource='admin',
                authMechanism='SCRAM-SHA-1'
            )
            db = client['aef_admin_db']
            log_text = f"数据库提示：数据库连接成功！"
            self.parse_spider_log_show(log_text)
            self.admin_db = db
            return
        except Exception as e:
            log_text = f"数据库提示：数据库链接失败！请手动链接！"
            self.parse_spider_log_show(log_text)
            self.admin_db = None
            return
    # 按钮功能：登录
    def parse_login_read_db_user(self):
        """
        :return:
        """
        if self.admin_db is None:
            self.parse_client_mongo_db()
            return self.parse_login_read_db_user()
        # 清空数据
        self.user_treeview.delete(*self.user_treeview.get_children())
        # 查询数据库用户
        for admin_data in self.admin_db['user'].find():
            user_type = '正常' if admin_data['disable'] else '禁用'
            user_data = [
                '', admin_data['user'], hashlib.md5(admin_data['pwd'].encode()).hexdigest(), admin_data['create_num'], admin_data['create_date'], user_type
            ]
            aef_data = {
                'type': 'user_treeview',
                'data': user_data
            }
            self.task_queue.put(aef_data)
    # 按钮功能：创建
    def parse_create_user_to_db(self):
        """
        :return:
        """
        # 获取创建信息
        user = self.create_user.get().strip()
        pwd = self.create_pwd.get().strip()
        create_date = self.create_date.get().strip() if self.create_date.get().strip() else None
        create_num = int(self.create_num.get().strip()) if self.create_num.get().strip() else 0
        if create_date is None and create_num == 0:
            return messagebox.showinfo("提示信息", f"到期时间或使用次数，至少填写一项！")
        json_data = {
            'pwd': pwd,
            'create_date': create_date,
            'create_num': create_num,
            'disable': True
        }
        self.admin_db['user'].update_one(
            {'user': user},
            {'$set': json_data},
            upsert=True
        )
        log_text = f"提示：账号：{user}  密码：{pwd} 创建成功！使用次数：{create_num}次--到期时间：{create_date}"
        self.parse_spider_log_show(log_text)
    # 按钮功能：查询
    def parse_query_user_result(self):
        """
        :return:
        """
        # 获取输入的账号信息
        user = self.query_user.get().strip()
        if not user:
            return messagebox.showinfo("提示信息", f"请先输入账号信息")
        query_result = self.admin_db['user'].find_one({'user': user})
        # 无结果
        if query_result is None:
            log_text = f"查询结果--账号：{user}---无此账号信息"
            return self.parse_spider_log_show(log_text, show_type=True)
        # 提取查询结果
        query_user = query_result.get('user')
        query_pwd = query_result.get('pwd')
        query_num = query_result.get('create_num')
        query_date = query_result.get('create_date')
        user_type = '正常' if query_result.get('disable') else '封禁'
        log_text = (f"查询结果--账号：{query_user}  "
                    f"密码：{query_pwd}  "
                    f"使用次数：{query_num}  "
                    f"到期时间：{query_date}  "
                    f"账号状态：{user_type}")
        return self.parse_spider_log_show(log_text, show_type=True)
    # 按钮功能：充值天数
    def parse_query_user_add_num(self):
        """
        :return:
        """
        # 获取输入的账号信息
        user = self.query_user.get().strip()
        if not user:
            return messagebox.showinfo("提示信息", f"请先输入账号信息")
        # 提取增加天数
        add_date_num = int(self.add_date_num.get().strip()) if self.add_date_num.get().strip() else 0
        query_result = self.admin_db['user'].find_one({'user': user})
        # 无结果
        if query_result is None:
            log_text = f"查询结果--账号：{user}---无此账号信息，充值失败！"
            return self.parse_spider_log_show(log_text, show_type=True)
        # 提取使用日期
        query_date = query_result.get('create_date')
        # 将字符串转换为datetime对象
        date_obj = datetime.strptime(query_date, '%Y-%m-%d')
        # 增加90天
        new_date = date_obj + timedelta(days=add_date_num)
        # 将结果转换回字符串格式
        new_date_str = new_date.strftime('%Y-%m-%d')
        self.admin_db['user'].update_one(
            {'user': user},
            {'$set': {'create_date': new_date_str}},
            upsert=True
        )
        log_text = (f"执行结果--账号：{user}  "
                    f"增加天数{add_date_num}成功，"
                    f"到期时间：{new_date_str}  ")
        return self.parse_spider_log_show(log_text, show_type=True)
    # 按钮功能：充值使用次数
    def parse_query_user_update_num(self):
        """
        :return:
        """
        # 获取输入的账号信息
        user = self.query_user.get().strip()
        if not user:
            return messagebox.showinfo("提示信息", f"请先输入账号信息")
        # 提取增加使用次数
        add_date_num = int(self.add_num.get().strip()) if self.add_num.get().strip() else 0
        query_result = self.admin_db['user'].find_one({'user': user})
        # 无结果
        if query_result is None:
            log_text = f"查询结果--账号：{user}---无此账号信息，充值失败！"
            return self.parse_spider_log_show(log_text, show_type=True)
        # 提取使用次数
        sum_num = query_result.get('create_num') + add_date_num

        self.admin_db['user'].update_one(
            {'user': user},
            {'$set': {'create_num': sum_num}},
            upsert=True
        )
        log_text = (f"执行结果--账号：{user}  "
                    f"增加使用次数：{add_date_num}次成功，"
                    f"最终使用次数：{sum_num}次  ")
        return self.parse_spider_log_show(log_text, show_type=True)
    # 按钮功能：封禁账号
    def parse_disable_false_user(self):
        """
        :return:
        """
        user = self.disable_user.get().strip()
        if not user:
            return messagebox.showinfo("提示信息", f"请先输入账号信息")
        query_result = self.admin_db['user'].find_one({'user': user})
        # 无结果
        if query_result is None:
            log_text = f"查询结果--账号：{user}---无此账号信息，封禁失败！"
            return self.parse_spider_log_show(log_text, show_type=True)
        disable = query_result.get('disable')
        if disable:
            disable = False
            log_text = f"执行结果--账号：{user}--封禁完成！"
        else:
            disable = True
            log_text = f"执行结果--账号：{user}--已解封！"
        self.admin_db['user'].update_one(
            {'user': user},
            {'$set': {'disable': disable}},
            upsert=True
        )
        return self.parse_spider_log_show(log_text, show_type=True)
    # 按钮功能：删除用户
    def parse_delete_user_run(self):
        """
        :return:
        """
        user = self.disable_user.get().strip()
        if not user:
            return messagebox.showinfo("提示信息", f"请先输入账号信息")
        self.admin_db['user'].delete_one({'user': user})
        log_text = f"执行结果--账号：{user}--已删除！"
        return self.parse_spider_log_show(log_text, show_type=True)
    # 按钮功能：一键封禁
    def parse_disable_all_user(self):
        """
        :return:
        """
        for item in self.admin_db['user'].find():
            self.admin_db['user'].update_one(
                {'_id': item['_id']},
                {'$set': {'disable': self.disable_type}}
            )
        if self.disable_type:
            text = f"温馨提示：已经解封所有账号！"
            self.disable_type = False
        else:
            text = f"温馨提示：已经封禁所有账号！"
            self.disable_type = True
        return self.parse_spider_log_show(text, show_type=True)


if __name__ == '__main__':
    s = Spider()
    s.run()










