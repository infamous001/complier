import pytest

from complier import ast
from complier.passes import remove_complex_operands as rco


@pytest.fixture
def compiler():
    return rco.RemoveComplexOperands()


@pytest.fixture
def deterministic_names(monkeypatch):
    """Generate predictable temporary variable names."""
    counter = {"value": 0}

    def generate_name(prefix):
        name = f"{prefix}_{counter['value']}"
        counter["value"] += 1
        return name

    monkeypatch.setattr(rco, "generate_name", generate_name)


def test_constant_assignment(compiler, deterministic_names):
    program = ast.Module([
        ast.Assign(ast.Name("x"), ast.Constant(10))
    ])

    result = compiler.rco_module(program)

    expected = ast.Module([
        ast.Assign(ast.Name("x"), ast.Constant(10))
    ])

    assert result == expected


def test_simple_addition(compiler, deterministic_names):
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

    result = compiler.rco_module(program)

    expected = ast.Module([
        ast.Assign(
            ast.Name("x"),
            ast.BinaryOp(
                ast.Name("a"),
                ast.Add(),
                ast.Name("b")
            )
        )
    ])

    assert result == expected


def test_nested_addition(compiler, deterministic_names):
    program = ast.Module([
        ast.Assign(
            ast.Name("x"),
            ast.BinaryOp(
                ast.BinaryOp(
                    ast.Name("a"),
                    ast.Add(),
                    ast.Name("b")
                ),
                ast.Add(),
                ast.Name("c")
            )
        )
    ])

    result = compiler.rco_module(program)

    expected = ast.Module([
        ast.Assign(
            ast.Name("tmp_0"),
            ast.BinaryOp(
                ast.Name("a"),
                ast.Add(),
                ast.Name("b")
            )
        ),
        ast.Assign(
            ast.Name("x"),
            ast.BinaryOp(
                ast.Name("tmp_0"),
                ast.Add(),
                ast.Name("c")
            )
        )
    ])

    assert result == expected


def test_nested_addition_and_subtraction(compiler, deterministic_names):
    program = ast.Module([
        ast.Assign(
            ast.Name("x"),
            ast.BinaryOp(
                ast.BinaryOp(
                    ast.Name("a"),
                    ast.Add(),
                    ast.Name("b")
                ),
                ast.Sub(),
                ast.BinaryOp(
                    ast.Name("c"),
                    ast.Add(),
                    ast.Name("d")
                )
            )
        )
    ])

    result = compiler.rco_module(program)

    expected = ast.Module([
        ast.Assign(
            ast.Name("tmp_0"),
            ast.BinaryOp(
                ast.Name("a"),
                ast.Add(),
                ast.Name("b")
            )
        ),
        ast.Assign(
            ast.Name("tmp_1"),
            ast.BinaryOp(
                ast.Name("c"),
                ast.Add(),
                ast.Name("d")
            )
        ),
        ast.Assign(
            ast.Name("x"),
            ast.BinaryOp(
                ast.Name("tmp_0"),
                ast.Sub(),
                ast.Name("tmp_1")
            )
        )
    ])

    assert result == expected


def test_unary_negation(compiler, deterministic_names):
    program = ast.Module([
        ast.Assign(
            ast.Name("x"),
            ast.UnaryOp(
                ast.USub(),
                ast.BinaryOp(
                    ast.Name("a"),
                    ast.Add(),
                    ast.Name("b")
                )
            )
        )
    ])

    result = compiler.rco_module(program)

    expected = ast.Module([
        ast.Assign(
            ast.Name("tmp_0"),
            ast.BinaryOp(
                ast.Name("a"),
                ast.Add(),
                ast.Name("b")
            )
        ),
        ast.Assign(
            ast.Name("x"),
            ast.UnaryOp(
                ast.USub(),
                ast.Name("tmp_0")
            )
        )
    ])

    assert result == expected


def test_input_int_in_binary_expression(compiler, deterministic_names):
    program = ast.Module([
        ast.Assign(
            ast.Name("x"),
            ast.BinaryOp(
                ast.Call(ast.Name("input_int"), []),
                ast.Add(),
                ast.Constant(10)
            )
        )
    ])

    result = compiler.rco_module(program)

    expected = ast.Module([
        ast.Assign(
            ast.Name("tmp_0"),
            ast.Call(ast.Name("input_int"), [])
        ),
        ast.Assign(
            ast.Name("x"),
            ast.BinaryOp(
                ast.Name("tmp_0"),
                ast.Add(),
                ast.Constant(10)
            )
        )
    ])

    assert result == expected


def test_print_nested_expression(compiler, deterministic_names):
    program = ast.Module([
        ast.Expr(
            ast.Call(
                ast.Name("print"),
                [
                    ast.BinaryOp(
                        ast.BinaryOp(
                            ast.Name("a"),
                            ast.Add(),
                            ast.Name("b")
                        ),
                        ast.Sub(),
                        ast.Name("c")
                    )
                ]
            )
        )
    ])

    result = compiler.rco_module(program)

    expected = ast.Module([
        ast.Assign(
            ast.Name("tmp_0"),
            ast.BinaryOp(
                ast.Name("a"),
                ast.Add(),
                ast.Name("b")
            )
        ),
        ast.Assign(
            ast.Name("tmp_1"),
            ast.BinaryOp(
                ast.Name("tmp_0"),
                ast.Sub(),
                ast.Name("c")
            )
        ),
        ast.Expr(
            ast.Call(
                ast.Name("print"),
                [ast.Name("tmp_1")]
            )
        )
    ])

    assert result == expected
