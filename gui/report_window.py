import tkinter as tk
from tkinter import ttk
from gui.dialogs import alert

class ReportWindow(tk.Toplevel):
    def __init__(self, master, order_service, csv_exporter, logger):
        super().__init__(master)
        self.title("📈 Отчеты")
        self.geometry("600x400")
        self.order_service = order_service
        self.csv_exporter = csv_exporter
        self.logger = logger

        # Зеленая стилизация
        self._setup_green_theme()

        self.create_widgets()

    def _setup_green_theme(self):
        """Установить зеленую тему"""
        style = ttk.Style()
        style.theme_use('clam')
        
        green_bg = "#e8f5e9"
        green_dark = "#2e7d32"
        white = "#ffffff"
        
        style.configure("TFrame", background=green_bg)
        style.configure("TLabel", background=green_bg, foreground=green_dark)
        style.configure("TButton", font=("Arial", 9))
        style.map("TButton",
                  background=[("active", green_dark)],
                  foreground=[("active", white)])

    def create_widgets(self):
        main_frame = ttk.Frame(self, padding="20")
        main_frame.pack(fill="both", expand=True)

        # Заголовок
        title_label = ttk.Label(main_frame, text="Отчеты и статистика", 
                               font=("Arial", 14, "bold"))
        title_label.pack(anchor="w", pady=(0, 20))

        # Информация о заказах
        info_frame = ttk.LabelFrame(main_frame, text="📊 Статистика заказов", padding="10")
        info_frame.pack(fill="x", pady=(0, 20))

        orders = self.order_service.get_orders()
        total_orders = len(orders)
        total_items = sum(len(order.items) for order in orders)
        total_sum = sum(order.calculate_total() for order in orders)

        ttk.Label(info_frame, text=f"Всего заказов: {total_orders}", 
                 font=("Arial", 11)).pack(anchor="w", pady=5)
        ttk.Label(info_frame, text=f"Всего товаров: {total_items}", 
                 font=("Arial", 11)).pack(anchor="w", pady=5)
        ttk.Label(info_frame, text=f"Общая сумма: {total_sum:.2f} руб.", 
                 font=("Arial", 11, "bold"), foreground="darkgreen").pack(anchor="w", pady=5)

        # Таблица заказов
        table_frame = ttk.LabelFrame(main_frame, text="📋 Список заказов", padding="10")
        table_frame.pack(fill="both", expand=True, pady=(0, 20))

        self.tree = ttk.Treeview(table_frame, columns=("Client", "Items", "Total"), 
                                show="headings", height=10)
        self.tree.heading("Client", text="Клиент")
        self.tree.heading("Items", text="Товаров")
        self.tree.heading("Total", text="Сумма")
        self.tree.column("Client", width=200)
        self.tree.column("Items", width=100)
        self.tree.column("Total", width=100)
        self.tree.pack(fill="both", expand=True)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscroll=scrollbar.set)

        self.refresh_table()

        # Кнопка экспорта
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill="x")

        ttk.Button(btn_frame, text="📥 Экспорт заказов в CSV", 
                  command=self.export_orders, width=40).pack(pady=10)

    def refresh_table(self):
        """Обновить таблицу заказов"""
        self.tree.delete(*self.tree.get_children())
        for order in self.order_service.get_orders():
            items_count = len(order.items)
            total = order.calculate_total()
            self.tree.insert("", "end", values=(order.customer_name, items_count, f"{total:.2f} руб."))

    def export_orders(self):
        """Экспортировать все заказы в CSV"""
        if not self.order_service.get_orders():
            alert("Нет заказов для экспорта", parent=self)
            return
        
        path = self.order_service.export_orders_csv()
        alert(f"✓ Заказы экспортированы в CSV:\n{path}", parent=self)
