from typing import Generator
from json import loads

class GeneratorField:
  def __init__(self, gen: Generator, field: str) -> None:
    self.gen = gen
    self.field = field


  class Iterator:
    def __init__(self, gen: Generator, field: str) -> None:
      self.gen = gen()
      self.field = field

    def __iter__(self):
      return self

    def __next__(self):
      while True:
        line = next(self.gen)
        dict_data = loads(line)
        if self.field in dict_data:
          return dict_data[self.field]
        
  def __iter__(self):
    return GeneratorField.Iterator(self.gen, self.field)
