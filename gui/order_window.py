import tkinter as tk
from tkinter import ttk
from models.order import Order
from models.discount import NoDiscount
from gui.dialogs import input_dialog_modal, alert

class OrderWindow(tk.Toplevel):
    def __init__(self, master, order_service, logger):
        super().__init__(master)
        self.title("Управление заказами")
        self.geometry("700x500")
        self.order_service = order_service
        self.logger = logger

        # Зеленая стилизация
        self._setup_green_theme()

        self.create_widgets()
        self.refresh_orders()

    def _setup_green_theme(self):
        """Установить зеленую тему"""
        style = ttk.Style()
        style.theme_use('clam')
        
        green_bg = "#e8f5e9"
        green_accent = "#4caf50"
        green_dark = "#2e7d32"
        white = "#ffffff"
        
        style.configure("TFrame", background=green_bg)
        style.configure("TLabelframe", background=green_bg, foreground=green_dark)
        style.configure("TLabelframe.Label", background=green_bg, foreground=green_dark, font=("Arial", 10, "bold"))
        style.configure("TLabel", background=green_bg, foreground=green_dark)
        style.configure("TButton", font=("Arial", 9))
        style.map("TButton",
                  background=[("active", green_dark)],
                  foreground=[("active", white)])

    def create_widgets(self):
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill="both", expand=True)

        # Заголовок
        title_label = ttk.Label(main_frame, text="Список заказов", 
                               font=("Arial", 12, "bold"))
        title_label.pack(anchor="w", pady=(0, 10))

        # Таблица заказов
        self.tree = ttk.Treeview(main_frame, columns=("Client", "Items", "Total"), show="headings", height=15)
        self.tree.heading("Client", text="Клиент")
        self.tree.heading("Items", text="Товаров")
        self.tree.heading("Total", text="Сумма")
        self.tree.column("Client", width=200)
        self.tree.column("Items", width=100)
        self.tree.column("Total", width=100)
        self.tree.pack(fill="both", expand=True, pady=(0, 10))

        # Scrollbar
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscroll=scrollbar.set)

        # Кнопки
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill="x", pady=(10, 0))
        
        ttk.Button(btn_frame, text="➕ Новый заказ", command=self.add_order, width=30).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="❌ Удалить заказ", command=self.delete_order, width=30).pack(side="left", padx=5)

    def refresh_orders(self):
        self.tree.delete(*self.tree.get_children())
        for order in self.order_service.get_orders():
            items_count = len(order.items)
            total = order.calculate_total()
            self.tree.insert("", "end", values=(order.customer_name, items_count, f"{total:.2f} руб."))

    def add_order(self):
        customer = input_dialog_modal(self, "Имя клиента")
        if not customer:
            alert("Имя клиента не может быть пустым", parent=self)
            return
        order = Order(customer_name=customer, discount=NoDiscount())
        self.order_service.add_order(order)
        self.refresh_orders()
        alert(f"✓ Заказ для '{customer}' добавлен", parent=self)

    def delete_order(self):
        selection = self.tree.selection()
        if not selection:
            alert("Выберите заказ для удаления", parent=self)
            return
        
        index = list(self.tree.get_children()).index(selection[0])
        orders = self.order_service.get_orders()
        if 0 <= index < len(orders):
            order_name = orders[index].customer_name
            orders.pop(index)
            self.order_service.save_orders()
            self.refresh_orders()
            alert(f"✓ Заказ '{order_name}' удален", parent=self)
