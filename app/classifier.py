"""
classifier.py — Intent classification and response generation.

Determines what the user wants (general knowledge, maths, code, etc.)
and generates the appropriate response using built-in knowledge and
heuristics.  Designed so the rule-based engine can be swapped out for
a real LLM API call later — just replace the ``handle()`` method.
"""

from __future__ import annotations

import ast
import operator
import re
import textwrap
from typing import Callable

from app.prompts import (
    code_debug_response,
    code_response,
    explain_response,
    general_knowledge_response,
    math_response,
    summarise_response,
    unknown_intent_message,
)

# ---------------------------------------------------------------------------
# Intent labels
# ---------------------------------------------------------------------------

INTENT_GENERAL = "general_knowledge"
INTENT_MATH = "math"
INTENT_CODE_WRITE = "code_write"
INTENT_CODE_DEBUG = "code_debug"
INTENT_SUMMARISE = "summarise"
INTENT_EXPLAIN = "explain"
INTENT_UNKNOWN = "unknown"

# ---------------------------------------------------------------------------
# Heuristics: classify intent from user text
# ---------------------------------------------------------------------------

# Patterns that hint at a *code debugging* request (as opposed to writing)
_DEBUG_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"\b(debug|fix|bug|error|issue|wrong|broken|not working)\b", re.I),
    re.compile(r"\b(why (doesn'?t|isn'?t|won'?t))\b", re.I),
]

# Patterns that hint at *explain* (technical concept explanation)
_EXPLAIN_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"\b(explain|what is|what are|define|describe|how does)\b", re.I),
]

# Patterns that hint at *summarise*
_SUMMARISE_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"\b(summarize|summarise|summary|tl;dr|in short|in brief)\b", re.I),
]

# Pattern to detect a programming language name
_LANG_PATTERN = re.compile(
    r"\b(python|java|c\+\+|cpp)\b",
    re.I,
)

# Pattern to detect a code block in the user's input (they pasted code)
_CODE_BLOCK_PATTERN = re.compile(r"```|`[^`]+`")


def _detect_language(text: str) -> str | None:
    """Return the first recognised programming language name, or None."""
    m = _LANG_PATTERN.search(text)
    if m is None:
        return None
    raw = m.group(1).lower()
    # Normalise 'c++' / 'cpp' → 'cpp'
    return "cpp" if raw in ("c++", "cpp") else raw


def _classify_intent(text: str) -> str:
    """Return an intent label based on the user's text.

    Priority order (roughly):
      1. Code debug (if code + debug language)
      2. Code write (if code language mentioned explicitly)
      3. Maths (if arithmetic operators or calculus keywords)
      4. Summarise (if summarise keywords)
      5. Explain (if explain / define keywords)
      6. General knowledge (fallback for questions)
      7. Unknown
    """
    lower = text.lower()

    # --- Code debug ---
    if _DEBUG_PATTERNS[0].search(text) and _detect_language(text):
        return INTENT_CODE_DEBUG

    # --- Code write ---
    if _detect_language(text):
        return INTENT_CODE_WRITE

    # If user pasted a code block, treat as code debug
    if _CODE_BLOCK_PATTERN.search(text):
        return INTENT_CODE_DEBUG

    # --- Maths ---
    # Look for arithmetic operators, numbers, or maths keywords
    if re.search(r"[\d+\-*/=]", text) and re.search(
        r"\b(calculate|solve|compute|evaluate|what is\s+\d|equation|integral|derivative|sum|plus|minus|times|divided)\b",
        lower,
    ):
        return INTENT_MATH

    # --- Summarise ---
    if _SUMMARISE_PATTERNS[0].search(text):
        return INTENT_SUMMARISE

    # --- Explain ---
    if _EXPLAIN_PATTERNS[0].search(text):
        return INTENT_EXPLAIN

    # --- General knowledge (questions) ---
    if lower.startswith(("what", "who", "when", "where", "why", "how", "can", "is ", "are ", "do ")):
        return INTENT_GENERAL

    return INTENT_UNKNOWN


# ---------------------------------------------------------------------------
# Response generators (one per intent)
# ---------------------------------------------------------------------------


