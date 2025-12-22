from dataclasses import dataclass
from parser import Parser
from aliases import Aliases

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
      nonlocal condition, save_alias, source
      gen = Aliases.get_alias(source)
      if gen:
        for line in gen():
          line = line.strip()
          if condition(line):
            if save_alias:
              yield line
            else:
              yield create_from_json(line)
      else:
        with open(self.file, 'r', encoding='utf-8') as f:
          for line in f:
            line = line.strip()
            if condition(line):
              if save_alias:
                yield line
              else:
                yield create_from_json(line)
      if save_alias:
        Aliases.append_alias(save_alias, generator, source)

    Aliases.append_alias(save_alias, generator, source)
    if not save_alias:
      return generator()


if __name__ == "__main__":
  db = DataBase("tests/16/16.db")
  gen = db.handle_request('get records where group in (get records where name is "Иванов И. Е.").groups')
  for record in gen:
    print(record)