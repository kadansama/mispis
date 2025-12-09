# services/project_service.py

from typing import List, Optional
from models.project import Project
from models.order import Order
from services.persistence_service import PersistenceService
from services.logger_service import LoggerService
from services.csv_export_service import CSVExportService

class ProjectService:
    def __init__(self,
                 persistence: PersistenceService,
                 logger: LoggerService,
                 csv_exporter: CSVExportService):
        self._persistence = persistence
        self._logger = logger
        self._csv_exporter = csv_exporter
        self._projects: List[Project] = []

    def add_project(self, project: Project):
        self._projects.append(project)
        self._logger.log(f"Добавлен проект {project.name}")

    def get_projects(self) -> List[Project]:
        return self._projects

    def find_project_by_name(self, name: str) -> Optional[Project]:
        for p in self._projects:
            if p.name == name:
                return p
        return None

    def add_order_to_project(self, project_name: str, order: Order):
        project = self.find_project_by_name(project_name)
        if not project:
            self._logger.log(f"Проект {project_name} не найден", level="ERROR")
            return
        project.add_order(order)
        self._logger.log(f"Добавлен заказ для {order.customer_name} в проект {project_name}")

    def total_project_cost(self, project_name: str) -> float:
        project = self.find_project_by_name(project_name)
        if not project:
            return 0.0
        return project.total_project_cost()

    def export_projects_orders_csv(self, project_name: str):
        project = self.find_project_by_name(project_name)
        if not project:
            self._logger.log(f"Проект {project_name} не найден", level="ERROR")
            return None
        orders_data = []
        for order in project.orders:
            items = []
            for mat in getattr(order, "materials", []):
                items.append({
                    "name": getattr(mat, "name", ""),
                    "quantity": getattr(mat, "quantity", 0),
                    "unit_price": getattr(mat, "unit_price", 0.0)
                })
            orders_data.append({
                "id": id(order),
                "customer": getattr(order, "customer_name", ""),
                "status": getattr(order, "status", ""),
                "items": items
            })
        path = self._csv_exporter.export_orders(orders_data)
        self._logger.log(f"Экспортировано заказов проекта {project_name} в CSV: {path}")
        return path
