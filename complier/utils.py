import sys

_counter = 0
def generate_name(stub):
    global _counter
    name = f"{stub}_{_counter}"
    _counter +=1
    return name