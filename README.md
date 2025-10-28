# 🧠 MiniJS Compiler — A Mini JavaScript-Like Language in Python

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/status-Active-success.svg)]()

---

### 👨‍💻 Author: Muhammad Rizwan  
**Course:** Compiler Construction  
**University:** Sukkur IBA University  
**Instructor:** Ma’am Faryal Shamsi  
**Date:** October 2025

---

## 📘 Overview

**MiniJS** is a simplified **JavaScript-like compiler and virtual machine**, implemented entirely in Python 🐍.  
It demonstrates the **core phases of compiler construction** — from lexical analysis to bytecode execution — and serves as an educational project to understand how programming languages work under the hood.

---

<details>
<summary><b>📦 Project Architecture</b></summary>

```
Source Code (.mjs)
       ↓
     Lexer
       ↓
   Tokens Stream
       ↓
     Parser
       ↓
Abstract Syntax Tree (AST)
       ↓
     Compiler
       ↓
   Bytecode (IR)
       ↓
Virtual Machine (VM)
       ↓
  Program Output
```
</details>

---

## 🗂️ Project Structure

```
MiniJS_Compiler/
├── lexer.py          # Lexical analyzer (tokenizer)
├── parser.py         # Syntax analyzer (recursive descent parser)
├── compiler.py       # AST → Bytecode compiler
├── vm.py             # Virtual machine (bytecode executor)
├── main.py           # Entry point
├── sample.mjs        # Example MiniJS program
├── requirements.txt  # Optional dependencies
└── README.md         # Project documentation
```

---

## ⚙️ Setup Instructions (Windows PowerShell)

```powershell
# 1️⃣ Navigate to the project directory
cd "C:\Users\Night Coder\Desktop\Compiler_Project\Compiler Construction Project"

# 2️⃣ Create a virtual environment
python -m venv .venv

# 3️⃣ Activate the environment
.\.venv\Scripts\Activate

# 4️⃣ (Optional) Install dependencies
pip install -r requirements.txt
```

---

## 🚀 Running the Project

### ▶️ Run the Lexer
```bash
python lexer.py
```

### ▶️ Run the Compiler
```bash
python compiler.py
```

### ▶️ Run the Complete MiniJS Program
```bash
python main.py
```
> 💡 You can also run a specific file:
> ```bash
> python main.py examples/demo.mjs
> ```

---

<details>
<summary><b>🧩 Example MiniJS Code</b></summary>

```js
// Simple loop
var x = 0;
while (x < 5) {
    print(x);
    x = x + 1;
}

// Arithmetic & conditional
var a = 10;
var b = 3;
var c = a * (b + 2);
print(c);

if (c > 30) {
    print("c is big");
} else {
    print("c is small");
}

// Function example
function add(a, b) {
    return a + b;
}
var result = add(7, 8);
print(result);
```
</details>

---

<details>
<summary><b>📊 Example Output</b></summary>

```
=== Running MiniJS Sample ===

=== Bytecode Dump ===
000: ('LOAD_CONST', 0)
001: ('STORE_VAR', 'x')
...
====================

0
1
2
3
4
50
c is big
15
```
</details>

---

## 🧠 Learning Outcomes

By building MiniJS, you’ll understand:

- 🧩 **Lexical Analysis** — Tokenizing source code  
- 🌳 **Parsing** — Building Abstract Syntax Trees (AST)  
- ⚙️ **Compilation** — Translating AST to Bytecode  
- 🧮 **Virtual Execution** — Running Bytecode on a VM  
- 🧠 **Core Compiler Design Concepts** — similar to C, Python, or JavaScript engines

---

## 💡 Future Enhancements

- Add **type checking** and **error handling**
- Extend syntax to include **arrays**, **functions**, and **I/O**
- Implement **bytecode optimization** (e.g., constant folding)
- Add a **step-through debugger or visualizer**

---

## 🏁 Summary

> “The MiniJS Compiler demonstrates a full compiler pipeline from source code to execution — translating human-readable JavaScript-like syntax into bytecode, then executing it on a custom-built virtual machine.”

---

## 👨‍🎓 Author Info

| Field | Details |
|-------|----------|
| **Name** | Muhammad Rizwan |
| **University** | Sukkur IBA University |
| **Instructor** | Ma’am Faryal Shamsi |
| **Course** | Compiler Construction |
| **Semester** | Fall 2025 |

---

## 🪪 License

This project is open-source and free to use for educational and learning purposes.  
Feel free to fork, modify, and experiment with it 🚀.

---

> 💬 *For academic or GitHub portfolio use, this README is fully GitHub-optimized — with badges, collapsible sections, and clean formatting.*
