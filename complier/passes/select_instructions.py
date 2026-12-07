from complier.ast import *
from complier.x86_ast import *
from complier.utils import generate_labels

"""
Instruction Selection pass for the LVar compiler.

This pass transforms the LVar Abstract Syntax Tree (AST) into an x86-64
intermediate representation (IR).

It translates high-level operations such as assignments, arithmetic
expressions, unary operations, and function calls into their corresponding
x86-64 intermediate instructions.

The generated instructions use Variable operands instead of physical
registers or stack locations. These variables are mapped to their
corresponding registers and stack locations in the subsequent passes.

Example:
    Input:
        x = 10
        y = x + 20
        print(y)

    Output:
        movq $10, x
        movq x, y
        addq $20, y
        movq y, %rdi
        callq print_int

Input:
    An LVar AST after the Remove Complex Operands (RCO) transformation.

Output:
    An X86Program containing the selected x86-64 intermediate instructions.
"""


class SelectInstructions:

    def select_arg(self, arg):
        """
        Converts an atomic LVar expression into an x86 operand.
        Args:
            arg: An atomic expression (Name or Constant).
        Returns:
            An x86 operand:
                Name     -> Variable
                Constant -> Immediate
        """
        match arg:
            case Name(name):
                return Variable(name)
            case Constant(value):
                return Immediate(value)

    def select_stmt(self, stmt):
        """
        Translates an LVar statement into a sequence of x86 intermediate instructions.
        Args:
            stmt: An LVar AST statement.
        Returns:
            A list of x86 instructions representing the statement.
        """
        match stmt:

            # x = constant
            case Assign(Name(var), Constant(value)):
                return [
                    Instr('movq', [Immediate(value), Variable(var)])
                ]
            # x = y
            case Assign(Name(var1), Name(var2)):
                return [
                    Instr('movq', [Variable(var2), Variable(var1)])
                ]
            # x = a + b
            case Assign(Name(var), BinaryOp(left, Add(), right)):
                match (left, right):

                    # x = a + x
                    case (_, Name(name)) if name == var:
                        return [
                            Instr('addq', [self.select_arg(left), Variable(var)])
                        ]

                    # x = x + b
                    case (Name(name), _) if name == var:
                        return [
                            Instr('addq', [self.select_arg(right), Variable(var)])
                        ]

                    # x = a + b
                    case _:
                        return [
                            Instr('movq', [self.select_arg(left), Variable(var)]),
                            Instr('addq', [self.select_arg(right), Variable(var)])
                        ]
            # x = a - b
            case Assign(Name(var), BinaryOp(left, Sub(), right)):
                match (left, right):
                    # x = x - a
                    case (Name(name), _) if name == var:
                        return [
                            Instr('subq', [self.select_arg(right), Variable(var)])
                        ]
                    # x = a - x
                    case (_, Name(name)) if name == var:
                        return [
                            Instr('negq', [Variable(var)]),
                            Instr('addq', [self.select_arg(left), Variable(var)])
                        ]
                    # x = a - b
                    case _:
                        return [
                            Instr('movq', [self.select_arg(left), Variable(var)]),
                            Instr('subq', [self.select_arg(right), Variable(var)])
                        ]
            # x = -a
            case Assign(Name(var), UnaryOp(USub(), operand)):
                return [
                    Instr('movq', [self.select_arg(operand), Variable(var)]),
                    Instr('negq', [Variable(var)])
                ]
            # x = input_int()
            case Assign(Name(var), Call(Name('input_int'), [])):
                return [
                    Callq(generate_labels('read_int'), 0),
                    Instr('movq', [Reg('rax'), Variable(var)])
                ]
            # print(x)
            case Expr(Call(Name('print'), [expr])):
                return [
                    Instr('movq', [self.select_arg(expr), Reg('rdi')]),
                    Callq(generate_labels('print_int'), 1)
                ]

    def select_instructions(self, program):
        """
        Translates an entire LVar module into an X86Program.

        Iterates over the statements in the input module, selects
        instructions for each statement, and combines them into
        a single x86 program.

        Args:
            program: An LVar Module AST.

        Returns:
            An X86Program containing the selected instructions.
        """
        match program:
            case Module(body):
                instructions = []
                for stmt in body:
                    instructions.extend(self.select_stmt(stmt))
                return X86Program(instructions)
