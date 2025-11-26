from typing import Optional, Tuple, Dict, Any
from condition import Condition, LogicalCondition, SimpleCondition, AlwaysTrueCondition
import re
from json import loads
from interfaces import Person, Student, Teacher, AssistantStudent


class Parser:
  db: str = ""
  aliases: dict = {}

  @staticmethod
  def _get_source(data: str) -> (Optional[str], str):
    source_alias = None
    if data.startswith("from"):
      parts = data[len("from"):].strip().split(maxsplit=1)
      if len(parts) < 1:
        raise ValueError("Invalid request.")
      source_alias = parts[0]
      data = parts[1].strip() if len(parts) > 1 else ""
    if source_alias and source_alias not in Parser.aliases:
      raise ValueError(f"Unknown alias")
    return source_alias, data
  
  @staticmethod
  def _get_save(condition_str: str) -> (Optional[str], str):
    save_alias = None
    if condition_str.endswith("as"):
      raise ValueError("Invalid request")
    if " as " in condition_str:
      parts = condition_str.rsplit(" as ", maxsplit=1)
      condition_str = parts[0].strip()
      save_alias = parts[1].strip()
      if not save_alias:
        raise ValueError("Invalid request.")
    return save_alias, condition_str

  @staticmethod
  def parse(data: str) -> Dict[str, Any]:
    data = data.strip()
    
    if not data.startswith("get records"): 
      raise ValueError("Invalid request")
    
    data = data[len("get records"):].strip()
    
    source_alias, data = Parser._get_source(data)
        
    condition_str = ""
    if data.startswith("where"):
      condition_str = data[len("where"):].strip()
    elif data:
      raise ValueError("Invalid request")
        
    save_alias, condition_str = Parser._get_save(condition_str)
    
    if not condition_str:
      condition_tree = AlwaysTrueCondition()
    else:
      condition_tree = Parser._parse_condition(condition_str)

    return {
      "source": source_alias,  
      "condition": condition_tree,
      "save_alias": save_alias
    }

  @staticmethod
  def _parse_multi_request(data: str):
    data = data.strip()
    if not data.startswith('('):
      return None
    
    balance = 1
    request_end = -1
    for i, char in enumerate(data[1:]):
      if char == '(':
        balance += 1
      elif char == ')':
        balance -= 1
        
      if balance == 0:
        request_end = i + 1
        break
    
    if request_end == -1:
      return None 

    if request_end + 1 >= len(data) or data[request_end + 1] != '.':
      return None

    request_content = data[1:request_end].strip()
    
    field_path = data[request_end + 2:].strip()

    alias_dict = Parser.parse(request_content)
    source = alias_dict["source"]
    in_cond = alias_dict["condition"]
    values = []
    if source and source not in Parser.aliases:
      raise ValueError(f"Unknown alias")

    if source:
      for line in Parser.aliases[source]:
        if in_cond(line.to_json()):
          dict_data = loads(line.to_json())
          if field_path in dict_data:
            values.append(str(dict_data[field_path]).replace('[', '').replace(']', ''))
    else:
      with open(Parser.db, 'r', encoding='utf-8') as f:
        for line in f:
          if in_cond(line.strip()):
            dict_data = loads(line.strip())
            if field_path in dict_data:
              values.append(str(dict_data[field_path]).replace('[', '').replace(']', ''))

    value_str = "{" + ", ".join(values) + "}"
    return value_str


  
  @staticmethod
  def _parse_value(value_str: str):
    value_str = value_str.strip()
    if value_str.startswith('{') and value_str.endswith('}'):
      value_str = value_str[1:-1].strip()
    return value_str.replace('"', '').replace("'", "")

  @staticmethod
  def _parse_simple_condition(simple_condition_str: str) -> SimpleCondition:
    match_is_set = re.match(r'(\w+)\s+is\s+set$', simple_condition_str)
    if match_is_set:
      return SimpleCondition(match_is_set.group(1), "is set", None)
    match_general = re.match(r'(\w+)\s+(is|in|contains)\s+(.+)$', simple_condition_str)
    if match_general:
      field = match_general.group(1)
      operator = match_general.group(2)
      value = Parser._parse_multi_request(match_general.group(3).strip())
      if value is None:
        value = Parser._parse_value(match_general.group(3).strip())
      else:
        value = Parser._parse_value(value)

      return SimpleCondition(field, operator, value)

    raise ValueError(f"Unknown condition")

  @staticmethod
  def _is_balanced(condition_str: str) -> bool:
    if not (condition_str.startswith('(') and condition_str.endswith(')')):
      return False
        
    balance = 0
    for char in condition_str[1:-1]:
      if char == '(':
        balance += 1
      elif char == ')':
        balance -= 1
        
      if balance < 0:
        return False
            
    return balance == 0


  @staticmethod
  def _find_root(condition_str: str) -> Optional[Tuple[str, int, int]]:
    balance = 0
    op_regex = re.compile(r'\s+(and|or)\s+')
    
    for match in op_regex.finditer(condition_str):
      op_start = match.start()
      balance = 0
      for char in condition_str[:op_start]:
        if char == '(': balance += 1
        elif char == ')': balance -= 1
      
      if balance == 0:
        operator = match.group(1).upper()
        op_len = len(match.group(0))
        return (operator, op_start, op_len)
            
    return None


  @staticmethod
  def _parse_condition(condition_string: str) -> Condition:
    condition_string = condition_string.strip()
    
    if not condition_string:
      raise ValueError("Empty condition string.")
    while Parser._is_balanced(condition_string):
      condition_string = condition_string[1:-1].strip()
    root = Parser._find_root(condition_string)
    
    if root:
      operator, index, op_len = root
      left_part = condition_string[:index].strip()
      right_part = condition_string[index + op_len:].strip()

      left_operand = Parser._parse_condition(left_part)
      right_operand = Parser._parse_condition(right_part)
        
      return LogicalCondition(operator, left_operand, right_operand)
    
    return Parser._parse_simple_condition(condition_string)



if __name__ == "__main__":
  test_str = "get records where ((student_id is set and student_id in {1, 2, 12345, 506}) and group is 101)"
  condition = Parser.parse(test_str)

  s = Student.create('{"name": "John Doe", "birthday": "01.01.2000", "id": 1, "department": "CS", "group": 101, "student_id": 12345}')
  t = Teacher.create('{"name": "Bill", "birthday": "02.02.1980", "id": 2, "course": "Math", "groups": [101, 102], "students": [12345, 67890]}')

  print(condition(s.to_json()))
  print(condition(t.to_json()))