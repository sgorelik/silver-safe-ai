class Singleton:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.value = 0
        return cls._instance

a = Singleton()
b = Singleton()
a.value = 42
print(b.value)
print(a is b)
