from complier.x86_ast import *

"""
Patch Instructions pass for the LVar compiler.

Transforms x86 instructions to satisfy operand restrictions:
- An instruction cannot have two memory operands.
- A large immediate cannot be used directly with a memory operand.

The pass uses rax as a temporary register to resolve these restrictions.

Example:
    Input:
        movq -8(%rbp), -16(%rbp)

    Output:
        movq -8(%rbp), %rax
        movq %rax, -16(%rbp)

    Input:
        movq $10000000000, -8(%rbp)

    Output:
        movq $10000000000, %rax
        movq %rax, -8(%rbp)
"""

class PatchInstructions:
    """
    Rewrites invalid x86 instructions using the rax scratch register.
    """

    def patch_instr(self, instr):
        """Patch instructions that violate x86 operand restrictions."""
        match instr:

            # Memory-to-memory operation
            case Instr(op, [Deref(base1, offset1), Deref(base2, offset2)]):
                return [
                    Instr("movq", [Deref(base1, offset1),Reg("rax")]),
                    Instr(op, [Reg("rax"),Deref(base2, offset2)])
                ]
            # Large immediate-to-memory operation
            case Instr(op, [Immediate(num), Deref(base, offset)]) if num > 2**16:
                return [
                    Instr("movq", [Immediate(num),Reg("rax")]),
                    Instr(op, [Reg("rax"),Deref(base, offset)])
                ]
            case _:
                return [instr]

    def patch_module(self, p):
        """Apply instruction patching throughout the x86 program."""
        match p:
            case X86Program(prog):
                new_prog = []
                for instr in prog:
                    new_prog.extend(self.patch_instr(instr))
                return X86Program(new_prog)