def _answer_general(query: str) -> str:
    """Answer general-knowledge questions using a built-in lookup + fallback."""
    q = query.lower().strip("?.").strip()

    knowledge: dict[str, str] = {
        "what is the capital of france": "The capital of France is **Paris**.",
        "what is the capital of japan": "The capital of Japan is **Tokyo**.",
        "what is the speed of light": "The speed of light in a vacuum is **299,792,458 m/s** (≈ 3.00 × 10⁸ m/s).",
        "what is the speed of light in a vacuum": "The speed of light in a vacuum is **299,792,458 m/s** (≈ 3.00 × 10⁸ m/s).",
        "who wrote romeo and juliet": "**William Shakespeare** wrote *Romeo and Juliet* around 1597.",
        "who wrote hamlet": "**William Shakespeare** wrote *Hamlet* around 1600.",
        "what is the boiling point of water": "Water boils at **100 °C** (212 °F) at standard atmospheric pressure.",
        "what is the chemical symbol for water": "The chemical symbol for water is **H₂O**.",
        "what is the chemical symbol for gold": "The chemical symbol for gold is **Au** (from Latin *aurum*).",
        "what is the largest planet in our solar system": "**Jupiter** is the largest planet in our solar system.",
        "what is the tallest mountain on earth": "**Mount Everest** (8,848 m / 29,029 ft) is the tallest mountain on Earth.",
        "how many bones are in the human body": "An adult human has **206 bones** (babies start with ~270 that fuse).",
        "what is python": (
            "Python is a high-level, interpreted programming language created by Guido van Rossum "
            "and first released in 1991. It emphasises readability and a clean syntax, making it "
            "popular for web development, data science, AI, and automation."
        ),
        "what is git": (
            "Git is a distributed version-control system created by Linus Torvalds in 2005. "
            "It tracks changes in source code during software development, enabling multiple "
            "people to collaborate on the same project."
        ),
        "what is the meaning of life": "42 — and also to be kind, learn something new every day, and enjoy the journey. 😊",
    }

    # Exact match
    if q in knowledge:
        return knowledge[q]

    # Partial match
    for key, val in knowledge.items():
        if key in q or q in key:
            return val

    # Fallback
    return (
        f"That's an interesting question! I don't have a specific answer in my "
        f"knowledge base about \"{query}\" yet. Could you rephrase or ask something else?"
    )


def _solve_math(text: str) -> str:
    """Parse and solve a simple arithmetic or algebraic expression.

    Falls back to a talking-style answer for word problems.
    """
    # Strip common prefixes
    cleaned = re.sub(
        r"^(what is|calculate|solve|compute|evaluate)\s*",
        "",
        text,
        flags=re.I,
    ).strip().rstrip("?.").strip()

    # --- Word-based arithmetic ---
    word_map = {
        "plus": "+",
        "minus": "-",
        "times": "*",
        "multiplied by": "*",
        "divided by": "/",
        "to the power of": "**",
    }
    expr = cleaned.lower()
    for word, op in word_map.items():
        expr = expr.replace(word, op)

    # Remove spaces so "2 + 2" → "2+2"
    expr = re.sub(r"\s+", "", expr)

    # Try to evaluate safely
    try:
        allowed_ops: dict[str, Callable[..., object]] = {
            "+": operator.add,
            "-": operator.sub,
            "*": operator.mul,
            "/": operator.truediv,
            "**": operator.pow,
            "//": operator.floordiv,
            "%": operator.mod,
        }
        tree = ast.parse(expr, mode="eval")
        result = _safe_eval(tree.body, allowed_ops)
        steps = [f"Parsed expression: `{cleaned}`", f"Evaluated: `{expr} = {result}`"]
        return math_response(cleaned, steps, str(result))
    except Exception:
        pass

    # --- Word problems: extract numbers and guess ---
    numbers = [float(n) for n in re.findall(r"\d+\.?\d*", cleaned)]
    if "average" in cleaned or "mean" in cleaned:
        if numbers:
            avg = sum(numbers) / len(numbers)
            steps = [f"Found {len(numbers)} numbers: {numbers}", f"Sum = {sum(numbers)}", f"Average = {avg}"]
            return math_response(cleaned, steps, str(avg))

    return math_response(
        cleaned,
        ["This looks like a word problem. I parsed the following numbers: " + str(numbers) if numbers else "No numbers detected."],
        "I need a clearer mathematical expression. Try something like '2 + 2' or 'solve 3 * 7'.",
    )


