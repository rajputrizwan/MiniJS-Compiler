#!/usr/bin/env python3
from lexer import lex
from parser import Parser
from compiler import Compiler, Bytecode
from vm import VM
import re

# ---------------------------
# Helpers
# ---------------------------
def strip_comments(src):
    # Remove single-line comments starting with //
    return re.sub(r"//.*", "", src)

def compile_source(source):
    tokens = lex(source)
    parser = Parser(tokens)
    ast = parser.parse()
    comp = Compiler()
    return comp.compile(ast)

def run_source(source, dump=False):
    bc = compile_source(source)
    if dump:
        print("\n=== Bytecode Dump ===")
        bc.dump()
        print("====================\n")
    vm = VM(bc)
    vm.run()
    return vm

# ---------------------------
# Test MiniJS program
# ---------------------------
if __name__ == "__main__":
    source = r"""
    // Simple loop test
    var x = 0;
    while (x < 5) {
        print(x);
        x = x + 1;
    }

    // Arithmetic
    var a = 10;
    var b = 3;
    var c = a * (b + 2);
    print(c);

    // Conditional
    if (c > 30) {
        print("c is big");
    } else {
        print("c is small");
    }

    // Function test
    function add(a, b) {
        return a + b;
    }

    var result = add(7, 8);
    print(result);
    """
    print("=== Running MiniJS Sample ===\n")
    run_source(strip_comments(source), dump=True)
