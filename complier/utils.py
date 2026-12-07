import sys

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

"""
Converts a string into a platform-specific assembly label.

On macOS (darwin), prefixes the label with an underscore, as required
by the platform's assembly naming convention. On other platforms,
returns the label unchanged.

This ensures portability of generated assembly across macOS and Linux.
"""
def generate_labels(stub):
    if sys.platform == "darwin":
        return f"_{stub}"
    return stub
