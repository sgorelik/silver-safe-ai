from dataclasses import dataclass, field
from typing import List

@dataclass
class Student:
    name: str
    age: int
    grades: List[float] = field(default_factory=list)

    def average(self):
        return sum(self.grades) / len(self.grades) if self.grades else 0.0

    def __str__(self):
        return f"{self.name} (age {self.age}), avg grade: {self.average():.1f}"

s = Student("Alice", 20, [88.5, 92.0, 79.5])
print(s)
