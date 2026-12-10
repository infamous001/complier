from complier.ast import *

"""
An interpreter is a program that executes another program directly, 
without first compiling it into machine code. It takes the program 
as input, evaluates its instructions according to the language's semantics, 
and performs the corresponding operations.
"""

class LvarInterpreter:
    """
    Interprets an Lvar AST by evaluating expressions
    and executing statements.
    """
    def __init__(self):
        # Stores variable names and their values.
        self.env = {}

    def interpret_exp(self, e):
        match e:
            case Name(var):
                return self.env[var]
            case Constant(value):
                return value
            case UnaryOp(USub(), exp):
                return -1 * self.interpret_exp(exp)
            case BinaryOp(left, Add(), right):
                l = self.interpret_exp(left)
                r = self.interpret_exp(right)
                return l + r
            case BinaryOp(left, Sub(), right):
                l = self.interpret_exp(left)
                r = self.interpret_exp(right)
                return l - r
            case Call(Name("input_int"), []):
                return int(input())
            case _:
                raise NotImplementedError(f"Unsupported expression: {e}")

    def interpret_stmt(self, s):
        match s:
            case Expr(Call(Name("print"), [exp])):
                print(self.interpret_exp(exp))
            case Assign([Name(var)], exp):
                self.env[var] = self.interpret_exp(exp)
            case Expr(exp):
                self.interpret_exp(exp)
            case _:
                raise NotImplementedError(f"Unsupported statement: {s}")

    def interpret_prog(self, p):
        match p:
            case Module(prog):
                for s in prog:
                    self.interpret_stmt(s)
            case _:
                raise NotImplementedError(f"Unsupported program: {p}")

if __name__ == "__main__":
    prog = Module([
        Assign([Name("x")], Constant(10)),
        Assign([Name("y")], Constant(20)),
        Assign([Name("z")], BinaryOp(Name("x"), Add(), Name("y"))),
        Expr(Call(Name("print"), [Name("z")]))
    ])
    interpreter = LvarInterpreter()
    interpreter.interpret_prog(prog)
