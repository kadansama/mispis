import threading
import time
from typing import List
from models.task import Task, TaskStatus
from services.logger_service import LoggerService

class AsyncTaskProcessor:
    def __init__(self, logger: LoggerService):
        self._logger = logger
        self._threads: List[threading.Thread] = []

    def _process_task(self, task: Task, duration: float = 2.0):
        self._logger.log(f"Начата задача: {task.name}")
        time.sleep(duration)  # имитация работы
        task.complete()
        self._logger.log(f"Завершена задача: {task.name}")

    def run_tasks(self, tasks: List[Task], duration: float = 2.0):
        self._threads = []
        for task in tasks:
            t = threading.Thread(target=self._process_task, args=(task, duration))
            t.start()
            self._threads.append(t)

    def wait_for_completion(self):
        for t in self._threads:
            t.join()
        self._logger.log("Все задачи завершены")