import ast
import math


class ExpressionEvaluator:

    # ── 1. Initialization ────────────────────────────────────────────────

    def __init__(self, calculator, trigonometry):
        self.calculator = calculator
        self.trigonometry = trigonometry
        

        # Map function names to CalculatorEngine and TrigonometryEngine methods
        self.functions = {
            # Basic math functions
            "sqrt": self.calculator.SquareRoot,
            "log": self.calculator.Logarithm,
            "ln": self.calculator.Ln,
            "exp": self.calculator.Exp,
            # Trigonometric functions
            "sin": self.trigonometry.Sin,
            "cos": self.trigonometry.Cos,
            "tan": self.trigonometry.Tan,
            # Inverse trigonometric functions
            "asin": self.trigonometry.ArcSin,
            "acos": self.trigonometry.ArcCos,
            "atan": self.trigonometry.ArcTan,
        }

    # ── 2. Public Evaluation Method ──────────────────────────────────────

    def evaluate(self, expression, last_answer=0.0):
        # Step 1: Save last_answer and validate the expression
        self.last_answer = last_answer

        if expression == "":
            raise ValueError("Enter an expression first.")

        if len(expression) > 150:
            raise ValueError("Expression is too long.")

        # Step 2: Replace display symbols with standard Python operators
        expression = (
            expression.replace("×", "*")
                      .replace("÷", "/")
                      .replace("^", "**")
                      .replace("π", "pi")
        )

        # Step 3: Parse the expression string into an Abstract Syntax Tree (AST)
        try:
            formula = ast.parse(expression, mode="eval")
        except SyntaxError:
            raise ValueError("Invalid expression. Check the parentheses.")

        # Step 4: Evaluate the formula recursively and verify the result
        result = self._calculate(formula.body)

        if not math.isfinite(result):
            raise ValueError("Invalid mathematical result.")

        return result

    # ── 3. Private Recursive Helper ──────────────────────────────────────

    def _calculate(self, node):
        # Case 1: Plain numeric literal (e.g., 5 or 3.14)
        if isinstance(node, ast.Constant):
            return float(node.value)

        # Case 2: Named constants (pi, e, Ans)
        if isinstance(node, ast.Name):
            constants = {
                "pi": math.pi,
                "e": math.e,
                "Ans": self.last_answer,
            }
            if node.id in constants:
                return constants[node.id]
            raise ValueError("Unknown constant or function.")

        # Case 3: Unary sign (+5 or -5)
        if isinstance(node, ast.UnaryOp):
            value = self._calculate(node.operand)

            if isinstance(node.op, ast.UAdd):
                return value
            if isinstance(node.op, ast.USub):
                return -value
            raise ValueError("Unsupported operation.")

        # Case 4: Binary operations (+, -, *, /, ^)
        if isinstance(node, ast.BinOp):
            left = self._calculate(node.left)
            right = self._calculate(node.right)

            if isinstance(node.op, ast.Add):
                return self.calculator.Add(left, right)
            if isinstance(node.op, ast.Sub):
                return self.calculator.Subtract(left, right)
            if isinstance(node.op, ast.Mult):
                return self.calculator.Multiply(left, right)
            if isinstance(node.op, ast.Div):
                return self.calculator.Divide(left, right)
            if isinstance(node.op, ast.Pow):
                return self.calculator.Power(left, right)

            raise ValueError("Unsupported operation.")

        # Case 5: Single-argument function call (e.g., sin(30), sqrt(16))
        if isinstance(node, ast.Call):
            if len(node.args) != 1:
                raise ValueError("Function must take one argument.")

            func_name = node.func.id
            if func_name not in self.functions:
                raise ValueError("Unknown function.")

            value = self._calculate(node.args[0])
            return self.functions[func_name](value)

        raise ValueError("Invalid mathematical expression.")
