from .enums import TaskStatus

class Task:
    def __init__(self, name: str, status: TaskStatus = TaskStatus.PENDING):
        self._name = name
        self._status = status

    @property
    def name(self):
        return self._name

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value: TaskStatus):
        if not isinstance(value, TaskStatus):
            raise ValueError("Статус должен быть перечислением TaskStatus")
        self._status = value

    def complete(self):
        self._status = TaskStatus.DONE

    def __repr__(self):
        return f"<Task {self._name} [{self._status.value}]>"
