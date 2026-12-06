class CalculatorEngine:
    def __init__(self):
        self.__answer = 0.0

    def Add(self, a, b):
        return a + b

    def Subtract(self, a, b):
        return a - b

    def Multiply(self, a, b):
        return a * b

    def Divide(self, a, b):
        if b == 0:
            raise ValueError("Division by zero is not allowed.")
        return a / b

    def Power(self, base, exp):
        return math.pow(base, exp)

    def SquareRoot(self, value):
        return math.sqrt(value)

    def Logarithm(self, value):
        return math.log10(value)

    def Ln(self, value):
        return math.log(value)

    def Exp(self, value):
        return math.exp(value)
