"""
Generates a unique name for a temporary variable used
during the Remove Complex Operands phase.
"""
_counter =0
def generate_name(stub):
    global _counter
    name = f"{stub}_{_counter}"
    _counter+=1
    return name
