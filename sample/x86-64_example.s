# Sample x86-64 code
#
# In x86-64 assembly, a program can begin with a `main` label followed
# by a sequence of assembly instructions.
# 
# - `main:` is an assembly label that identifies the starting location
#   of the main procedure.
# - `.globl main` is an assembler directive that makes the `main` symbol
#   globally visible so that the linker can reference it.
# 
# macOS prefixes C linker symbols with `_`, so `main` must be defined as `_main`.

# Whenever a function is called, it needs some memory to store the exact data like local var,
# return address, caller's base pointer etc. So the portion of stack which is decicated to any
# particluar function call is called stack frame.

# The answer should be store in rax

.globl _main

_main:
    # Save the previous caller's base pointer on the stack
    # so it can be restored when main returns.
    pushq %rbp

    # Set main's base pointer to the current stack pointer.
    # rbp now acts as a stable reference for main's stack frame.
    movq %rsp, %rbp

    # Call calc:
    # Automatically pushes the return address onto the stack
    # and transfers execution to calc.
    callq calc

    # Restore the previous caller's base pointer.
    popq %rbp

    # Pop the return address and return to the caller.
    retq


calc:
    # Save main's base pointer on the stack.
    # calc needs to preserve it before establishing its own.
    pushq %rbp

    # Establish calc's own base pointer.
    # rbp now provides a stable reference to calc's stack frame.
    movq %rsp, %rbp

    # Reserve 24 bytes on the stack for three 8-byte variables:
    # x, y and z.
    subq $24, %rsp

    # Store x = 10 at rbp - 8.
    movq $10, -8(%rbp)

    # Store y = 20 at rbp - 16.
    movq $20, -16(%rbp)

    # Load x into rax.
    movq -8(%rbp), %rax

    # Add y to rax. Result = 30.
    addq -16(%rbp), %rax

    # Store the result (z = 30) at rbp - 24.
    movq %rax, -24(%rbp)

    # Load z into rax as the function's return value.
    # This load is redundant here because rax already contains 30.
    movq -24(%rbp), %rax

    # Restore rsp and the caller's rbp.
    # Effectively equivalent to:
    # movq %rbp, %rsp
    # popq %rbp
    leave

    # Return to main using the return address saved by callq.
    # The return value remains in rax.
    retq

# Steps to execute x86-64 in mac
# clang -arch x86_64 -o main /path/to/code.s
# arch -x86_64 ./main
# echo $?
