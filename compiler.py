# compiler.py
from parser import Parser
from lexer import lex

# ---------------------------
# AST → Bytecode Compiler (Merged Version)
# ---------------------------

# Bytecode instruction format: (opname, *args)
# Example: ("LOAD_CONST", 5), ("STORE_VAR", "x"), ("JUMP", addr), ("CALL", "foo", argc)

class Bytecode:
    def __init__(self, code, consts, functions):
        self.code = code          # list of (op, *args)
        self.consts = consts      # constants table
        self.functions = functions  # map name -> (addr, params)

    def dump(self):
        for i, instr in enumerate(self.code):
            print(f"{i:03}: {instr}")
        print("CONSTS:", self.consts)
        print("FUNCS:", self.functions)


class Compiler:
    def __init__(self):
        self.code = []
        self.constants = []
        self.varnames = set()
        self.functions = {}   # name -> (address, params)

    # ---------------------------
    # Utility helpers
    # ---------------------------

    def add_const(self, v):
        """Add a constant to the table, returning its index."""
        try:
            return self.constants.index(v)
        except ValueError:
            self.constants.append(v)
            return len(self.constants) - 1

    def emit(self, op, *args):
        """Emit a bytecode instruction."""
        self.code.append((op, *args))

    # ---------------------------
    # Main entry
    # ---------------------------

    def compile(self, ast):
        assert ast[0] == "program"
        for stmt in ast[1]:
            self.compile_stmt(stmt)
        self.emit("HALT")
        return Bytecode(self.code, self.constants, self.functions)

    # ---------------------------
    # Statement compiler
    # ---------------------------

    def compile_stmt(self, node):
        t = node[0]
        if t == "var_decl":
            _, name, expr = node
            self.varnames.add(name)
            self.compile_expr(expr)
            self.emit("STORE_VAR", name)

        elif t == "assign":
            _, name, expr = node
            self.varnames.add(name)
            self.compile_expr(expr)
            self.emit("STORE_VAR", name)

        elif t == "expr_stmt":
            _, expr = node
            self.compile_expr(expr)
            self.emit("POP_TOP")

        elif t == "print":
            _, expr = node
            self.compile_expr(expr)
            self.emit("PRINT")
            self.emit("POP_TOP")

        elif t == "if":
            _, cond, then_block, else_block = node
            self.compile_expr(cond)
            jfalse_index = len(self.code)
            self.emit("JUMP_IF_FALSE", None)
            self.compile_block(then_block)
            if else_block:
                jmp_index = len(self.code)
                self.emit("JUMP", None)
                self.code[jfalse_index] = ("JUMP_IF_FALSE", len(self.code))
                self.compile_block(else_block)
                self.code[jmp_index] = ("JUMP", len(self.code))
            else:
                self.code[jfalse_index] = ("JUMP_IF_FALSE", len(self.code))

        elif t == "while":
            _, cond, body = node
            start = len(self.code)
            self.compile_expr(cond)
            jfalse_index = len(self.code)
            self.emit("JUMP_IF_FALSE", None)
            self.compile_block(body)
            self.emit("JUMP", start)
            self.code[jfalse_index] = ("JUMP_IF_FALSE", len(self.code))

        elif t == "func_decl":
            # ('func_decl', name, params, block)
            _, name, params, block = node
            jmp_index = len(self.code)
            self.emit("JUMP", None)               # skip function body at runtime
            func_addr = len(self.code)
            self.functions[name] = (func_addr, params[:])
            self.compile_block(block)
            # Ensure every function ends with RETURN None
            self.emit("LOAD_CONST", self.add_const(None))
            self.emit("RETURN")
            self.code[jmp_index] = ("JUMP", len(self.code))

        elif t == "return":
            _, expr = node
            self.compile_expr(expr)
            self.emit("RETURN")

        else:
            raise RuntimeError(f"Unknown stmt {t}")

    # ---------------------------
    # Block compiler
    # ---------------------------

    def compile_block(self, block_node):
        assert block_node[0] == "block"
        for stmt in block_node[1]:
            self.compile_stmt(stmt)

    # ---------------------------
    # Expression compiler
    # ---------------------------

    def compile_expr(self, node):
        t = node[0]
        if t == "number":
            idx = self.add_const(node[1])
            self.emit("LOAD_CONST", idx)
        elif t == "string":
            idx = self.add_const(node[1])
            self.emit("LOAD_CONST", idx)
        elif t == "bool":
            idx = self.add_const(node[1])
            self.emit("LOAD_CONST", idx)
        elif t == "null":
            idx = self.add_const(None)
            self.emit("LOAD_CONST", idx)
        elif t == "name":
            self.emit("LOAD_VAR", node[1])
        elif t == "unary":
            _, op, rhs = node
            self.compile_expr(rhs)
            if op == "-":
                self.emit("UNARY_NEG")
            elif op == "!":
                self.emit("UNARY_NOT")
            else:
                raise RuntimeError("Unknown unary op " + op)
        elif t == "binary":
            _, op, left, right = node
            self.compile_expr(left)
            self.compile_expr(right)
            if op == "+":
                self.emit("BINARY_ADD")
            elif op == "-":
                self.emit("BINARY_SUB")
            elif op == "*":
                self.emit("BINARY_MUL")
            elif op == "/":
                self.emit("BINARY_DIV")
            elif op == "%":
                self.emit("BINARY_MOD")
            elif op in ("==", "!="):
                self.emit("BINARY_EQ" if op == "==" else "BINARY_NE")
            elif op in ("<", ">", "<=", ">="):
                self.emit("BINARY_CMP", op)
            elif op == "&&":
                self.emit("BINARY_AND")
            elif op == "||":
                self.emit("BINARY_OR")
            else:
                raise RuntimeError("Unknown binary op " + op)
        elif t == "call":
            # ('call', name, [args...])
            _, name, args = node
            for a in args:
                self.compile_expr(a)
            self.emit("CALL", name, len(args))
        else:
            raise RuntimeError("Unknown expr " + t)
