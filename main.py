
import sys
import math
import re
from calculator.expression_evaluator import ExpressionEvaluator

from PyQt5.QtWidgets import (QApplication, QMainWindow, QMenu, QAction, QTabWidget,
                             QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QComboBox, QLineEdit, QPushButton, QMessageBox)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure

from gui.main_window import Ui_MainWindow
from calculator.engines import CalculatorEngine, TrigonometryEngine, InputValidator
from modules.function_plotter import FunctionPlotter
from modules.equation_solver import EquationSolver

class CalculatorApp(QMainWindow):

    def __init__(self):
        super().__init__()

        # Setup the UI created by Qt Designer
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        # Our team's calculator engines
        self.calcEngine = CalculatorEngine()
        self.trigEngine = TrigonometryEngine()
        self.validator = InputValidator()
        self.plotter = FunctionPlotter()
        self.solver = EquationSolver()

        # Application State Variables
        self.expression = ""
        self.last_answer = 0.0
        self.start_new_input = False

        self.evaluator = ExpressionEvaluator(
            self.calcEngine,
            self.trigEngine
        )
        self.ui.btn_anglemode.setText("DEG")

        # Connect Buttons to Methods
        self.connect_signals()
        self.setup_trig_menu()
        self.setup_tabs()
        self.update_display()

    def connect_signals(self):

        # Numbers
        self.ui.btn_0.clicked.connect(lambda: self.append_number("0"))
        self.ui.btn_1.clicked.connect(lambda: self.append_number("1"))
        self.ui.btn_2.clicked.connect(lambda: self.append_number("2"))
        self.ui.btn_3.clicked.connect(lambda: self.append_number("3"))
        self.ui.btn_4.clicked.connect(lambda: self.append_number("4"))
        self.ui.btn_5.clicked.connect(lambda: self.append_number("5"))
        self.ui.btn_6.clicked.connect(lambda: self.append_number("6"))
        self.ui.btn_7.clicked.connect(lambda: self.append_number("7"))
        self.ui.btn_8.clicked.connect(lambda: self.append_number("8"))
        self.ui.btn_9.clicked.connect(lambda: self.append_number("9"))
        self.ui.btn_dot.clicked.connect(lambda: self.append_number("."))
        # Parentheses
        self.ui.btn_Lpa.clicked.connect(
            lambda: self.append_parenthesis("(")
        )

        self.ui.btn_Rpa.clicked.connect(
            lambda: self.append_parenthesis(")")
        )
        # Constants
        self.ui.btn_pi.clicked.connect(lambda: self.insert_constant(math.pi))
        self.ui.btn_e.clicked.connect(lambda: self.insert_constant(math.e))
        self.ui.btn_ans.clicked.connect(self.insert_ans)

        # Basic Math Operations
        self.ui.btn_add.clicked.connect(lambda: self.set_operation("+"))
        self.ui.btn_sub.clicked.connect(lambda: self.set_operation("-"))
        self.ui.btn_mlt.clicked.connect(lambda: self.set_operation("*"))
        self.ui.btn_div.clicked.connect(lambda: self.set_operation("/"))

        # Power Operation
        self.ui.btn_power.clicked.connect(lambda: self.set_operation("^"))

        # Unary Math Operations
        self.ui.btn_root.clicked.connect(lambda: self.calculate_unary("root"))
        self.ui.btn_log.clicked.connect(lambda: self.calculate_unary("log"))
        self.ui.btn_ln.clicked.connect(lambda: self.calculate_unary("ln"))
        self.ui.btn_exp.clicked.connect(lambda: self.calculate_unary("exp"))

        # Actions
        self.ui.btn_equal.clicked.connect(self.calculate_result)
        self.ui.btn_c.clicked.connect(self.clear_screen)
        self.ui.btn_del.clicked.connect(self.backspace)
        self.ui.btn_anglemode.clicked.connect(self.toggle_angle_mode)
        self.ui.btn_sign.clicked.connect(self.toggle_sign)

    def setup_trig_menu(self):

        trig_menu = QMenu(self)
        trig_menu.setStyleSheet("font-size: 20px; padding: 10px;")

        actions = [
            ("sin", "sin"),
            ("cos", "cos"),
            ("tan", "tan"),
            ("sin⁻¹ (arcsin)", "asin"),
            ("cos⁻¹ (arccos)", "acos"),
            ("tan⁻¹ (arctan)", "atan")
        ]

        for label, func in actions:
            action = QAction(label, self)
            action.triggered.connect(
                lambda checked=False, f=func: self.calculate_trig(f)
            )
            trig_menu.addAction(action)

        self.ui.btn_Trigonometry.setMenu(trig_menu)

    # Navigation: one tab per major component
    def setup_tabs(self):

        # Take the Designer calculator layout out of the central slot
        # and put it inside a tab widget together with the other modules.
        calculator_page = self.takeCentralWidget()

        self.tabs = QTabWidget()
        self.tabs.addTab(calculator_page, "Scientific Calculator")

        # self.tabs.addTab(equation_solver_page, "Equation Solver")  # Member 3
        self.tabs.addTab(self.build_plot_page(), "Function Plotting")
        self.tabs.addTab(self.build_solver_page(), "Equation Solver")

        self.setCentralWidget(self.tabs)

        self.ui.btn_solver.clicked.connect(
            lambda: self.tabs.setCurrentIndex(1)
        )

        self.ui.btn_plot.clicked.connect(
            lambda: self.tabs.setCurrentIndex(2)
        )


    # Function Plotting Page
    def build_plot_page(self):

        self.plot_function_combo = QComboBox()
        self.plot_function_combo.addItems(self.plotter.get_function_names())

        self.plot_start_edit = QLineEdit("0")
        self.plot_end_edit = QLineEdit("2*pi")
        self.plot_button = QPushButton("Plot / Refresh")
        self.plot_status_label = QLabel("")

        controls = QHBoxLayout()
        controls.addWidget(QLabel("Function:"))
        controls.addWidget(self.plot_function_combo)
        controls.addWidget(QLabel("From x ="))
        controls.addWidget(self.plot_start_edit)
        controls.addWidget(QLabel("To x ="))
        controls.addWidget(self.plot_end_edit)
        controls.addWidget(self.plot_button)

        self.plot_figure = Figure(figsize=(6, 4), dpi=100)
        self.plot_canvas = FigureCanvasQTAgg(self.plot_figure)

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addLayout(controls)
        layout.addWidget(self.plot_canvas)
        layout.addWidget(self.plot_status_label)

        # Signals / slots
        self.plot_button.clicked.connect(self.on_plot_clicked)
        self.plot_start_edit.returnPressed.connect(self.on_plot_clicked)
        self.plot_end_edit.returnPressed.connect(self.on_plot_clicked)

        return page

    def on_plot_clicked(self):

        try:
            warning = self.plotter.plot(
                self.plot_figure,
                self.plot_function_combo.currentText(),
                self.plot_start_edit.text(),
                self.plot_end_edit.text())

            self.plot_canvas.draw()
            self.plot_status_label.setText(warning or "Plot updated.")

        except ValueError as error:
            QMessageBox.warning(self, "Plotting error", str(error))
            self.plot_status_label.setText("Plot failed.")

  # Equation Solver Page
    def build_solver_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        title = QLabel("Two Linear Equations Solver")
        layout.addWidget(title)

        self.solver_inputs = {}

        examples = {
            "a1": "2", "b1": "3", "c1": "12",
            "a2": "1", "b2": "-1", "c2": "1"
        }

        for i in (1, 2):

            row = QHBoxLayout()
            row.addWidget(QLabel(f"Equation {i}:"))

            for letter in ("a", "b", "c"):

                name = f"{letter}{i}"

                field = QLineEdit()
                field.setPlaceholderText(name)
                field.setText(examples[name])

                self.solver_inputs[name] = field

                row.addWidget(QLabel(name + ":"))
                row.addWidget(field)

            layout.addLayout(row)

        self.solve_button = QPushButton("Solve Equations")
        self.solver_result = QLabel("Result: ")

        layout.addWidget(self.solve_button)
        layout.addWidget(self.solver_result)
        layout.addStretch()

        self.solve_button.clicked.connect(self.on_solve_clicked)

        return page

    def on_solve_clicked(self):

        try:
            values = []

            for name in ("a1", "b1", "c1", "a2", "b2", "c2"):
                values.append(self.solver_inputs[name].text())

            self.solver.set_equations(*values)
            self.solver.solve()

            x = self.solver.get_x()
            y = self.solver.get_y()

            self.solver_result.setText(
                f"Result: x = {x:.6g}, y = {y:.6g}"
            )

        except ValueError as error:
            self.solver_result.setText("Result: Error")
            QMessageBox.warning(
                self, "Equation Error", str(error)
            )


    # Error Handling
    
    # Update the calculator display
    def update_display(self):

        text = self.expression or "0"

        # Adjust font size for long expressions
        font_size = max(18, 46 - max(0, len(text) - 14) * 2)

        self.ui.lbl_display.setStyleSheet(
            f"background-color: #d1d1d1; font-size: {font_size}px; "
            "font-weight: bold; padding: 8px;"
        )

        self.ui.lbl_display.setText(text)

    # Start a new expression after showing a result
    def _start_input(self, keep_result=False):

        if self.start_new_input:
            if not keep_result:
                self.expression = ""

            self.start_new_input = False

    # Check if multiplication is needed
    def _needs_multiply(self):

        return bool(self.expression) and (
            self.expression[-1].isdigit()
            or self.expression[-1] in ")πe"
            or self.expression.endswith("Ans")
        )

    # Add numbers without calculating
    def append_number(self, num):

        self._start_input()

        if (self.expression.endswith(")")
                or self.expression.endswith("Ans")
                or self.expression.endswith("π")
                or self.expression.endswith("e")):
            self.expression += "×"

        if num == ".":
            last_number = re.search(
                r"(?:\d+(?:\.\d*)?|\.\d+)$",
                self.expression
            )

            if last_number and "." in last_number.group():
                return

            if not last_number:
                num = "0."

        if self.expression == "0" and num != ".":
            self.expression = num
        else:
            self.expression += num

        self.update_display()

    # Add operations to the expression
    def set_operation(self, op):

        self._start_input(keep_result=True)

        op = {"*": "×", "/": "÷"}.get(op, op)

        if not self.expression:
            if op == "-":
                self.expression = "-"

        elif self.expression[-1] in "+-×÷^":

            if op == "-" and self.expression[-1] != "-":
                self.expression += "-"
            else:
                self.expression = self.expression[:-1] + op

        elif self.expression[-1] == "(":
            if op == "-":
                self.expression += "-"

        else:
            self.expression += op

        self.update_display()

    # Add opening and closing parentheses
    def append_parenthesis(self, bracket):

        self._start_input()

        if bracket == "(":

            if self._needs_multiply():
                self.expression += "×"

            self.expression += "("

        elif (self.expression.count("(") >
              self.expression.count(")")
              and self.expression
              and self.expression[-1] not in "+-×÷^("):

            self.expression += ")"

        self.update_display()

    # Add a scientific function without calculating
    def append_function(self, name):

        self._start_input()

        if self._needs_multiply():
            self.expression += "×"

        self.expression += name + "("
        self.update_display()

    # Scientific function buttons
    def calculate_unary(self, op):

        names = {
            "root": "sqrt",
            "log": "log",
            "ln": "ln",
            "exp": "exp"
        }

        self.append_function(names[op])

    # Trigonometry menu
    def calculate_trig(self, func):

        self.append_function(func)

    # Add pi or Euler's number
    def insert_constant(self, value):

        self._start_input()

        if self._needs_multiply():
            self.expression += "×"

        self.expression += "π" if value == math.pi else "e"
        self.update_display()

    # Use the previous answer
    def insert_ans(self):

        self._start_input()

        if self._needs_multiply():
            self.expression += "×"

        self.expression += "Ans"
        self.update_display()

    # Change the sign of the last number
    def toggle_sign(self):

        self._start_input(keep_result=True)

        match = re.search(
            r"(?:\d+(?:\.\d*)?|\.\d+)$",
            self.expression
        )

        if match:
            pos = match.start()

            if (pos > 0
                    and self.expression[pos - 1] == "-"
                    and (pos == 1
                         or self.expression[pos - 2] in "+-×÷^(")):

                self.expression = (
                    self.expression[:pos - 1] +
                    self.expression[pos:]
                )

            else:
                self.expression = (
                    self.expression[:pos] +
                    "-" +
                    self.expression[pos:]
                )

        elif (not self.expression
              or self.expression[-1] in "+×÷^("):

            self.expression += "-"

        self.update_display()

    # Calculate only when = is pressed
    def calculate_result(self):

        try:
            result = self.evaluator.evaluate(
                self.expression,
                self.last_answer
            )

            self.last_answer = result
            self.expression = format(result, ".12g")
            self.start_new_input = True

            self.update_display()

        except (ValueError, OverflowError, ZeroDivisionError) as error:
            self.show_error(str(error))

    # Show errors without crashing
    def show_error(self, message):

        self.expression = ""
        self.start_new_input = True

        self.ui.lbl_display.setText("Error: " + message)


    # Degree and Radian Modes
    def toggle_angle_mode(self):

        if self.trigEngine.GetAngleMode() == "Degree":
            self.trigEngine.SetAngleMode("Radian")
            self.ui.btn_anglemode.setText("RAD")

        else:
            self.trigEngine.SetAngleMode("Degree")
            self.ui.btn_anglemode.setText("DEG")

    # Clear Button
    
    # Clear the whole expression
    def clear_screen(self):

        self.expression = ""
        self.start_new_input = False

        self.update_display()

    # Delete the last character
    def backspace(self):

        self._start_input(keep_result=True)

        self.expression = self.expression[:-1]

        self.update_display()



if __name__ == "__main__":

    app = QApplication(sys.argv)
    window = CalculatorApp()
    window.show()

    sys.exit(app.exec_())
