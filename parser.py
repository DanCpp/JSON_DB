from typing import Optional, Tuple, Dict, Any
from condition import Condition, LogicalCondition, SimpleCondition, AlwaysTrueCondition
from regex_patterns import and_or, general_condition, is_set
from strings import remove_leading, is_range_balanced, get_range, remove_surrounding, remove_args
from generator import GeneratorField
from aliases import Aliases
import re



class Parser:
  db: str = ""

  @staticmethod
  def _get_source(data: str) -> (Optional[str], str):
    source_alias = None
    if data.startswith("from"):
      parts = remove_leading(data, "from").strip().split(maxsplit=1)
      if len(parts) < 1:
        raise ValueError("Invalid request.")
      source_alias = parts[0]
      data = parts[1].strip() if len(parts) > 1 else ""
    if source_alias and not Aliases.has_alias(source_alias):
      raise ValueError(f"Unknown alias")
    return source_alias, data
  
  @staticmethod
  def _get_save(condition_str: str) -> (Optional[str], str):
    save_alias = None
    if condition_str.endswith("as"):
      raise ValueError("Invalid request")
    if "as " in condition_str:
      parts = condition_str.rsplit("as ", maxsplit=1)
      condition_str = parts[0].strip()
      save_alias = parts[1].strip()
      if not save_alias:
        raise ValueError("Invalid request.")
    return save_alias, condition_str

  @staticmethod
  def parse(data: str) -> Dict[str, Any]:
    data = data.strip()

    if not is_range_balanced(0, len(data), data):
      raise ValueError("Unbalanced parentheses in request.")
    
    if not data.startswith("get records"): 
      raise ValueError("Invalid request")
    
    data = remove_leading(data, "get records").strip()
    
    source_alias, data = Parser._get_source(data)
        
    condition_str = ""
    if data.startswith("where"):
      condition_str = remove_leading(data, "where").strip()
    else:
      condition_str = data.strip()
        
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
    
    request_end = None
    for end in range(len(data)):
      if is_range_balanced(0, end + 1, data):
        request_end = end
        break
    
    if request_end is None:
      return None 

    if request_end + 1 >= len(data) or data[request_end + 1] != '.':
      return None

    request_content = get_range(1, request_end, data).strip()
    
    field_path = get_range(request_end + 2, len(data), data).strip()

    alias_dict = Parser.parse(request_content)
    source = alias_dict["source"]
    in_cond = alias_dict["condition"]
    save_alias = alias_dict["save_alias"]
    if source and not Aliases.has_alias(source):
      raise ValueError(f"Unknown alias")

    def _in_generator():
      nonlocal in_cond, field_path, source, save_alias
      gen = Aliases.get_alias(source)
      if gen:
        for line in gen():
          if in_cond(line.strip()):
            yield line.strip()
      else:
        with open(Parser.db, 'r', encoding='utf-8') as f:
          for line in f:
            if in_cond(line.strip()):
              yield line.strip()

      if source:
        Aliases.append_alias(source, _in_generator)

    return GeneratorField(_in_generator, field_path)
  
  @staticmethod
  def _parse_value(value_str: str):
    value_str = value_str.strip()
    if value_str.startswith('{') and value_str.endswith('}'):
      value_str = remove_surrounding(value_str, '{', '}').strip()
    return remove_args(value_str, '\"', "\'")

  @staticmethod
  def _parse_simple_condition(simple_condition_str: str) -> SimpleCondition:
    match_is_set = re.match(is_set, simple_condition_str)
    if match_is_set:
      return SimpleCondition(match_is_set.group(1), "is set", None)
    match_general = re.match(general_condition, simple_condition_str)
    if match_general:
      field = match_general.group(1)
      operator = match_general.group(2)
      value = Parser._parse_multi_request(match_general.group(3).strip())
      if value is None:
        value = Parser._parse_value(match_general.group(3).strip())

      return SimpleCondition(field, operator, value)

    raise ValueError(f"Unknown condition")

  @staticmethod
  def _find_root(condition_str: str) -> Optional[Tuple[str, int, int]]:
    op_regex = re.compile(and_or)
    
    for match in op_regex.finditer(condition_str):
      op_start = match.start()
      
      if is_range_balanced(0, op_start, condition_str):
        operator = match.group(1).upper()
        op_len = len(match.group(0))
        return (operator, op_start, op_len)
            
    return None


  @staticmethod
  def _parse_condition(condition_string: str) -> Condition:
    condition_string = condition_string.strip()
    
    if not condition_string:
      raise ValueError("Empty condition string.")
    while condition_string.startswith('(') and condition_string.endswith(')'):
      condition_string = remove_surrounding(condition_string, '(', ')').strip()
    root = Parser._find_root(condition_string)
    
    if root:
      operator, index, op_len = root
      left_part = get_range(0, index, condition_string).strip()
      right_part = get_range(index + op_len, len(condition_string), condition_string).strip()

      left_operand = Parser._parse_condition(left_part)
      right_operand = Parser._parse_condition(right_part)
        
      return LogicalCondition(operator, left_operand, right_operand)
    
    return Parser._parse_simple_condition(condition_string)
