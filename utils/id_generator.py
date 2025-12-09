import uuid

def generate_id() -> str:
    return str(uuid.uuid4())

def generate_numeric_id() -> int:
    return int(uuid.uuid4().int % (10 ** 10))
