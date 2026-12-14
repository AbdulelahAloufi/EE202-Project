import math
import modules.input_validator

class CalculatorEngine:
    def __init__(self):
        self.__answer = 0.0
        self.validator = modules.input_validator.InputValidator()

    def Add(self, a, b):
        return a + b

    def Subtract(self, a, b):
        return a - b

    def Multiply(self, a, b):
        return a * b

    def Divide(self, a, b):
        if not self.validator.validateNonZero(b):
            raise ValueError("Division by zero is not allowed.")
        return a / b

    def Power(self, base, exp):
        return math.pow(base, exp)

    def SquareRoot(self, value):
        if not self.validator.validateSquareRoot(value):
            raise ValueError("Cannot take square root of a negative number.")
        return math.sqrt(value)

    def Logarithm(self, value):
        if not self.validator.validateLog(value):
            raise ValueError("Logarithm input must be greater than zero.")
        return math.log10(value)

    def Ln(self, value):
        if not self.validator.validateLog(value):
            raise ValueError("Natural log input must be greater than zero.")
        return math.log(value)

    def Exp(self, value):
        return math.exp(value)

