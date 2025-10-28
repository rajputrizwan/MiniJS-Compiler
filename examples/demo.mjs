// ==========================================
// 🧠 MiniJS Compiler Demo
// File: examples/demo.mjs
// Description: Demonstrates variables, arithmetic,
//              conditionals, functions, and loops
// ==========================================

// Variable declarations
var a = 5;
var b = 10;
var c = a + b;

// Conditional test
if (c > 10) {
  print("✅ Sum is greater than 10!");
} else {
  print("❌ Sum is 10 or less.");
}

// Function definition
function greet(name) {
  print("Hello, " + name + "! 👋");
}

// Function call
greet("Rizwan");

// Simple for loop
for (var i = 1; i <= 3; i = i + 1) {
  print("Loop iteration: " + i);
}

// Program end
print("🎉 MiniJS program executed successfully!");
