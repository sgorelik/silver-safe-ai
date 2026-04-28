from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self): pass

    @abstractmethod
    def perimeter(self): pass

class Circle(Shape):
    def __init__(self, r):
        self.r = r
    def area(self):
        import math
        return round(math.pi * self.r**2, 2)
    def perimeter(self):
        import math
        return round(2 * math.pi * self.r, 2)

class Rectangle(Shape):
    def __init__(self, w, h):
        self.w, self.h = w, h
    def area(self):
        return self.w * self.h
    def perimeter(self):
        return 2 * (self.w + self.h)

for shape in [Circle(5), Rectangle(4, 6)]:
    print(f"Area: {shape.area()}, Perimeter: {shape.perimeter()}")
