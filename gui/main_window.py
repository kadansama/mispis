import tkinter as tk
from tkinter import ttk
from services.logger_service import LoggerService
from services.persistence_service import PersistenceService
from services.csv_export_service import CSVExportService
from services.order_service import OrderService
from services.project_service import ProjectService
from services.catalog_service import CatalogService
from gui.order_window import OrderWindow
from gui.product_window import ProductWindow
from gui.catalog_window import CatalogWindow
from gui.report_window import ReportWindow
from gui.dialogs import alert

class MainWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("📊 Система управления заказами")
        self.root.geometry("600x400")
        
        # Зеленая стилизация
        self._setup_green_theme()

        self.logger = LoggerService()
        self.persistence = PersistenceService()
        self.csv_exporter = CSVExportService()
        self.order_service = OrderService(self.persistence, self.logger, self.csv_exporter)
        self.project_service = ProjectService(self.persistence, self.logger, self.csv_exporter)
        self.catalog_service = CatalogService(self.logger, self.persistence)
        
        # Загрузить данные
        self.order_service.load_orders()
        self.catalog_service.load_catalog()
        
        self.logger.log(f"Инициализировано приложение")
        self.logger.log(f"  - Заказов: {len(self.order_service.get_orders())}")
        stats = self.catalog_service.get_catalog_stats()
        self.logger.log(f"  - Товаров в каталоге: {stats['products_count']}")
        self.logger.log(f"  - Услуг в каталоге: {stats['services_count']}")

        self.create_widgets()

    def _setup_green_theme(self):
        """Установить зеленую тему для всего приложения"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Цвета для зеленой темы
        green_bg = "#e8f5e9"      # светло-зеленый фон
        green_accent = "#4caf50"  # зеленый акцент
        green_dark = "#2e7d32"    # темно-зеленый
        white = "#ffffff"
        
        # Конфигурируем основные стили
        style.configure("TFrame", background=green_bg)
        style.configure("TLabel", background=green_bg, foreground=green_dark)
        style.configure("TButton", font=("Arial", 10))
        style.map("TButton",
                  background=[("active", green_dark), ("pressed", green_accent)],
                  foreground=[("active", white)])
        
        # Цвет окна
        self.root.configure(bg=green_bg)

    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill="both", expand=True)

        # Заголовок
        title_frame = ttk.Frame(main_frame)
        title_frame.pack(fill="x", pady=(0, 30))
        
        title_label = ttk.Label(title_frame, text="Управление заказами", 
                               font=("Arial", 18, "bold"))
        title_label.pack(anchor="w")
        
        subtitle_label = ttk.Label(title_frame, text="Выберите действие", 
                                  font=("Arial", 10), foreground="gray")
        subtitle_label.pack(anchor="w")

        # Кнопки
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill="both", expand=True)

        ttk.Button(btn_frame, text="📝 Заказы", command=self.open_orders, width=40).pack(pady=15, fill="x")
        ttk.Button(btn_frame, text="📦 Каталог товаров и услуг", command=self.open_catalog, width=40).pack(pady=15, fill="x")
        ttk.Button(btn_frame, text="🛍️ Товары в заказе", command=self.open_products, width=40).pack(pady=15, fill="x")
        ttk.Button(btn_frame, text="📥 Экспорт заказов в CSV", command=self.export_orders, width=40).pack(pady=15, fill="x")
        ttk.Button(btn_frame, text="📈 Отчеты", command=self.open_reports, width=40).pack(pady=15, fill="x")

        # Статус
        status_frame = ttk.Frame(main_frame)
        status_frame.pack(fill="x", pady=(20, 0), side="bottom")
        
        orders_count = len(self.order_service.get_orders())
        status_text = f"✓ Заказов загружено: {orders_count}"
        status_label = ttk.Label(status_frame, text=status_text, 
                                font=("Arial", 9), foreground="green")
        status_label.pack(anchor="w")

    def open_orders(self):
        OrderWindow(self.root, self.order_service, self.logger)

    def open_catalog(self):
        CatalogWindow(self.root, self.catalog_service, self.logger)

    def open_products(self):
        ProductWindow(self.root, self.order_service, self.catalog_service, self.logger)

    def export_orders(self):
        """Экспортировать заказы в CSV"""
        if not self.order_service.get_orders():
            alert("Нет заказов для экспорта")
            return
        
        path = self.order_service.export_orders_csv()
        alert(f"✓ Заказы экспортированы в CSV:\n{path}")

    def open_reports(self):
        ReportWindow(self.root, self.order_service, self.csv_exporter, self.logger)

