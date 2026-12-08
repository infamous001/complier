import pytest

from complier.x86_ast import *
from complier.passes import patch_instructions as patch


@pytest.fixture
def compiler():
    return patch.PatchInstructions()


def test_memory_to_memory_movq(compiler):
    program = X86Program([
        Instr("movq", [
            Deref(Reg("rbp"), -8),
            Deref(Reg("rbp"), -16)
        ])
    ])

    result = compiler.patch_module(program)

    expected = X86Program([
        Instr("movq", [
            Deref(Reg("rbp"), -8),
            Reg("rax")
        ]),
        Instr("movq", [
            Reg("rax"),
            Deref(Reg("rbp"), -16)
        ])
    ])

    assert result == expected


def test_memory_to_memory_addq(compiler):
    program = X86Program([
        Instr("addq", [
            Deref(Reg("rbp"), -8),
            Deref(Reg("rbp"), -16)
        ])
    ])

    result = compiler.patch_module(program)

    expected = X86Program([
        Instr("movq", [
            Deref(Reg("rbp"), -8),
            Reg("rax")
        ]),
        Instr("addq", [
            Reg("rax"),
            Deref(Reg("rbp"), -16)
        ])
    ])

    assert result == expected


def test_memory_to_memory_subq(compiler):
    program = X86Program([
        Instr("subq", [
            Deref(Reg("rbp"), -8),
            Deref(Reg("rbp"), -16)
        ])
    ])

    result = compiler.patch_module(program)

    expected = X86Program([
        Instr("movq", [
            Deref(Reg("rbp"), -8),
            Reg("rax")
        ]),
        Instr("subq", [
            Reg("rax"),
            Deref(Reg("rbp"), -16)
        ])
    ])

    assert result == expected


def test_large_immediate_to_memory(compiler):
    program = X86Program([
        Instr("movq", [
            Immediate(2**40),
            Deref(Reg("rbp"), -8)
        ])
    ])

    result = compiler.patch_module(program)

    expected = X86Program([
        Instr("movq", [
            Immediate(2**40),
            Reg("rax")
        ]),
        Instr("movq", [
            Reg("rax"),
            Deref(Reg("rbp"), -8)
        ])
    ])

    assert result == expected


def test_immediate_just_above_threshold(compiler):
    program = X86Program([
        Instr("movq", [
            Immediate(2**16 + 1),
            Deref(Reg("rbp"), -8)
        ])
    ])

    result = compiler.patch_module(program)

    expected = X86Program([
        Instr("movq", [
            Immediate(2**16 + 1),
            Reg("rax")
        ]),
        Instr("movq", [
            Reg("rax"),
            Deref(Reg("rbp"), -8)
        ])
    ])

    assert result == expected


def test_boundary_immediate_values(compiler):
    program = X86Program([
        Instr("movq", [
            Immediate(2**16),
            Deref(Reg("rbp"), -8)
        ]),
        Instr("movq", [
            Immediate(2**16 + 1),
            Deref(Reg("rbp"), -16)
        ])
    ])

    result = compiler.patch_module(program)

    expected = X86Program([
        Instr("movq", [
            Immediate(2**16),
            Deref(Reg("rbp"), -8)
        ]),
        Instr("movq", [
            Immediate(2**16 + 1),
            Reg("rax")
        ]),
        Instr("movq", [
            Reg("rax"),
            Deref(Reg("rbp"), -16)
        ])
    ])

    assert result == expected


def test_small_immediate_to_memory(compiler):
    program = X86Program([
        Instr("movq", [
            Immediate(100),
            Deref(Reg("rbp"), -8)
        ])
    ])

    result = compiler.patch_module(program)

    expected = X86Program([
        Instr("movq", [
            Immediate(100),
            Deref(Reg("rbp"), -8)
        ])
    ])

    assert result == expected


def test_register_to_register_unchanged(compiler):
    program = X86Program([
        Instr("movq", [
            Reg("rax"),
            Reg("rbx")
        ])
    ])

    result = compiler.patch_module(program)

    expected = X86Program([
        Instr("movq", [
            Reg("rax"),
            Reg("rbx")
        ])
    ])

    assert result == expected


def test_immediate_to_register_unchanged(compiler):
    program = X86Program([
        Instr("movq", [
            Immediate(2**40),
            Reg("rax")
        ])
    ])

    result = compiler.patch_module(program)

    expected = X86Program([
        Instr("movq", [
            Immediate(2**40),
            Reg("rax")
        ])
    ])

    assert result == expected


def test_multiple_instructions(compiler):
    program = X86Program([
        Instr("movq", [
            Deref(Reg("rbp"), -8),
            Deref(Reg("rbp"), -16)
        ]),
        Instr("addq", [
            Immediate(10),
            Deref(Reg("rbp"), -24)
        ]),
        Instr("movq", [
            Reg("rax"),
            Reg("rbx")
        ])
    ])

    result = compiler.patch_module(program)

    expected = X86Program([
        Instr("movq", [
            Deref(Reg("rbp"), -8),
            Reg("rax")
        ]),
        Instr("movq", [
            Reg("rax"),
            Deref(Reg("rbp"), -16)
        ]),
        Instr("addq", [
            Immediate(10),
            Deref(Reg("rbp"), -24)
        ]),
        Instr("movq", [
            Reg("rax"),
            Reg("rbx")
        ])
    ])

    assert result == expected


def test_empty_program(compiler):
    program = X86Program([])

    result = compiler.patch_module(program)

    expected = X86Program([])

    assert result == expected
