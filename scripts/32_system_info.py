import platform, os

print("OS:", platform.system(), platform.release())
print("Machine:", platform.machine())
print("Processor:", platform.processor())
print("Python:", platform.python_version())
print("CWD:", os.getcwd())
