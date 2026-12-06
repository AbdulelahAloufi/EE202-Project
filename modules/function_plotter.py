
import math

class FunctionPlotter:

    def __init__(self):
        self.points = 500   # number of points in each graph
        self.functions = {
            "f(x) = x":      lambda x: x,
            "f(x) = x²":     lambda x: x ** 2,
            "f(x) = x³":     lambda x: x ** 3,
            "f(x) = sin(x)": math.sin,
            "f(x) = cos(x)": math.cos,
            "f(x) = eˣ":     math.exp,
            "f(x) = ln(x)":  math.log,
        }

    def get_function_names(self):
        return list(self.functions.keys())

    def convert_number(self, text, field_name):
        text = text.strip().lower()
        if text == "":
            raise ValueError(field_name + " is empty. Please enter a number.")

        try:
            if "pi" in text:
                factor = text.replace("pi", "").replace("*", "").strip()
                if factor == "":
                    factor = "1"
                elif factor == "-":
                    factor = "-1"
                number = float(factor) * math.pi
            else:
                number = float(text)
        except ValueError:
            raise ValueError(field_name + " '" + text + "' is not a valid number.")

        if not math.isfinite(number):
            raise ValueError(field_name + " must be a finite number.")
        return number

    def calculate_points(self, function_name, start, end):
        """Return the x list, the y list, and True if some points were skipped."""
        func = self.functions[function_name]
        step = (end - start) / (self.points - 1)

        x_values = []
        y_values = []
        skipped = False

        for i in range(self.points):
            x = start + i * step
            try:
                y = func(x)
            except (ValueError, OverflowError):   # e.g. ln(0), ln(-1), e^1000
                skipped = True
                continue
            x_values.append(x)
            y_values.append(y)

        return x_values, y_values, skipped

    def draw_graph(self, figure, function_name, start, end, x_values, y_values):
        """Draw the graph on the given Matplotlib figure."""
        figure.clear()
        ax = figure.add_subplot(111)
        ax.plot(x_values, y_values, linewidth=2)
        ax.axhline(0, color="black", linewidth=0.8)   # horizontal axis
        ax.axvline(0, color="black", linewidth=0.8)   # vertical axis
        ax.set_xlim(start, end)
        ax.set_xlabel("x")
        ax.set_ylabel("f(x)")
        ax.set_title(function_name + "    (" + format(start, "g") + " ≤ x ≤ "
                     + format(end, "g") + ")")
        ax.grid(True)
        figure.tight_layout()

    def plot(self, figure, function_name, start_text, end_text):
        """Main method used by the GUI. Returns a warning text or None."""
        if function_name not in self.functions:
            raise ValueError("Please select a function to plot.")

        start = self.convert_number(start_text, "Starting value")
        end = self.convert_number(end_text, "Ending value")

        if start >= end:
            raise ValueError("The starting value must be smaller than the ending value.")

        x_values, y_values, skipped = self.calculate_points(function_name, start, end)

        if len(x_values) == 0:
            raise ValueError(function_name + " cannot be plotted on this interval "
                             "(ln(x) needs x > 0).")

        self.draw_graph(figure, function_name, start, end, x_values, y_values)

        if skipped:
            return "Some x values are outside the function's domain and were skipped."
        return None
