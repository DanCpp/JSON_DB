from dataclasses import dataclass
from typing import List
from json import loads


class CreateFromJson:
  @classmethod
  def create(cls, json_str: str):
    return cls(**loads(json_str))

@dataclass(frozen=True)
class Person(CreateFromJson):
  name: str
  birthday: str
  id: int

  def __eq__(self, value) -> bool:
    return value.id == self.id
  
  def __hash__(self):
    return hash(self.id)

  def to_json(self):
    fields = []
    for key, value in self.__dict__.items():
      if isinstance(value, str):
        fields.append(f'"{key}": "{value}"')
      else:
        fields.append(f'"{key}": {value}')
    json_str = '{' + ', '.join(fields) + '}'
    return json_str
      


@dataclass(frozen=True)
class Student(Person, CreateFromJson):
  department: str
  group: int
  student_id: int

  def __str__(self):
    return f'Student {self.name} from group {self.group}, {self.department}'
  
  def __eq__(self, value) -> bool:
    return isinstance(value, Student) and value.student_id == self.student_id \
        and super().__eq__(value)
  
  def __hash__(self):
    return hash(self.student_id) ^ super().__hash__()

@dataclass(frozen=True)
class Teacher(Person, CreateFromJson):
  course: str
  groups: List[int]
  students: List[int]

  def __str__(self):
    return f"Teacher {self.name} on course {self.course}."\
       f" Works with {len(self.groups)} groups and {len(self.students)} students."

  def __eq__(self, value) -> bool:
    return isinstance(value, Teacher) and super().__eq__(value)
  
  def __hash__():
    return super().__hash__()

class AssistantStudent(Student, Teacher, CreateFromJson):

  def __init__(self, name: str, birthday: str, id: int,
                 department: str, group: int, student_id: int,
                 course: str, groups: List[int], students: List[int]):
    object.__setattr__(self, 'name', name)
    object.__setattr__(self, 'birthday', birthday)
    object.__setattr__(self, 'id', id)
    
    object.__setattr__(self, 'department', department)
    object.__setattr__(self, 'group', group)
    object.__setattr__(self, 'student_id', student_id)

    object.__setattr__(self, 'course', course)
    object.__setattr__(self, 'groups', groups)
    object.__setattr__(self, 'students', students)

  def __str__(self):
    return super().__str__() + f". Also teaches {self.course} in {len(self.groups)} groups "\
      f"and mentors {len(self.students)} students."
  
  def __eq__(self, value) -> bool:
    return isinstance(value, AssistantStudent) and Student.__eq__(value)
  
  def __hash__():
    return super().__hash__()
  

def create_from_json(json_str: str) -> Person:
  data = loads(json_str)
  if 'student_id' in data and 'students' in data:
    return AssistantStudent.create(json_str)
  elif 'student_id' in data:
    return Student.create(json_str)
  elif 'students' in data:
    return Teacher.create(json_str)
  else:
    return Person.create(json_str)
  

if __name__ == "__main__":
  a = AssistantStudent.create('{"name": "Alice", "birthday": "03.03.1995", "id": 3, "department": "Math", "group": 201, "student_id": 54321, "course": "Physics", "groups": [201, 202], "students": [11111, 22222]}')
  print(a)