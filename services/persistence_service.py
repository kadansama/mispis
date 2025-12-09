import json
from pathlib import Path
from threading import Lock
from typing import Any, Dict, List

class PersistenceService:
    def __init__(self, file_path: str = None):
        self._lock = Lock()
        self._data_file = Path(file_path or Path(__file__).resolve().parents[1] / "data/state.json")
        self._catalog_file = Path(self._data_file.parent / "catalog.json")
        self._data_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Инициализируем файлы если их нет или они пусты
        if not self._data_file.exists():
            self._write_json(self._data_file, {"orders": [], "products": [], "config": {}})
        else:
            try:
                content = self._data_file.read_text(encoding="utf-8")
                if not content or content.strip() == "{}":
                    self._write_json(self._data_file, {"orders": [], "products": [], "config": {}})
            except Exception:
                self._write_json(self._data_file, {"orders": [], "products": [], "config": {}})
        
        if not self._catalog_file.exists():
            self._write_json(self._catalog_file, {"products": [], "services": []})
        else:
            try:
                content = self._catalog_file.read_text(encoding="utf-8")
                if not content or content.strip() == "{}":
                    self._write_json(self._catalog_file, {"products": [], "services": []})
            except Exception:
                self._write_json(self._catalog_file, {"products": [], "services": []})

    def _read_json(self, file_path: Path) -> Dict[str, Any]:
        with self._lock:
            try:
                content = file_path.read_text(encoding="utf-8")
                if not content or content.strip() == "":
                    return {}
                data = json.loads(content)
                return data
            except (json.JSONDecodeError, FileNotFoundError):
                return {}

    def _write_json(self, file_path: Path, data: Dict[str, Any]):
        with self._lock:
            tmp = file_path.with_suffix(file_path.suffix + ".tmp")
            tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
            tmp.replace(file_path)

    def load_state(self) -> Dict[str, Any]:
        state = self._read_json(self._data_file)
        return {
            "orders": state.get("orders", []),
            "products": state.get("products", []),
            "config": state.get("config", {})
        }

    def save_state(self, state: Dict[str, Any]):
        if not isinstance(state, dict):
            raise ValueError("Состояние должно быть словарём")
        self._write_json(self._data_file, {
            "orders": state.get("orders", []),
            "products": state.get("products", []),
            "config": state.get("config", {})
        })
        
    def load_orders(self) -> List[Dict]:
        """Загрузить заказы из JSON"""
        state = self.load_state()
        orders = state.get("orders", [])
        if not isinstance(orders, list):
            return []
        return orders

    def save_orders(self, orders: List[Dict]):
        """Сохранить заказы в JSON"""
        state = self.load_state()
        state["orders"] = orders if isinstance(orders, list) else []
        self.save_state(state)

    # ===== КАТАЛОГ =====
    def load_catalog(self) -> Dict[str, Any]:
        """Загрузить каталог из JSON"""
        catalog = self._read_json(self._catalog_file)
        return {
            "products": catalog.get("products", []),
            "services": catalog.get("services", [])
        }

    def save_catalog(self, data: Dict[str, Any]):
        """Сохранить каталог в JSON"""
        self._write_json(self._catalog_file, {
            "products": data.get("products", []),
            "services": data.get("services", [])
        })