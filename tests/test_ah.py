import pytest

from complier.x86_ast import *
from complier.passes import assign_homes as ah


@pytest.fixture
def compiler():
    return ah.AssignHomes()


def test_single_variable_assignment(compiler):
    program = X86Program([
        Instr("movq", [Immediate(10), Variable("x")])
    ])

    result = compiler.assign_homes_module(program)

    expected = X86Program([
        Instr("movq", [Immediate(10), Deref(Reg("rbp"), -8)])
    ])

    assert result == expected


def test_multiple_variables(compiler):
    program = X86Program([
        Instr("movq", [Immediate(10), Variable("x")]),
        Instr("movq", [Immediate(20), Variable("y")])
    ])

    result = compiler.assign_homes_module(program)

    expected = X86Program([
        Instr("movq", [Immediate(10), Deref(Reg("rbp"), -8)]),
        Instr("movq", [Immediate(20), Deref(Reg("rbp"), -16)])
    ])

    assert result == expected


def test_repeated_variable_uses_same_home(compiler):
    program = X86Program([
        Instr("movq", [Immediate(10), Variable("x")]),
        Instr("addq", [Variable("x"), Variable("x")])
    ])

    result = compiler.assign_homes_module(program)

    expected = X86Program([
        Instr("movq", [Immediate(10), Deref(Reg("rbp"), -8)]),
        Instr("addq", [
            Deref(Reg("rbp"), -8),
            Deref(Reg("rbp"), -8)
        ])
    ])

    assert result == expected


def test_variable_mapping_across_instructions(compiler):
    program = X86Program([
        Instr("movq", [Immediate(10), Variable("x")]),
        Instr("movq", [Variable("x"), Variable("y")]),
        Instr("addq", [Variable("y"), Variable("z")])
    ])

    result = compiler.assign_homes_module(program)

    expected = X86Program([
        Instr("movq", [Immediate(10), Deref(Reg("rbp"), -8)]),
        Instr("movq", [
            Deref(Reg("rbp"), -8),
            Deref(Reg("rbp"), -16)
        ]),
        Instr("addq", [
            Deref(Reg("rbp"), -16),
            Deref(Reg("rbp"), -24)
        ])
    ])

    assert result == expected


def test_non_variable_operands_remain_unchanged(compiler):
    program = X86Program([
        Instr("movq", [Immediate(10), Reg("rax")]),
        Instr("addq", [Immediate(5), Reg("rax")])
    ])

    result = compiler.assign_homes_module(program)

    expected = X86Program([
        Instr("movq", [Immediate(10), Reg("rax")]),
        Instr("addq", [Immediate(5), Reg("rax")])
    ])

    assert result == expected


def test_mixed_variable_and_non_variable_operands(compiler):
    program = X86Program([
        Instr("movq", [Immediate(10), Variable("x")]),
        Instr("addq", [Variable("x"), Reg("rax")]),
        Instr("subq", [Immediate(5), Variable("x")])
    ])

    result = compiler.assign_homes_module(program)

    expected = X86Program([
        Instr("movq", [Immediate(10), Deref(Reg("rbp"), -8)]),
        Instr("addq", [Deref(Reg("rbp"), -8), Reg("rax")]),
        Instr("subq", [Immediate(5), Deref(Reg("rbp"), -8)])
    ])

    assert result == expected


def test_non_instruction_elements_remain_unchanged(compiler):
    program = X86Program([
        Instr("movq", [Immediate(10), Variable("x")]),
        Retq()
    ])

    result = compiler.assign_homes_module(program)

    expected = X86Program([
        Instr("movq", [Immediate(10), Deref(Reg("rbp"), -8)]),
        Retq()
    ])

    assert result == expected


def test_variable_order_determines_stack_locations(compiler):
    program = X86Program([
        Instr("addq", [Variable("b"), Variable("a")]),
        Instr("subq", [Variable("c"), Variable("b")])
    ])

    result = compiler.assign_homes_module(program)

    expected = X86Program([
        Instr("addq", [
            Deref(Reg("rbp"), -8),
            Deref(Reg("rbp"), -16)
        ]),
        Instr("subq", [
            Deref(Reg("rbp"), -24),
            Deref(Reg("rbp"), -8)
        ])
    ])

    assert result == expected


def test_empty_program(compiler):
    program = X86Program([])

    result = compiler.assign_homes_module(program)

    expected = X86Program([])

    assert result == expected
