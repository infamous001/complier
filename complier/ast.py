"""
Abstract Syntax Tree (AST) definitions for the LVar programming language.
This module defines the AST nodes used to represent LVar programs, including expressions, statements, and modules.
The AST is used as the intermediate representation throughout the compiler pipeline.
"""

"""
Grammer of input langauge
atm  ::= Constant (int) | Name (var)
exp  ::= atm | Call (Name('input_int'), []) | Unary0p (USub (), atm) | BinOp (atm, Add (), atm) | BinOp (atm, Sub () ,atm)
stmt ::= Expr (Call (Name ('print'), [atm])) | Expr (exp) | Assign ( [Name(var)], exp)
Lvar ::= Module (stmt*)
"""

class Constant:
    __match_args__ = ("value",)
    def __init__(self,value):
        self.value=value
    def __repr__(self):
        return f"Constant:{self.value}"
    def __eq__(self, other):
        return isinstance(other, Constant) and self.value == other.value

class Call:
    __match_args__ = ("func","args")
    def __init__(self,func,args):
        self.func=func
        self.args=args
    def __repr__(self):
        return f"Call({self.func},{self.args})"
    def __eq__(self, other):
        return isinstance(other,Call) and self.func == other.func and self.args == other.args

class Name:
    __match_args__ = ("id",)
    def __init__(self,id):
        self.id=id
    def __repr__(self):
        return f"Name({self.id})"
    def __eq__(self, other):
        return isinstance(other,Name) and self.id == other.id

class UnaryOp:
    __match_args__ = ("op","operand")
    def __init__(self,op,operand):
        self.op = op
        self.operand = operand
    def __repr__(self):
        return f"UnaryOp({self.op},{self.operand})"
    def __eq__(self, other):
        return isinstance(other,UnaryOp) and self.op == other.op and self.operand == other.operand

class BinaryOp:
    __match_args__ = ("left","op","right")
    def __init__(self,left,op,right):
        self.left = left
        self.right = right
        self.op = op
    def __repr__ (self):
        return f"BinaryOp({self.left},{self.op},{self.right})"
    def __eq__(self, other):
        return isinstance(other,BinaryOp) and self.left == other.right and self.op == other.op and self.right == other.right

class Assign:
    __match_args__ = ("var","value")
    def __init__(self,var,value):
        self.var=var
        self.value=value
    def __repr__(self) :
        return f"Assign({self.var},{self.value})"
    def __eq__(self, other):
        return isinstance(other,Assign) and self.var == other.var and self.value == other.value

class Expr:
    __match_args__ = ("expr",)
    def __init__(self, expr):
        self.expr = expr
    def __repr__(self):
        return f"Expr({self.expr})"
    def __eq__(self, other):
        return isinstance(other,Expr) and self.expr == other.expr

class Stmt:
    __match_args__ = ("stmt",)
    def __init__(self, stmt):
        self.stmt = stmt
    def __repr__(self):
        return f"Stmt({self.stmt})"
    def __eq__(self, other):
        return isinstance(other,Stmt) and self.stmt == other.stmt

class Module:
    __match_args__ = ("prog",)
    def __init__(self, prog):
        self.prog = prog
    def __repr__(self):
        return f"Module({self.prog})"
    def __eq__(self, other):
        return isinstance(other,Module) and self.prog == other.prog

class USub:
    def __repr__(self):
        return "USub()"
    def __eq__(self, other):
        return isinstance(other,USub)

class Sub:
    def __repr__(self):
        return "Sub()"
    def __eq__(self, other):
        return isinstance(other,Sub)

class Add:
    def __repr__(self):
        return "Add()"
    def __eq__(self, other):
        return isinstance(other,Add)