import pytest
from unittest.mock import patch

from complier.x86_ast import *
from complier.passes.prelude_and_conclusion import PreludeAndConclusion


@pytest.fixture
def compiler():
    return PreludeAndConclusion()


def test_prelude_and_conclusion_macos(compiler):
    program = X86Program([
        Instr("movq", [Immediate(10), Reg("rax")]),
        Instr("addq", [Immediate(20), Reg("rax")])
    ])

    with patch(
        "complier.passes.prelude_and_conclusion.generate_labels",
        return_value="_main"
    ):
        result = compiler.prelude_and_conclusion(program)

    expected = "\n".join([
        ".globl _main",
        "_main:",
        "pushq %rbp",
        "movq %rsp, %rbp",
        "movq $10, %rax",
        "addq $20, %rax",
        "popq %rbp",
        "retq"
    ])

    assert result == expected


def test_prelude_and_conclusion_linux(compiler):
    program = X86Program([
        Instr("movq", [Immediate(42), Reg("rax")])
    ])

    with patch(
        "complier.passes.prelude_and_conclusion.generate_labels",
        return_value="main"
    ):
        result = compiler.prelude_and_conclusion(program)

    expected = "\n".join([
        ".globl main",
        "main:",
        "pushq %rbp",
        "movq %rsp, %rbp",
        "movq $42, %rax",
        "popq %rbp",
        "retq"
    ])

    assert result == expected


def test_prelude_and_conclusion_empty_program(compiler):
    program = X86Program([])

    with patch(
        "complier.passes.prelude_and_conclusion.generate_labels",
        return_value="_main"
    ):
        result = compiler.prelude_and_conclusion(program)

    expected = "\n".join([
        ".globl _main",
        "_main:",
        "pushq %rbp",
        "movq %rsp, %rbp",
        "popq %rbp",
        "retq"
    ])

    assert result == expected
