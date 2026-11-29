import math


class InputValidator:
    def __init__(self):
        self.__ErrorMessage = ""

    def validateNonZero(self, value):
        return value != 0

    def validateSquareRoot(self, value):
        return value >= 0

    def validateLog(self, value):
        return value > 0

    def validateInverseTrig(self, value):
        return -1 <= value <= 1
