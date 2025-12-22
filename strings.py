def is_range_balanced(start: int, end: int, sequence: str) -> bool:
  balance = 0
  for char in sequence[start:end]:
    if char == '(':
      balance += 1
    elif char == ')':
      balance -= 1
      
    if balance < 0:
      return False
          
  return balance == 0

def remove_leading(sequence: str, substring: str) -> str:
  if sequence.startswith(substring):
    return sequence[len(substring):]
  return sequence

def remove_trailing(sequence: str, substring: str) -> str:
  if sequence.endswith(substring):
    return sequence[:-len(substring)]
  return sequence

def remove_surrounding(sequence: str, sub_left: str, sub_right: str) -> str:
  sequence = remove_leading(sequence, sub_left)
  sequence = remove_trailing(sequence, sub_right)
  return sequence

def get_range(start: int, end: int, sequence: str) -> str:
  return sequence[start:end]

def remove_args(sequence: str, *args) -> str:
  for arg in args:
    sequence = sequence.replace(arg, '')
  return sequence