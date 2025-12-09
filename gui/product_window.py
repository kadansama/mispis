# gui/product_window.py
import tkinter as tk
from tkinter import ttk
from models.product import Product
from models.service import Service
from models.discount import PercentageDiscount, NoDiscount
from gui.dialogs import input_dialog_modal, alert

class ProductWindow(tk.Toplevel):
    def __init__(self, master, order_service, catalog_service, logger):
        super().__init__(master)
        self.title("Управление товарами и услугами")
        self.geometry("1000x650")
        self.order_service = order_service
        self.catalog_service = catalog_service
        self.logger = logger
        self.selected_order_index = None

        # Зеленая стилизация
        self._setup_green_theme()
        
        self.create_widgets()
        self.refresh_orders()

    def _setup_green_theme(self):
        """Установить зеленую тему"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Определяем цвета для зеленой темы
        green_bg = "#e8f5e9"  # светло-зеленый фон
        green_accent = "#4caf50"  # зеленый акцент
        green_dark = "#2e7d32"  # темно-зеленый
        white = "#ffffff"
        
        # Конфигурируем стили
        style.configure("TFrame", background=green_bg)
        style.configure("TLabelframe", background=green_bg, foreground=green_dark)
        style.configure("TLabelframe.Label", background=green_bg, foreground=green_dark, font=("Arial", 10, "bold"))
        style.configure("TLabel", background=green_bg, foreground=green_dark)
        style.configure("TButton", font=("Arial", 9))
        style.map("TButton",
                  background=[("active", green_dark)],
                  foreground=[("active", white)])

    def create_widgets(self):
        # Основной контейнер с padding
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill="both", expand=True)

        # ===== ЛЕВАЯ ПАНЕЛЬ: ЗАКАЗЫ =====
        left_frame = ttk.LabelFrame(main_frame, text="📋 Заказы", padding="10")
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 5))

        self.orders_tree = ttk.Treeview(left_frame, columns=("Customer", "Total"), show="headings", height=15)
        self.orders_tree.heading("Customer", text="Клиент")
        self.orders_tree.heading("Total", text="Сумма")
        self.orders_tree.column("Customer", width=120)
        self.orders_tree.column("Total", width=80)
        self.orders_tree.pack(fill="both", expand=True)
        self.orders_tree.bind("<<TreeviewSelect>>", self.on_order_select)

        # Scrollbar для заказов
        scrollbar = ttk.Scrollbar(left_frame, orient="vertical", command=self.orders_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.orders_tree.configure(yscroll=scrollbar.set)

        # ===== ПРАВАЯ ПАНЕЛЬ: ТОВАРЫ И СКИДКИ =====
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side="right", fill="both", expand=True, padx=(5, 0))

        # Раздел товаров
        items_frame = ttk.LabelFrame(right_frame, text="🛒 Товары в заказе", padding="10")
        items_frame.pack(fill="both", expand=True, pady=(0, 10))

        self.items_tree = ttk.Treeview(items_frame, columns=("Name", "Type", "Qty", "Price"), show="headings", height=8)
        self.items_tree.heading("Name", text="Наименование")
        self.items_tree.heading("Type", text="Тип")
        self.items_tree.heading("Qty", text="Кол-во")
        self.items_tree.heading("Price", text="Сумма")
        self.items_tree.column("Name", width=200)
        self.items_tree.column("Type", width=100)
        self.items_tree.column("Qty", width=50)
        self.items_tree.column("Price", width=80)
        self.items_tree.pack(fill="both", expand=True)

        items_scrollbar = ttk.Scrollbar(items_frame, orient="vertical", command=self.items_tree.yview)
        items_scrollbar.pack(side="right", fill="y")
        self.items_tree.configure(yscroll=items_scrollbar.set)

        # Кнопки для товаров
        btn_frame = ttk.Frame(right_frame)
        btn_frame.pack(fill="x", pady=5)
        
        ttk.Button(btn_frame, text="➕ Товар", command=self.add_product_from_catalog, width=15).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="➕ Услуга", command=self.add_service_from_catalog, width=15).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="❌ Удалить", command=self.remove_item, width=15).pack(side="left", padx=2)

        # Раздел скидок
        discount_frame = ttk.LabelFrame(right_frame, text="💰 Скидки и итоги", padding="10")
        discount_frame.pack(fill="x")

        discount_btn_frame = ttk.Frame(discount_frame)
        discount_btn_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Button(discount_btn_frame, text="📊 % Скидка", command=self.apply_percent_discount, width=15).pack(side="left", padx=2)
        ttk.Button(discount_btn_frame, text="🔄 Убрать", command=self.remove_discount, width=15).pack(side="left", padx=2)

        # Итоговая информация
        info_frame = ttk.Frame(discount_frame)
        info_frame.pack(fill="x")
        
        ttk.Label(info_frame, text="Сумма товаров:", font=("Arial", 10)).pack(anchor="w")
        self.items_sum_label = ttk.Label(info_frame, text="0.00 руб.", font=("Arial", 12, "bold"), foreground="green")
        self.items_sum_label.pack(anchor="w", pady=(0, 10))
        
        ttk.Label(info_frame, text="Скидка:", font=("Arial", 10)).pack(anchor="w")
        self.discount_label = ttk.Label(info_frame, text="0.00 руб.", font=("Arial", 12), foreground="orange")
        self.discount_label.pack(anchor="w", pady=(0, 10))
        
        ttk.Separator(info_frame, orient="horizontal").pack(fill="x", pady=5)
        
        ttk.Label(info_frame, text="ИТОГО К ОПЛАТЕ:", font=("Arial", 11, "bold")).pack(anchor="w")
        self.total_label = ttk.Label(info_frame, text="0.00 руб.", font=("Arial", 14, "bold"), foreground="darkgreen")
        self.total_label.pack(anchor="w", pady=(5, 0))

    def refresh_orders(self):
        """Обновить список заказов"""
        self.orders_tree.delete(*self.orders_tree.get_children())
        orders = self.order_service.get_orders()
        
        for idx, order in enumerate(orders):
            total = order.calculate_total()
            self.orders_tree.insert("", "end", iid=f"order_{idx}", 
                                   values=(order.customer_name, f"{total:.2f} руб."))

    def on_order_select(self, event):
        """Обработчик выбора заказа"""
        selection = self.orders_tree.selection()
        if not selection:
            self.selected_order_index = None
            return
        
        selected_id = selection[0]
        if not selected_id.startswith("order_"):
            self.selected_order_index = None
            return
        
        try:
            self.selected_order_index = int(selected_id.replace("order_", ""))
            self.refresh_items()
            self.update_totals()
        except (ValueError, IndexError):
            self.selected_order_index = None

    def get_selected_order(self):
        """Получить текущий выбранный заказ"""
        if self.selected_order_index is None:
            return None
        try:
            return self.order_service.get_orders()[self.selected_order_index]
        except IndexError:
            self.selected_order_index = None
            return None

    def refresh_items(self):
        """Обновить список товаров в заказе"""
        self.items_tree.delete(*self.items_tree.get_children())
        order = self.get_selected_order()
        if not order:
            return
        
        for item in order.items:
            item_type = item.__class__.__name__
            qty = getattr(item, 'quantity', 1)
            total = item.calculate_total()
            type_display = self._get_type_display(item_type)
            self.items_tree.insert("", "end", values=(item.name, type_display, qty, f"{total:.2f} руб."))

    def update_totals(self):
        """Обновить итоговые суммы"""
        order = self.get_selected_order()
        if not order:
            self.items_sum_label.config(text="0.00 руб.")
            self.discount_label.config(text="0.00 руб.")
            self.total_label.config(text="0.00 руб.")
            return
        
        items_sum = sum(item.calculate_total() for item in order.items)
        total_with_discount = order.calculate_total()
        discount_amount = items_sum - total_with_discount
        
        self.items_sum_label.config(text=f"{items_sum:.2f} руб.")
        self.discount_label.config(text=f"-{discount_amount:.2f} руб.")
        self.total_label.config(text=f"{total_with_discount:.2f} руб.")

    def _get_type_display(self, item_type: str) -> str:
        """Получить красивое название типа"""
        types = {
            "Product": "Товар",
            "Service": "Услуга",
            "Material": "Материал"
        }
        return types.get(item_type, item_type)

    def add_product_from_catalog(self):
        order = self.get_selected_order()
        if not order:
            alert("Выберите заказ из списка слева", parent=self)
            return
        
        products = self.catalog_service.get_products()
        if not products:
            alert("В каталоге нет товаров. Добавьте их в каталог сначала.", parent=self)
            return
        
        product_names = [p.name for p in products]
        product = self._select_from_list("Выберите товар", product_names)
        if not product:
            return
        
        # Показать диалог выбора между штуками и килограммами
        quantity, unit_type = self._select_quantity_simple()
        if quantity is None:
            return
        
        try:
            catalog_product = self.catalog_service.get_product_by_name(product)
            if catalog_product:
                weight_kg = quantity if unit_type == "kg" else 0.0
                qty = 1 if unit_type == "kg" else quantity
                
                new_product = Product(
                    name=catalog_product.name,
                    price=catalog_product.price,
                    quantity=qty,
                    weight_kg=weight_kg
                )
                order.add_item(new_product)
                self.order_service.update_order(order)
                self.refresh_items()
                self.refresh_orders()
                self.update_totals()
                
                qty_display = f"{quantity} кг" if unit_type == "kg" else f"x{quantity} шт"
                alert(f"✓ Товар '{product}' ({qty_display}) добавлен", parent=self)
        except ValueError as e:
            alert(f"✗ Ошибка: {e}", parent=self)

    def _select_quantity_simple(self):
        """Диалог выбора с кнопкой-переключателем"""
        dialog = tk.Toplevel(self)
        dialog.title("Выбор количества")
        dialog.geometry("350x180")
        dialog.transient(self)
        dialog.grab_set()
        
        result = [None, None]  # [quantity, unit_type]
        
        main_frame = ttk.Frame(dialog, padding="15")
        main_frame.pack(fill="both", expand=True)
        
        ttk.Label(main_frame, text="Введите количество:", font=("Arial", 11, "bold")).pack(anchor="w", pady=(0, 10))
        
        # Фрейм для ввода и переключателя
        input_frame = ttk.Frame(main_frame)
        input_frame.pack(fill="x", pady=10)
        
        entry = ttk.Entry(input_frame, width=15, font=("Arial", 12))
        entry.pack(side="left", padx=(0, 10))
        entry.focus()
        
        unit_var = tk.StringVar(value="Штуки (шт)")
        
        def toggle_unit():
            current = unit_var.get()
            if current == "Штуки (шт)":
                unit_var.set("Килограммы (кг)")
            else:
                unit_var.set("Штуки (шт)")
        
        toggle_btn = ttk.Button(input_frame, text=unit_var.get(), command=toggle_unit, width=18)
        toggle_btn.pack(side="left")
        
        def update_button_text(*args):
            toggle_btn.config(text=unit_var.get())
        
        unit_var.trace("w", update_button_text)
        
        # Кнопки OK/Cancel
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill="x", pady=10)
        
        def on_ok():
            try:
                qty_str = entry.get().strip()
                if not qty_str:
                    alert("Введите количество", parent=dialog)
                    return
                
                qty = float(qty_str)
                if qty <= 0:
                    alert("Количество должно быть больше нуля", parent=dialog)
                    return
                
                unit = "kg" if "Килограммы" in unit_var.get() else "pcs"
                result[0] = qty
                result[1] = unit
                dialog.destroy()
            except ValueError:
                alert("Введите корректное число", parent=dialog)
        
        ttk.Button(btn_frame, text="OK", command=on_ok, width=15).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Отмена", command=dialog.destroy, width=15).pack(side="left", padx=5)
        
        self.wait_window(dialog)
        return result[0], result[1]

    def add_service_from_catalog(self):
        order = self.get_selected_order()
        if not order:
            alert("Выберите заказ из списка слева", parent=self)
            return
        
        services = self.catalog_service.get_services()
        if not services:
            alert("В каталоге нет услуг. Добавьте их в каталог сначала.", parent=self)
            return
        
        service_names = [s.name for s in services]
        service = self._select_from_list("Выберите услугу", service_names)
        if not service:
            return
        
        try:
            qty = int(input_dialog_modal(self, "Количество единиц") or "1")
            
            catalog_service = self.catalog_service.get_service_by_name(service)
            if catalog_service:
                new_service = Service(
                    name=catalog_service.name,
                    price_per_unit=catalog_service.price_per_unit,
                    quantity=qty,
                    unit_type=catalog_service.unit_type
                )
                order.add_item(new_service)
                self.order_service.update_order(order)
                self.refresh_items()
                self.refresh_orders()
                self.update_totals()
                alert(f"✓ Услуга '{service}' (x{qty}) добавлена", parent=self)
        except ValueError as e:
            alert(f"✗ Ошибка: {e}", parent=self)

    def _select_from_list(self, title: str, items: list):
        """Показать диалог выбора из списка"""
        if not items:
            return None
        
        # Простой диалог выбора
        dialog = tk.Toplevel(self)
        dialog.title(title)
        dialog.geometry("300x300")
        dialog.transient(self)
        dialog.grab_set()
        
        result = [None]
        
        listbox = tk.Listbox(dialog, font=("Arial", 10))
        for item in items:
            listbox.insert(tk.END, item)
        listbox.pack(fill="both", expand=True, padx=10, pady=10)
        listbox.focus()
        
        def on_select():
            selection = listbox.curselection()
            if selection:
                result[0] = listbox.get(selection[0])
            dialog.destroy()
        
        ttk.Button(dialog, text="OK", command=on_select, width=20).pack(pady=10)
        
        self.wait_window(dialog)
        return result[0]

    def remove_item(self):
        order = self.get_selected_order()
        if not order:
            alert("Выберите заказ из списка слева", parent=self)
            return
        
        selection = self.items_tree.selection()
        if selection:
            index = list(self.items_tree.get_children()).index(selection[0])
            order.remove_item(index)
            self.order_service.update_order(order)
            self.refresh_items()
            self.refresh_orders()
            self.update_totals()

    def apply_percent_discount(self):
        order = self.get_selected_order()
        if not order:
            alert("Выберите заказ из списка слева", parent=self)
            return
        
        try:
            percent = float(input_dialog_modal(self, "Процент скидки (0-100)") or "0")
            if 0 <= percent <= 100:
                order.discount = PercentageDiscount(percent)
                self.order_service.update_order(order)
                self.refresh_orders()
                self.update_totals()
                alert(f"✓ Применена скидка {percent}%", parent=self)
            else:
                alert("Процент должен быть от 0 до 100", parent=self)
        except ValueError:
            alert("Ошибка: введите число", parent=self)

    def remove_discount(self):
        order = self.get_selected_order()
        if not order:
            alert("Выберите заказ из списка слева", parent=self)
            return
        
        order.discount = NoDiscount()
        self.order_service.update_order(order)
        self.refresh_orders()
        self.update_totals()
        alert("✓ Скидка удалена", parent=self)
