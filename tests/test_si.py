import pytest

from complier import ast
from complier import x86_ast
from complier.passes import select_instructions as si


@pytest.fixture
def compiler():
    return si.SelectInstructions()


@pytest.fixture
def expected_labels(monkeypatch):
    """Keep assembly labels deterministic across platforms."""
    monkeypatch.setattr(si, "generate_labels", lambda name: name)


def test_constant_assignment(compiler, expected_labels):
    program = ast.Module([
        ast.Assign(ast.Name("x"), ast.Constant(10))
    ])

    result = compiler.select_instructions(program)

    expected = x86_ast.X86Program([
        x86_ast.Instr(
            "movq",
            [x86_ast.Immediate(10), x86_ast.Variable("x")]
        )
    ])

    assert result == expected


def test_variable_assignment(compiler, expected_labels):
    program = ast.Module([
        ast.Assign(ast.Name("x"), ast.Name("y"))
    ])

    result = compiler.select_instructions(program)

    expected = x86_ast.X86Program([
        x86_ast.Instr(
            "movq",
            [x86_ast.Variable("y"), x86_ast.Variable("x")]
        )
    ])

    assert result == expected


def test_simple_addition(compiler, expected_labels):
    program = ast.Module([
        ast.Assign(
            ast.Name("x"),
            ast.BinaryOp(
                ast.Name("a"),
                ast.Add(),
                ast.Name("b")
            )
        )
    ])

    result = compiler.select_instructions(program)

    expected = x86_ast.X86Program([
        x86_ast.Instr(
            "movq",
            [x86_ast.Variable("a"), x86_ast.Variable("x")]
        ),
        x86_ast.Instr(
            "addq",
            [x86_ast.Variable("b"), x86_ast.Variable("x")]
        )
    ])

    assert result == expected


def test_addition_with_destination_as_left_operand(compiler, expected_labels):
    # x = x + a
    program = ast.Module([
        ast.Assign(
            ast.Name("x"),
            ast.BinaryOp(
                ast.Name("x"),
                ast.Add(),
                ast.Name("a")
            )
        )
    ])

    result = compiler.select_instructions(program)

    expected = x86_ast.X86Program([
        x86_ast.Instr(
            "addq",
            [x86_ast.Variable("a"), x86_ast.Variable("x")]
        )
    ])

    assert result == expected


def test_addition_with_destination_as_right_operand(compiler, expected_labels):
    # x = a + x
    program = ast.Module([
        ast.Assign(
            ast.Name("x"),
            ast.BinaryOp(
                ast.Name("a"),
                ast.Add(),
                ast.Name("x")
            )
        )
    ])

    result = compiler.select_instructions(program)

    expected = x86_ast.X86Program([
        x86_ast.Instr(
            "addq",
            [x86_ast.Variable("a"), x86_ast.Variable("x")]
        )
    ])

    assert result == expected


def test_simple_subtraction(compiler, expected_labels):
    # x = a - b
    program = ast.Module([
        ast.Assign(
            ast.Name("x"),
            ast.BinaryOp(
                ast.Name("a"),
                ast.Sub(),
                ast.Name("b")
            )
        )
    ])

    result = compiler.select_instructions(program)

    expected = x86_ast.X86Program([
        x86_ast.Instr(
            "movq",
            [x86_ast.Variable("a"), x86_ast.Variable("x")]
        ),
        x86_ast.Instr(
            "subq",
            [x86_ast.Variable("b"), x86_ast.Variable("x")]
        )
    ])

    assert result == expected


def test_subtraction_with_destination_as_left_operand(compiler, expected_labels):
    # x = x - a
    program = ast.Module([
        ast.Assign(
            ast.Name("x"),
            ast.BinaryOp(
                ast.Name("x"),
                ast.Sub(),
                ast.Name("a")
            )
        )
    ])

    result = compiler.select_instructions(program)

    expected = x86_ast.X86Program([
        x86_ast.Instr(
            "subq",
            [x86_ast.Variable("a"), x86_ast.Variable("x")]
        )
    ])

    assert result == expected


def test_subtraction_with_destination_as_right_operand(compiler, expected_labels):
    # x = a - x
    program = ast.Module([
        ast.Assign(
            ast.Name("x"),
            ast.BinaryOp(
                ast.Name("a"),
                ast.Sub(),
                ast.Name("x")
            )
        )
    ])

    result = compiler.select_instructions(program)

    expected = x86_ast.X86Program([
        x86_ast.Instr(
            "negq",
            [x86_ast.Variable("x")]
        ),
        x86_ast.Instr(
            "addq",
            [x86_ast.Variable("a"), x86_ast.Variable("x")]
        )
    ])

    assert result == expected


def test_unary_negation(compiler, expected_labels):
    # x = -a
    program = ast.Module([
        ast.Assign(
            ast.Name("x"),
            ast.UnaryOp(
                ast.USub(),
                ast.Name("a")
            )
        )
    ])

    result = compiler.select_instructions(program)

    expected = x86_ast.X86Program([
        x86_ast.Instr(
            "movq",
            [x86_ast.Variable("a"), x86_ast.Variable("x")]
        ),
        x86_ast.Instr(
            "negq",
            [x86_ast.Variable("x")]
        )
    ])

    assert result == expected

def test_input_int(compiler, expected_labels):
    # x = input_int()
    program = ast.Module([
        ast.Assign(
            ast.Name("x"),
            ast.Call(
                ast.Name("input_int"),
                []
            )
        )
    ])

    result = compiler.select_instructions(program)

    expected = x86_ast.X86Program([
        x86_ast.Callq("read_int", 0),
        x86_ast.Instr(
            "movq",
            [x86_ast.Reg("rax"), x86_ast.Variable("x")]
        )
    ])

    assert result == expected


def test_print_variable(compiler, expected_labels):
    # print(x)
    program = ast.Module([
        ast.Expr(
            ast.Call(
                ast.Name("print"),
                [ast.Name("x")]
            )
        )
    ])

    result = compiler.select_instructions(program)

    expected = x86_ast.X86Program([
        x86_ast.Instr(
            "movq",
            [x86_ast.Variable("x"), x86_ast.Reg("rdi")]
        ),
        x86_ast.Callq("print_int", 1)
    ])

    assert result == expected


def test_print_constant(compiler, expected_labels):
    # print(10)
    program = ast.Module([
        ast.Expr(
            ast.Call(
                ast.Name("print"),
                [ast.Constant(10)]
            )
        )
    ])

    result = compiler.select_instructions(program)

    expected = x86_ast.X86Program([
        x86_ast.Instr(
            "movq",
            [x86_ast.Immediate(10), x86_ast.Reg("rdi")]
        ),
        x86_ast.Callq("print_int", 1)
    ])

    assert result == expected


def test_multiple_statements(compiler, expected_labels):
    program = ast.Module([
        ast.Assign(ast.Name("x"), ast.Constant(10)),
        ast.Assign(ast.Name("y"), ast.Name("x")),
        ast.Expr(
            ast.Call(ast.Name("print"), [ast.Name("y")])
        )
    ])

    result = compiler.select_instructions(program)

    expected = x86_ast.X86Program([
        x86_ast.Instr(
            "movq",
            [x86_ast.Immediate(10), x86_ast.Variable("x")]
        ),
        x86_ast.Instr(
            "movq",
            [x86_ast.Variable("x"), x86_ast.Variable("y")]
        ),
        x86_ast.Instr(
            "movq",
            [x86_ast.Variable("y"), x86_ast.Reg("rdi")]
        ),
        x86_ast.Callq("print_int", 1)
    ])

    assert result == expected