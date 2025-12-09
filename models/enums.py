from enum import Enum

class OrderStatus(Enum):
    NEW = "new"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class TaskStatus(Enum):
    PENDING = "pending"
    DONE = "done"