def _safe_eval(
    node: ast.expr,
    ops: dict[str, Callable[..., object]],
) -> object:
    """Recursively evaluate an AST expression using only whitelisted operators."""
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.UnaryOp):
        operand = _safe_eval(node.operand, ops)
        if isinstance(node.op, ast.UAdd):
            return +operand  # type: ignore[arg-type]
        if isinstance(node.op, ast.USub):
            return -operand  # type: ignore[arg-type]
        raise ValueError("Unsupported unary operator")
    if isinstance(node, ast.BinOp):
        left = _safe_eval(node.left, ops)
        right = _safe_eval(node.right, ops)
        op_name = type(node.op).__name__
        op_map = {
            "Add": "+",
            "Sub": "-",
            "Mult": "*",
            "Div": "/",
            "Pow": "**",
            "FloorDiv": "//",
            "Mod": "%",
        }
        if op_name in op_map:
            return ops[op_map[op_name]](left, right)
        raise ValueError(f"Unsupported binary operator: {op_name}")
    raise ValueError(f"Unsupported AST node: {type(node).__name__}")


# ---------------------------------------------------------------------------
# Code helpers
# ---------------------------------------------------------------------------

_LANGUAGE_EXT: dict[str, str] = {"python": "py", "java": "java", "cpp": "cpp"}


def _generate_code(language: str, text: str) -> str:
    """Generate a code example based on the language and user prompt."""
    prompt_lower = text.lower()

    if language == "python":
        if "hello world" in prompt_lower or "print" in prompt_lower:
            code = 'print("Hello, World!")'
            explanation = "A simple 'Hello, World!' program using the built-in `print()` function."
        elif "fibonacci" in prompt_lower:
            code = textwrap.dedent("""\
            def fibonacci(n: int) -> list[int]:
                \"\"\"Return the first n Fibonacci numbers.\"\"\"
                seq = [0, 1]
                for _ in range(2, n):
                    seq.append(seq[-1] + seq[-2])
                return seq[:n]

            print(fibonacci(10))  # [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
            """)
            explanation = "Generates the Fibonacci sequence up to n terms using iteration."
        elif "factorial" in prompt_lower:
            code = textwrap.dedent("""\
            def factorial(n: int) -> int:
                \"\"\"Return n! using recursion.\"\"\"
                return 1 if n <= 1 else n * factorial(n - 1)

            print(factorial(5))  # 120
            """)
            explanation = "Recursive implementation of the factorial function."
        elif "sort" in prompt_lower or "bubble" in prompt_lower:
            code = textwrap.dedent("""\
            def bubble_sort(arr: list[int]) -> list[int]:
                \"\"\"Sort a list in-place using bubble sort.\"\"\"
                n = len(arr)
                for i in range(n):
                    for j in range(0, n - i - 1):
                        if arr[j] > arr[j + 1]:
                            arr[j], arr[j + 1] = arr[j + 1], arr[j]
                return arr

            print(bubble_sort([64, 34, 25, 12, 22, 11, 90]))
            """)
            explanation = "Classic bubble sort algorithm — O(n²) time complexity."
        elif "fizzbuzz" in prompt_lower or "fizz buzz" in prompt_lower:
            code = textwrap.dedent("""\
            def fizzbuzz(n: int) -> None:
                \"\"\"Print FizzBuzz from 1 to n.\"\"\"
                for i in range(1, n + 1):
                    if i % 15 == 0:
                        print("FizzBuzz")
                    elif i % 3 == 0:
                        print("Fizz")
                    elif i % 5 == 0:
                        print("Buzz")
                    else:
                        print(i)

            fizzbuzz(15)
            """)
            explanation = "Classic FizzBuzz interview problem — checks divisibility by 3, 5, and 15."
        else:
            code = textwrap.dedent("""\
            def greet(name: str) -> str:
                \"\"\"Return a friendly greeting.\"\"\"
                return f"Hello, {name}! Welcome to the AI Agent."

            # Example usage
            user = input("Enter your name: ")
            print(greet(user))
            """)
            explanation = "A simple function that greets the user by name."
    elif language == "java":
        if "hello world" in prompt_lower or "print" in prompt_lower:
            code = textwrap.dedent("""\
            public class HelloWorld {
                public static void main(String[] args) {
                    System.out.println("Hello, World!");
                }
            }
            """)
            explanation = "A minimal Java class with a main method that prints to stdout."
        elif "fibonacci" in prompt_lower:
            code = textwrap.dedent("""\
            public class Fibonacci {
                public static void main(String[] args) {
                    int n = 10;
                    for (int i = 0; i < n; i++) {
                        System.out.print(fib(i) + " ");
                    }
                }

                static int fib(int n) {
                    return (n <= 1) ? n : fib(n - 1) + fib(n - 2);
                }
            }
            """)
            explanation = "Recursive Fibonacci in Java — prints the first 10 numbers."
        else:
            code = textwrap.dedent("""\
            public class Greeting {
                public static void main(String[] args) {
                    String name = "World";
                    System.out.println("Hello, " + name + "!");
                }
            }
            """)
            explanation = "A simple Java program that prints a greeting."
    elif language == "cpp":
        if "hello world" in prompt_lower or "print" in prompt_lower:
            code = textwrap.dedent("""\
            #include <iostream>

            int main() {
                std::cout << "Hello, World!" << std::endl;
                return 0;
            }
            """)
            explanation = "A minimal C++ program using iostream to print to the console."
        elif "fibonacci" in prompt_lower:
            code = textwrap.dedent("""\
            #include <iostream>

            int fib(int n) {
                return (n <= 1) ? n : fib(n - 1) + fib(n - 2);
            }

            int main() {
                for (int i = 0; i < 10; i++)
                    std::cout << fib(i) << " ";
                std::cout << std::endl;
                return 0;
            }
            """)
            explanation = "Recursive Fibonacci in C++ — prints the first 10 numbers."
        else:
            code = textwrap.dedent("""\
            #include <iostream>
            #include <string>

            int main() {
                std::string name = "World";
                std::cout << "Hello, " << name << "!" << std::endl;
                return 0;
            }
            """)
            explanation = "A simple C++ program that prints a greeting."
    else:
        return code_response(language, text, "// Language not yet supported", "I only support Python, Java, and C++ right now.")

    return code_response(language, text, code, explanation)


