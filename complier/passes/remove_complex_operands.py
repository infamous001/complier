"""
Remove Complex Operands (RCO) pass for the LVar compiler.
This pass transforms LVar programs so that complex expressions are decomposed into simpler expressions using temporary variables.
The transformation ensures that operations receive atomic operands (variables or integer constants), while preserving the original
program's evaluation order and semantics.

Example:
    Input:
        x = (a + b) * (c - d)
    Output:
        tmp1 = a + b
        tmp2 = c - d
        x = tmp1 * tmp2

Input:
    An LVar AST containing potentially complex expressions.
Output:
    A transformed LVar AST with complex operands removed.
"""

from complier.ast import * 
from complier.utils import generate_name

class RemoveComplexOperands:
    """
    Simplifies an expression by introducing temporary variables for complex subexpressions when needed.
    Param need_atomic determines whether the returned expression must be atomic (a variable or integer).

        If True, The expression must become a variable or integer.
        If it is complex, introduce a temporary variable.

        If False, the expression can remain complex, but its
        subexpressions are simplified when necessary.

        Returns:
            A pair containing:
            1. The transformed expression.
            2. A list of (temporary variable, initializing expression) pairs for the required temporary assignments.
    """
    def rco_exp(self, e , need_atomic):
        match e:
            case Constant(value):
                return [ e , [] ]
            case Name(id):
                return [ e , [] ]
            case BinaryOp(e1, Add(), e2):
                left,left_temps = self.rco_exp(e1,True)
                right, right_temps = self.rco_exp(e2,True)
                temps = left_temps + right_temps
                new_expr = BinaryOp(left,Add(),right)
                if need_atomic:
                    temp_var = generate_name("tmp")
                    temps.append(
                         Assign(Name(temp_var),new_expr)
                    )
                    return (
                        Name(temp_var),
                        temps
                    )
                else :
                    return (
                        new_expr,
                        temps
                    )
            case BinaryOp(e1,Sub(),e2):
                left,left_temps = self.rco_exp(e1,True)
                right, right_temps = self.rco_exp(e2,True)
                temps = left_temps + right_temps
                new_expr = BinaryOp(left,Sub(),right)
                if need_atomic:
                    temp_var = generate_name("tmp")
                    temps.append(
                         Assign(Name(temp_var),new_expr)
                    )
                    return (
                        Name(temp_var),
                        temps
                    )
                else :
                    return (
                        new_expr,
                        temps
                    )
            case UnaryOp(USub(),e1):
                operand, operand_temps = self.rco_exp(e1,True)
                new_expr = UnaryOp(USub(),operand)
                if need_atomic:
                    temp_var = generate_name("tmp")
                    operand_temps.append(
                         Assign(Name(temp_var),new_expr)
                    )
                    return (
                        Name(temp_var),
                        operand_temps
                    )
                else :
                    return (
                        new_expr,
                        operand_temps
                    )
            case Call(Name('input_int'), []):
                if need_atomic:
                    temp_var = generate_name("tmp")
                    return (
                        Name(temp_var),
                        [
                            Assign(
                                Name(temp_var),
                                e
                            )
                        ]
                    )
                else:
                    return (e, [])
    def rco_stmt(self,s):
        """
        Simplifies a statement by introducing temporary variables
        for complex expressions.
        """
        match s:
            case Assign(Name(id), e1):
                """
                Assignment statement: x = e1
                need_atomic=False because the right-hand side of an assignment is allowed to remain a complex expression.
                However, its operands must be atomic. For example:
                    x = (a + b) - c
                becomes:
                    tmp_0 = a + b
                    x = tmp_0 - c
                The outer subtraction remains, but its operands are now atomic.
                """
                expr, temps = self.rco_exp(e1, False)
                new_stmt = Assign(Name(id), expr)
                temps.append(new_stmt)
                return temps
            case Expr(Call(Name("print"), [e1])):
                """
                Print statement: print(e1)
                need_atomic=True because function call arguments must be atomic expressions.
                For example:
                    print((a + b) - c)
                becomes:
                    tmp_0 = a + b
                    tmp_1 = tmp_0 - c
                    print(tmp_1)
                The argument passed to print is now atomic.
                """
                expr, temps = self.rco_exp(e1, True)
                new_stmt = Expr(
                    Call(Name("print"), [expr])
                )
                temps.append(new_stmt)
                return temps
            case Expr(e1):
                """
                General expression statement: e1
                need_atomic=True because the entire expression must be reduced to an atomic expression.
                For example:
                    (a + b) - c
                becomes:
                    tmp_0 = a + b
                    tmp_1 = tmp_0 - c
                    tmp_1
                This also preserves expressions with side effects, such as input_int(), by extracting them into temporary assignments.
                """
                expr, temps = self.rco_exp(e1, True)
                new_stmt = Expr(expr)
                temps.append(new_stmt)
                return temps
    def rco_module(self, p):
        match p:
            case Module(prog):
                new_prog = []
                for stmt in prog:
                    new_prog.extend(self.rco_stmt(stmt))
        return Module(new_prog)





