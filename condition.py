from json import loads
from generator import GeneratorField
from typing import Iterable

class Condition:
  def __init__(self, type: str):
    self.condition_type = type


class SimpleCondition(Condition):
  def __init__(self, field: str, operator: str, value: str | GeneratorField):
    super().__init__("simple")
    self.field = field
    self.operator = operator.lower().strip()
    self.value = value if isinstance(value, str) else None
    self.generator = value if isinstance(value, GeneratorField) else None
    if self.operator == "in" and self.value is not None:
      self.value = [v.strip() for v in value.split(",")]

  def _check_value_in_generator(self, field) -> bool:
    for gen_value in self.generator:
      if isinstance(gen_value, Iterable):
        if field in gen_value:
          return True
      else:
        if field == gen_value:
          return True
    return False

  def __call__(self, dict_json: str) -> bool:
    dict_data: dict = loads(dict_json)
    match self.operator:
      case 'is set':
        return self.field in dict_data.keys()
      case 'is':
        return self.field in dict_data.keys() and str(dict_data[self.field]) == self.value
      case 'in':
        if self.generator is not None:
          return self.field in dict_data.keys() and self._check_value_in_generator(dict_data[self.field])
        return self.field in dict_data.keys() and str(dict_data[self.field]) in self.value
      case 'contains':
        return self.field in dict_data.keys() and self.value in str(dict_data[self.field])
      case _:
        raise ValueError(f"Unknown operator {self.operator}")

class AlwaysTrueCondition(Condition):
  def __init__(self):
    super().__init__("always_true")

  def __call__(self, *args) -> bool:
    return True

class LogicalCondition(Condition):
  def __init__(self, operator: str, left: Condition, right: Condition):
    super().__init__("logical")
    self.operator = operator.upper().strip()
    self.left = left
    self.right = right

  def __call__(self, dict_json: str) -> bool:
    match self.operator:
      case 'AND':
        return self.left(dict_json) and self.right(dict_json)
      case 'OR':
        return self.left(dict_json) or self.right(dict_json)
      case _:
        raise ValueError(f"Unknown logical operator {self.operator}")