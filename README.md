# Python-to-x86 Compiler

A compiler that translates a subset of Python-like LVar
programs into x86-64 assembly.

## Overview

Brief explanation of the source language, target architecture,
and compilation pipeline.

## Compiler Pipeline

1. Remove Complex Operands (RCO)
2. Instruction Selection
3. Assign Homes
4. Patch Instructions
5. Prelude and Conclusion

## Example

Input:
    x = 10
    y = x + 20
    print(y)

Output:
    x86-64 assembly

## Implementation Details

Explain the purpose and implementation of each compiler pass.

## Testing

Explain how to run unit tests and end-to-end tests.

## Setup

Installation and execution instructions.

## References

- Essentials of Compilation
