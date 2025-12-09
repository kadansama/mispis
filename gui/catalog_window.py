import tkinter as tk
from tkinter import ttk
from models.product import Product
from models.service import Service
from gui.dialogs import input_dialog_modal, alert

class CatalogWindow(tk.Toplevel):
    def __init__(self, master, catalog_service, logger):
        super().__init__(master)
        self.title("📦 Каталог товаров и услуг")
        self.geometry("900x600")
        self.catalog_service = catalog_service
        self.logger = logger
        
        # Зеленая стилизация
        self._setup_green_theme()
        
        self.create_widgets()
        self.refresh_all()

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
        style.configure("TNotebook", background=green_bg)
        style.configure("TNotebook.Tab", background=green_bg, foreground=green_dark)

    def create_widgets(self):
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill="both", expand=True)

        # Табы для разных типов товаров
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill="both", expand=True, pady=(0, 10))

        # Tab 1: Товары
        self.products_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.products_frame, text="🛍️ Товары")
        self.create_products_tab()

        # Tab 2: Услуги
        self.services_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.services_frame, text="🔧 Услуги")
        self.create_services_tab()

        # Кнопки внизу
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill="x")
        
        ttk.Button(btn_frame, text="Закрыть", command=self.destroy, width=20).pack(side="right", padx=5)

    def create_products_tab(self):
        """Таб для физических товаров"""
        frame = ttk.Frame(self.products_frame, padding="10")
        frame.pack(fill="both", expand=True)

        # Таблица
        self.products_tree = ttk.Treeview(frame, columns=("Name", "Price"), show="headings", height=12)
        self.products_tree.heading("Name", text="Наименование")
        self.products_tree.heading("Price", text="Цена")
        self.products_tree.column("Name", width=400)
        self.products_tree.column("Price", width=100)
        self.products_tree.pack(fill="both", expand=True, pady=(0, 10))

        # Scrollbar
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.products_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.products_tree.configure(yscroll=scrollbar.set)

        # Кнопки
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill="x")
        ttk.Button(btn_frame, text="➕ Добавить товар", command=self.add_product, width=20).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="❌ Удалить", command=self.delete_product, width=20).pack(side="left", padx=5)

    def create_services_tab(self):
        """Таб для услуг"""
        frame = ttk.Frame(self.services_frame, padding="10")
        frame.pack(fill="both", expand=True)

        # Таблица
        self.services_tree = ttk.Treeview(frame, columns=("Name", "Price", "Unit"), show="headings", height=12)
        self.services_tree.heading("Name", text="Наименование")
        self.services_tree.heading("Price", text="Цена за единицу")
        self.services_tree.heading("Unit", text="Единица")
        self.services_tree.column("Name", width=300)
        self.services_tree.column("Price", width=100)
        self.services_tree.column("Unit", width=100)
        self.services_tree.pack(fill="both", expand=True, pady=(0, 10))

        # Scrollbar
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.services_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.services_tree.configure(yscroll=scrollbar.set)

        # Кнопки
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill="x")
        ttk.Button(btn_frame, text="➕ Добавить услугу", command=self.add_service, width=20).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="❌ Удалить", command=self.delete_service, width=20).pack(side="left", padx=5)

    def add_product(self):
        """Добавить товар в каталог"""
        name = input_dialog_modal(self, "Наименование товара")
        if not name:
            return
        
        try:
            price = float(input_dialog_modal(self, "Цена (руб.)") or "0")
            
            product = Product(name=name, price=price, quantity=1, weight_kg=0.0)
            self.catalog_service.add_product(product)
            self.refresh_products()
            alert(f"✓ Товар '{name}' добавлен в каталог", parent=self)
        except ValueError as e:
            alert(f"✗ Ошибка: {e}", parent=self)

    def delete_product(self):
        """Удалить товар из каталога"""
        selection = self.products_tree.selection()
        if selection:
            index = list(self.products_tree.get_children()).index(selection[0])
            self.catalog_service.remove_product(index)
            self.refresh_products()

    def add_service(self):
        """Добавить услугу в каталог"""
        name = input_dialog_modal(self, "Наименование услуги")
        if not name:
            return
        
        try:
            price = float(input_dialog_modal(self, "Цена за единицу (руб.)") or "0")
            unit = input_dialog_modal(self, "Единица (час/день/шт)") or "час"
            
            service = Service(name=name, price_per_unit=price, quantity=1, unit_type=unit)
            self.catalog_service.add_service(service)
            self.refresh_services()
            alert(f"✓ Услуга '{name}' добавлена в каталог", parent=self)
        except ValueError as e:
            alert(f"✗ Ошибка: {e}", parent=self)

    def delete_service(self):
        """Удалить услугу из каталога"""
        selection = self.services_tree.selection()
        if selection:
            index = list(self.services_tree.get_children()).index(selection[0])
            self.catalog_service.remove_service(index)
            self.refresh_services()

    def refresh_products(self):
        """Обновить таблицу товаров"""
        self.products_tree.delete(*self.products_tree.get_children())
        for product in self.catalog_service.get_products():
            self.products_tree.insert("", "end", values=(product.name, f"{product.price:.2f} руб."))

    def refresh_services(self):
        """Обновить таблицу услуг"""
        self.services_tree.delete(*self.services_tree.get_children())
        for service in self.catalog_service.get_services():
            self.services_tree.insert("", "end", values=(service.name, f"{service.price_per_unit:.2f} руб.", service.unit_type))

    def refresh_all(self):
        """Обновить все таблицы"""
        self.refresh_products()
        self.refresh_services()