def _debug_code(text: str) -> str:
    """Identify and fix common bugs in the user's code snippet."""
    detected_lang = _detect_language(text) or "python"

    # Common bug patterns
    if "=" in text and "==" in text:
        buggy = text
        # Example: if x = 5: instead of if x == 5:
        if re.search(r"if\s+\w+\s*=\s*\d+\s*:", text):
            fixed = re.sub(r"(if\s+\w+)\s*=\s*(\d+\s*:)", r"\1 == \2", text)
            return code_debug_response(
                detected_lang,
                buggy,
                "You used assignment `=` instead of comparison `==` in a condition.",
                fixed,
            )

    if detected_lang == "python":
        # Check for missing colon
        if re.search(r"^(def|if|elif|else|for|while|class)\b(?!.*:)", text, re.M):
            fixed = re.sub(r"^(def |if |elif |else|for |while |class )([^:]+)$", r"\1\2:", text, flags=re.M)
            return code_debug_response(
                "python",
                text,
                "Missing colon at the end of a statement header.",
                fixed,
            )

    return code_debug_response(
        detected_lang,
        text,
        "I couldn't spot a specific bug. Could you describe the error message or unexpected behaviour?",
        text,
    )


# ---------------------------------------------------------------------------
# Summarisation
# ---------------------------------------------------------------------------


