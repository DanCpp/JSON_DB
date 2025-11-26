from dataclasses import dataclass
from parser import Parser

from interfaces import create_from_json


@dataclass(frozen=True)
class DataBase:
  file: str
  
  def handle_request(self, request: str):
    Parser.db = self.file
    dictionary = Parser.parse(request)
    source = dictionary["source"]
    condition = dictionary["condition"]
    save_alias = dictionary["save_alias"]
    def generator():
      nonlocal dictionary
      if source:
        for line in Parser.aliases[source]:
          if condition(line.to_json()):
            yield line
      else:
        with open(self.file, 'r', encoding='utf-8') as f:
          for line in f:
            if condition(line.strip()):
              yield create_from_json(line.strip())

    if save_alias:
      Parser.aliases[save_alias] = generator()
    else:
      return generator()


if __name__ == "__main__":
  db = DataBase("tests/16/16.db")
  gen = db.handle_request('get records where group in (get records where name is "Иванов И. Е.").groups')
  for record in gen:
    print(record)