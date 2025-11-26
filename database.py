import io
import sys
from typing import TextIO

from database_class import DataBase

def solution(requests: TextIO, db_name: str, output: TextIO) -> None:
    db = DataBase(db_name)
    for request in requests:
        request = request.strip()
        if not request:
            continue
        gen = db.handle_request(request)
        if gen is None:
            continue
        for record in gen:
            output.write(str(record) + "\n")


if __name__ == '__main__':
    print("$ ", end="")
    number = 3
    for line in sys.stdin:
        solution(io.StringIO(line.strip()), f"tests/{number}/{number}.db", sys.stdout)