def _summarise(text: str) -> str:
    """Produce a concise summary of the user's text.

    Strips the summarise command and summarises the remainder.
    """
    # Remove the "summarise" prefix so we only summarise the payload
    content = re.sub(
        r"^(summarize|summarise|summary|tl;dr|in short|in brief)[:\s]*",
        "",
        text,
        flags=re.I,
    ).strip()

    if not content:
        return summarise_response(
            text,
            "Please provide some text to summarise after the command.",
        )

    # Simple extractive summariser: take first 1-2 sentences
    sentences = re.split(r"(?<=[.!?])\s+", content)
    if len(sentences) <= 2:
        summary = content[:200] + ("..." if len(content) > 200 else "")
    else:
        # Pick the first sentence and the most "important"-looking sentence
        first = sentences[0]
        mid = sentences[len(sentences) // 2] if len(sentences) > 3 else sentences[1]
        summary = f"{first} … {mid}"

    return summarise_response(content, summary)


# ---------------------------------------------------------------------------
# Explanation
# ---------------------------------------------------------------------------


def _explain(text: str) -> str:
    """Explain a technical concept in simple terms."""
    concept = re.sub(
        r"^(explain|what is|what are|define|describe|how does)[:\s]*",
        "",
        text,
        flags=re.I,
    ).strip().rstrip("?.").strip()

    if not concept:
        return explain_response(text, "Please specify what you'd like me to explain.")

    knowledge: dict[str, str] = {
        "api": (
            "**API** (Application Programming Interface) is a set of rules that allows one "
            "piece of software to talk to another. Think of it like a waiter in a restaurant — "
            "you (the client) tell the waiter what you want, and they bring it from the kitchen "
            "(the server). APIs define the 'menu' of requests you can make."
        ),
        "rest api": (
            "**REST API** is an API that follows the REST architectural style. It uses standard "
            "HTTP methods (GET, POST, PUT, DELETE) to operate on resources identified by URLs. "
            "It is stateless — each request contains all the information the server needs."
        ),
        "object-oriented programming": (
            "**Object-Oriented Programming (OOP)** is a programming paradigm that organises "
            "code around 'objects' — data structures that contain both data (attributes) and "
            "behaviours (methods). The four pillars are: **Encapsulation**, **Abstraction**, "
            "**Inheritance**, and **Polymorphism**."
        ),
        "oop": (
            "**Object-Oriented Programming (OOP)** is a programming paradigm that organises "
            "code around 'objects' — data structures that contain both data (attributes) and "
            "behaviours (methods). The four pillars are: **Encapsulation**, **Abstraction**, "
            "**Inheritance**, and **Polymorphism**."
        ),
        "machine learning": (
            "**Machine Learning (ML)** is a subset of AI where computers learn patterns from "
            "data without being explicitly programmed for every rule. It involves training a "
            "model on labelled or unlabelled data, then using that model to make predictions "
            "or decisions."
        ),
        "recursion": (
            "**Recursion** is a programming technique where a function calls itself to solve "
            "a smaller version of the same problem. It has two parts: a **base case** (stops the "
            "recursion) and a **recursive case** (calls itself with simpler input). Classic "
            "examples include factorial, Fibonacci, and tree traversal."
        ),
        "database": (
            "A **database** is an organised collection of structured data, typically stored "
            "electronically. A **DBMS** (Database Management System) like PostgreSQL or MySQL "
            "provides tools to create, read, update, and delete data using SQL."
        ),
        "sql": (
            "**SQL** (Structured Query Language) is the standard language for querying and "
            "manipulating relational databases. Common commands: SELECT, INSERT, UPDATE, DELETE, "
            "CREATE TABLE, and JOIN."
        ),
        "docker": (
            "**Docker** is a platform for developing, shipping, and running applications inside "
            "lightweight, portable containers. A container packages code and all its dependencies "
            "so it runs the same way on any machine."
        ),
        "git": (
            "**Git** is a distributed version-control system that tracks changes to files over "
            "time. It enables multiple developers to collaborate on the same codebase, create "
            "branches for features, and merge changes back together."
        ),
        "time complexity": (
            "**Time complexity** describes how the runtime of an algorithm grows as the input "
            "size grows. It is expressed using Big O notation — e.g. O(1) is constant, O(n) is "
            "linear, O(n²) is quadratic, O(log n) is logarithmic."
        ),
        "big o": (
            "**Big O notation** is a mathematical notation that describes the upper bound of an "
            "algorithm's runtime or space usage. Common complexities: O(1) constant, O(log n) "
            "logarithmic, O(n) linear, O(n log n) linearithmic, O(n²) quadratic, O(2ⁿ) "
            "exponential."
        ),
    }

    # Normalise key lookup
    concept_lower = concept.lower().strip("?.")

    # Exact match
    if concept_lower in knowledge:
        return explain_response(concept, knowledge[concept_lower])

    # Partial match
    for key, val in knowledge.items():
        if key in concept_lower or concept_lower in key:
            return explain_response(concept, val)

    # Fallback
    return explain_response(
        concept,
        f"'{concept}' is an interesting topic! I don't have a deep explanation stored yet. "
        "Could you be more specific or ask about a related concept?",
    )


# ---------------------------------------------------------------------------
# Public dispatcher
# ---------------------------------------------------------------------------


def handle(text: str) -> str:
    """Classify the user's intent and return the appropriate response.

    Parameters
    ----------
    text : str
        The cleaned, non-empty input from the user.

    Returns
    -------
    str
        The assistant's response text.
    """
    intent = _classify_intent(text)

    intent_map: dict[str, Callable[[str], str]] = {
        INTENT_GENERAL: _answer_general,
        INTENT_MATH: _solve_math,
        INTENT_CODE_WRITE: _generate_code,
        INTENT_CODE_DEBUG: _debug_code,
        INTENT_SUMMARISE: _summarise,
        INTENT_EXPLAIN: _explain,
    }

    handler = intent_map.get(intent)
    if handler is None:
        return unknown_intent_message()

    # For code-writing, pass the language as well
    if intent == INTENT_CODE_WRITE:
        lang = _detect_language(text) or "python"
        return _generate_code(lang, text)

    return handler(text)