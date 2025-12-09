import csv
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any

class CSVExportService:
    def __init__(self, directory: str = None):
        self._dir = Path(directory or Path(__file__).resolve().parents[1] / "data")
        self._dir.mkdir(parents=True, exist_ok=True)

    def _timestamp(self) -> str:
        return datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")

    def export_orders(self, orders: List[Dict[str, Any]], filename: str = None) -> Path:
        """Экспортировать заказы в CSV"""
        file_path = Path(filename or self._dir / f"report_orders_{self._timestamp()}.csv")
        headers = ["order_id", "customer", "status", "item_index", "item_name", "item_type", "quantity", "unit_price", "item_total", "order_total"]

        with file_path.open("w", newline="", encoding="utf-8") as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(headers)
            
            for o in orders:
                order_id = o.get("id", "")
                customer = o.get("customer", "")
                status = o.get("status", "")
                items = o.get("items", [])
                
                # Рассчитываем сумму заказа
                order_total = 0.0
                for item in items:
                    qty = item.get("quantity", 1)
                    unit = item.get("unit_price", 0.0)
                    item_total = float(unit) * int(qty)
                    order_total += item_total
                
                # Выписываем товары
                if items:
                    for idx, item in enumerate(items, start=1):
                        name = item.get("name", "")
                        item_type = item.get("type", "")
                        qty = item.get("quantity", 1)
                        unit = item.get("unit_price", 0.0)
                        item_total = float(unit) * int(qty)
                        
                        writer.writerow([
                            order_id,
                            customer,
                            status,
                            idx,
                            name,
                            item_type,
                            qty,
                            f"{unit:.2f}",
                            f"{item_total:.2f}",
                            ""
                        ])
                else:
                    # Если нет товаров, выписываем пустую строку с заказом
                    writer.writerow([
                        order_id,
                        customer,
                        status,
                        "",
                        "Нет товаров",
                        "",
                        "",
                        "",
                        "0.00",
                        ""
                    ])
                
                # Итоговая строка заказа
                writer.writerow([
                    order_id,
                    customer,
                    status,
                    "",
                    "ИТОГО ПО ЗАКАЗУ",
                    "",
                    "",
                    "",
                    f"{order_total:.2f}",
                    f"{order_total:.2f}"
                ])
                
                # Пустая строка между заказами
                writer.writerow([])
        
        return file_path