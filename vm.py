# vm.py
# ---------------------------
# Virtual Machine (Merged Version)
# ---------------------------

class VMError(Exception):
    pass


class VM:
    def __init__(self, bytecode):
        self.code = bytecode.code
        self.consts = bytecode.consts
        self.functions = getattr(bytecode, "functions", {})  # name -> (addr, params)
        self.stack = []      # operand stack
        self.vars = {}       # current variable environment (globals or locals)
        self.ip = 0          # instruction pointer
        self.call_stack = [] # [(return_ip, old_vars)]

    # ---------------------------
    # Main execution loop
    # ---------------------------
    def run(self):
        while self.ip < len(self.code):
            instr = self.code[self.ip]
            op = instr[0]
            args = instr[1:]
            method = getattr(self, f"op_{op}", None)
            if not method:
                raise VMError(f"Unknown op {op}")
            # print("DEBUG:", self.ip, op, args, "STACK:", self.stack)
            method(*args)
            self.ip += 1

    # ---------------------------
    # Core stack and variable ops
    # ---------------------------
    def op_LOAD_CONST(self, idx):
        self.stack.append(self.consts[idx])

    def op_LOAD_VAR(self, name):
        val = self.vars.get(name, None)
        self.stack.append(val)

    def op_STORE_VAR(self, name):
        val = self.stack.pop()
        self.vars[name] = val

    def op_POP_TOP(self):
        if self.stack:
            self.stack.pop()

    def op_PRINT(self):
        val = self.stack[-1] if self.stack else None
        print(self._format(val))

    def op_JUMP_IF_FALSE(self, target):
        val = self.stack.pop()
        if not self._is_truthy(val):
            self.ip = target - 1  # -1 because run() increments ip

    def op_JUMP(self, target):
        self.ip = target - 1

    def op_HALT(self):
        self.ip = len(self.code)

    # ---------------------------
    # Arithmetic / logic ops
    # ---------------------------
    def op_UNARY_NEG(self):
        v = self.stack.pop()
        self.stack.append(-v)

    def op_UNARY_NOT(self):
        v = self.stack.pop()
        self.stack.append(not self._is_truthy(v))

    def op_BINARY_ADD(self):
        b = self.stack.pop(); a = self.stack.pop()
        self.stack.append(a + b)

    def op_BINARY_SUB(self):
        b = self.stack.pop(); a = self.stack.pop()
        self.stack.append(a - b)

    def op_BINARY_MUL(self):
        b = self.stack.pop(); a = self.stack.pop()
        self.stack.append(a * b)

    def op_BINARY_DIV(self):
        b = self.stack.pop(); a = self.stack.pop()
        self.stack.append(a / b)

    def op_BINARY_MOD(self):
        b = self.stack.pop(); a = self.stack.pop()
        self.stack.append(a % b)

    def op_BINARY_EQ(self):
        b = self.stack.pop(); a = self.stack.pop()
        self.stack.append(a == b)

    def op_BINARY_NE(self):
        b = self.stack.pop(); a = self.stack.pop()
        self.stack.append(a != b)

    def op_BINARY_CMP(self, op):
        b = self.stack.pop(); a = self.stack.pop()
        if op == "<":
            self.stack.append(a < b)
        elif op == ">":
            self.stack.append(a > b)
        elif op == "<=":
            self.stack.append(a <= b)
        elif op == ">=":
            self.stack.append(a >= b)
        else:
            raise VMError("Unknown cmp op " + op)

    def op_BINARY_AND(self):
        b = self.stack.pop(); a = self.stack.pop()
        self.stack.append(self._is_truthy(a) and self._is_truthy(b))

    def op_BINARY_OR(self):
        b = self.stack.pop(); a = self.stack.pop()
        self.stack.append(self._is_truthy(a) or self._is_truthy(b))

    # ---------------------------
    # Function calls and returns
    # ---------------------------
    def op_CALL(self, name, argc):
        # Pop arguments in reverse order and re-order
        args = [self.stack.pop() for _ in range(argc)][::-1]

        if name not in self.functions:
            raise VMError(f"Undefined function '{name}'")

        func_addr, params = self.functions[name]
        if len(params) != argc:
            raise VMError(f"Function '{name}' expects {len(params)} args but got {argc}")

        # Prepare new local environment
        new_locals = {p: v for p, v in zip(params, args)}

        # Save current frame
        self.call_stack.append((self.ip, self.vars))
        # Switch to new function frame
        self.vars = new_locals
        self.ip = func_addr - 1  # -1 to offset ip increment

    def op_RETURN(self):
        ret_val = self.stack.pop() if self.stack else None
        if not self.call_stack:
            # Top-level return ends program
            self.op_HALT()
            return
        return_ip, old_vars = self.call_stack.pop()
        self.vars = old_vars
        self.ip = return_ip
        self.stack.append(ret_val)

    # ---------------------------
    # Helper utilities
    # ---------------------------
    def _is_truthy(self, v):
        if v is None:
            return False
        if isinstance(v, bool):
            return v
        if isinstance(v, (int, float)):
            return v != 0
        if isinstance(v, str):
            return len(v) > 0
        return True

    def _format(self, v):
        if v is None:
            return "null"
        return v
