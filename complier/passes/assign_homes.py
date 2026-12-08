from complier.x86_ast import *

"""
Assign Homes pass for the LVar compiler.

Assigns a stack location to each variable in an x86 program, replacing
Variable operands with Deref expressions relative to rbp.

Each variable receives a unique 8-byte stack slot, and repeated
occurrences of a variable reuse its assigned location.

Example:
    Input:
        movq $10, x
        addq y, x

    Output:
        movq $10, -8(%rbp)
        addq -16(%rbp), -8(%rbp)
"""


class AssignHomes:
    """
    Maps variables to stack locations and replaces variable operands
    throughout the x86 program.
    """

    def __init__(self):
        self.mapping = {}
        self.var_counter = 1

    def var_2_home(self, var: Variable):
        """Allocate a stack slot for a variable if one does not exist."""
        if var.var not in self.mapping:
            self.mapping[var.var] = -8 * self.var_counter
            self.var_counter += 1
        return self.mapping[var.var]

    def assign_homes_exp(self, e):
        """Replace a Variable with its assigned stack location."""
        match e:
            case Variable(var):
                offset = self.var_2_home(e)
                return Deref(Reg("rbp"), offset)
            case _:
                return e

    def assign_homes_instr(self, instr):
        """Replace variable operands in an instruction with stack locations."""
        match instr:
            case Instr(op, args):
                new_args = [
                    self.assign_homes_exp(arg)
                    for arg in args
                ]
                return Instr(op, new_args)
            case _:
                return instr

    def assign_homes_module(self, p):
        """Apply Assign Homes to every instruction in the x86 program."""
        match p:
            case X86Program(prog):
                new_prog = [
                    self.assign_homes_instr(instr)
                    for instr in prog
                ]
                return X86Program(new_prog)
