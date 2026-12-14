class TrigonometryEngine(CalculatorEngine):

    def __init__(self):
        super().__init__()
        self.__angleMode = "Degree"

    def GetAngleMode(self):
        return self.__angleMode

    def SetAngleMode(self, mode):
        if mode not in ("Degree", "Radian"):
            raise ValueError("Invalid angle mode.")
        self.__angleMode = mode

    def _convert_to_radians(self, value):
        if self.__angleMode == "Degree":
            return math.radians(value)
        return value

    def _convert_from_radians(self, value):
        if self.__angleMode == "Degree":
            return math.degrees(value)
        return value

    def Sin(self, value):
        return math.sin(self._convert_to_radians(value))

    def Cos(self, value):
        return math.cos(self._convert_to_radians(value))

    def Tan(self, value):
        angle = self._convert_to_radians(value)

        if abs(math.cos(angle)) < 1e-12:
            raise ValueError("Tangent is undefined for this angle.")

        return math.tan(angle)

    def ArcSin(self, value):
        if not self.validator.validateInverseTrig(value):
            raise ValueError("arcsin input must be between -1 and 1.")
        result = math.asin(value)
        return self._convert_from_radians(result)

    def ArcCos(self, value):
        if not self.validator.validateInverseTrig(value):
            raise ValueError("arccos input must be between -1 and 1.")
        result = math.acos(value)
        return self._convert_from_radians(result)

    def ArcTan(self, value):
        result = math.atan(value)
        return self._convert_from_radians(result)
        result = math.atan(value)
        return self._convert_from_radians(result)
