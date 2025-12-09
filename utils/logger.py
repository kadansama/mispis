from services.logger_service import LoggerService

def get_logger(name: str = "app") -> LoggerService:
    return LoggerService()
