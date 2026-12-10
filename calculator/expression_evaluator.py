
import ast
import math


class ExpressionEvaluator:

    # Use our team's existing calculator classes
    def __init__(self, calculator, trigonometry):
        self.calculator = calculator
        self.trigonometry = trigonometry

    # Evaluate the full expression when = is pressed
    def evaluate(self, expression, last_answer=0.0):

        if not expression.strip():
            raise ValueError("Enter an expression first.")

        if len(expression) > 150:
            raise ValueError("Expression is too long.")

        # Convert calculator symbols into Python operators
        expression = (expression.replace("×", "*")
                                .replace("÷", "/")
                                .replace("^", "**")
                                .replace("π", "pi"))

        try:
            tree = ast.parse(expression, mode="eval")

        except SyntaxError:
            raise ValueError(
                "Invalid expression. Check the parentheses."
            ) from None

        result = self._calculate(tree.body, last_answer, 0)

        if not math.isfinite(result):
            raise ValueError("Invalid mathematical result.")

        return result

    # Calculate each part using the correct operation
    def _calculate(self, node, last_answer, depth):

        if depth > 30:
            raise ValueError("Expression is too complicated.")

        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return float(node.value)

        # Mathematical constants
        if isinstance(node, ast.Name):
            constants = {
                "pi": math.pi,
                "e": math.e,
                "Ans": last_answer
            }

            if node.id in constants:
                return constants[node.id]

            raise ValueError("Unknown constant or function.")

        # Positive and negative numbers
        if isinstance(node, ast.UnaryOp):
            value = self._calculate(
                node.operand, last_answer, depth + 1
            )

            if isinstance(node.op, ast.UAdd):
                return value

            if isinstance(node.op, ast.USub):
                return -value

            raise ValueError("Unsupported operation.")

        # Basic arithmetic operations
        if isinstance(node, ast.BinOp):

            a = self._calculate(
                node.left, last_answer, depth + 1
            )

            b = self._calculate(
                node.right, last_answer, depth + 1
            )

            if isinstance(node.op, ast.Add):
                return self.calculator.Add(a, b)

            if isinstance(node.op, ast.Sub):
                return self.calculator.Subtract(a, b)

            if isinstance(node.op, ast.Mult):
                return self.calculator.Multiply(a, b)

            if isinstance(node.op, ast.Div):
                return self.calculator.Divide(a, b)

            if isinstance(node.op, ast.Pow):
                return self.calculator.Power(a, b)

            raise ValueError("Unsupported operation.")

        # Scientific and trigonometric functions
        if isinstance(node, ast.Call):

            if (not isinstance(node.func, ast.Name)
                    or len(node.args) != 1
                    or node.keywords):
                raise ValueError("Invalid function.")

            value = self._calculate(
                node.args[0], last_answer, depth + 1
            )

            functions = {
                "sqrt": self.calculator.SquareRoot,
                "log": self.calculator.Logarithm,
                "ln": self.calculator.Ln,
                "exp": self.calculator.Exp,
                "sin": self.trigonometry.Sin,
                "cos": self.trigonometry.Cos,
                "tan": self.trigonometry.Tan,
                "asin": self.trigonometry.ArcSin,
                "acos": self.trigonometry.ArcCos,
                "atan": self.trigonometry.ArcTan
            }

            if node.func.id not in functions:
                raise ValueError("Unknown function.")

            return functions[node.func.id](value)

        raise ValueError("Invalid mathematical expression.")
