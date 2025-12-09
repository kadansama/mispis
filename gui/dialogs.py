import tkinter as tk
from tkinter import simpledialog, messagebox

def alert(message: str, title: str = "Информация", parent: tk.Widget = None):
    """Показать алерт, остаётся на переднем плане"""
    if parent:
        messagebox.showinfo(title, message, parent=parent)
    else:
        messagebox.showinfo(title, message)

def confirm(message: str, title: str = "Подтвердить", parent: tk.Widget = None) -> bool:
    """Показать диалог подтверждения"""
    if parent:
        return messagebox.askyesno(title, message, parent=parent)
    else:
        return messagebox.askyesno(title, message)

def input_dialog(prompt: str, title: str = "Ввод") -> str:
    """Устаревшая функция (без parent)"""
    return simpledialog.askstring(title, prompt)

def input_dialog_modal(parent: tk.Widget, prompt: str, title: str = "Ввод") -> str:
    """Показать диалог ввода с правильным parent окном (остаётся на переднем плане и модальный)"""
    dialog = _InputDialog(parent, title, prompt)
    return dialog.result

class _InputDialog(simpledialog.Dialog):
    """Кастомный диалог ввода для лучшего контроля"""
    def __init__(self, parent, title, prompt):
        self.prompt = prompt
        self.result = None
        super().__init__(parent, title=title)

    def body(self, master):
        """Создание тела диалога"""
        tk.Label(master, text=self.prompt).pack(padx=5, pady=5)
        self.entry = tk.Entry(master, width=40)
        self.entry.pack(padx=5, pady=5)
        self.entry.focus_set()
        return self.entry

    def validate(self):
        """Валидация (всегда истина)"""
        return True

    def apply(self):
        """Получить результат"""
        self.result = self.entry.get()