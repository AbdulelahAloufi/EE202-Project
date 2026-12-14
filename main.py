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
import modules.Calculator_engine
import modules.Trigonometry_engine
import modules.input_validator
from modules.function_plotter import FunctionPlotter
from modules.equation_solver import EquationSolver


class CalculatorApp(QMainWindow):

    def __init__(self):
        super().__init__()

        # Setup the UI created by Qt Designer
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        # Our team's calculator engines
        self.calcEngine = modules.Calculator_engine.CalculatorEngine()
        self.trigEngine = modules.Trigonometry_engine.TrigonometryEngine()
        self.validator = modules.input_validator.InputValidator()
        self.plotter = FunctionPlotter()
        self.solver = EquationSolver()

        # Application State Variables
        self.expression = ""
        self.cursor_pos = 0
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

        # Cursor navigation (< is btn_Ra and > is btn_La in main_window.py)
        self.ui.btn_Ra.clicked.connect(self.move_cursor_left)
        self.ui.btn_La.clicked.connect(self.move_cursor_right)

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

        calculator_page = self.takeCentralWidget()

        self.tabs = QTabWidget()
        self.tabs.addTab(calculator_page, "Scientific Calculator")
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

    # Update the calculator display with cursor indicator
    def update_display(self):

        if not self.expression:
            text = "0"
        elif self.start_new_input:
            text = self.expression
        else:
            pos = max(0, min(self.cursor_pos, len(self.expression)))
            text = self.expression[:pos] + "|" + self.expression[pos:]

        # Adjust font size for long expressions
        font_size = max(18, 46 - max(0, len(text) - 14) * 2)

        self.ui.lbl_display.setStyleSheet(
            f"background-color: #d1d1d1; font-size: {font_size}px; "
            "font-weight: bold; padding: 8px;"
        )

        self.ui.lbl_display.setText(text)

    # Move cursor left (< button)
    def move_cursor_left(self):

        if self.start_new_input:
            self.start_new_input = False
            self.cursor_pos = len(self.expression)

        if self.cursor_pos > 0:
            left = self.expression[:self.cursor_pos]
            if left.endswith("Ans"):
                self.cursor_pos -= 3
            else:
                self.cursor_pos -= 1

        self.update_display()

    # Move cursor right (> button)
    def move_cursor_right(self):

        if self.start_new_input:
            self.start_new_input = False
            self.cursor_pos = len(self.expression)

        if self.cursor_pos < len(self.expression):
            right = self.expression[self.cursor_pos:]
            if right.startswith("Ans"):
                self.cursor_pos += 3
            else:
                self.cursor_pos += 1

        self.update_display()

    # Insert text at the current cursor position
    def _insert_at_cursor(self, text):

        self.expression = (
            self.expression[:self.cursor_pos]
            + text
            + self.expression[self.cursor_pos:]
        )
        self.cursor_pos += len(text)

    # Start a new expression after showing a result
    def _start_input(self, keep_result=False):

        if self.start_new_input:
            if not keep_result:
                self.expression = ""
                self.cursor_pos = 0
            else:
                self.cursor_pos = len(self.expression)

            self.start_new_input = False

    # Check if multiplication is needed before the cursor
    def _needs_multiply(self):

        left = self.expression[:self.cursor_pos]
        return bool(left) and (
            left[-1].isdigit()
            or left[-1] in ")πe"
            or left.endswith("Ans")
        )

    # Add numbers at the cursor without calculating
    def append_number(self, num):

        self._start_input()

        left = self.expression[:self.cursor_pos]

        if (left.endswith(")")
                or left.endswith("Ans")
                or left.endswith("π")
                or left.endswith("e")):
            self._insert_at_cursor("×")
            left = self.expression[:self.cursor_pos]

        if num == ".":
            last_number = re.search(
                r"(?:\d+(?:\.\d*)?|\.\d+)$",
                left
            )
            right = self.expression[self.cursor_pos:]

            if (last_number and "." in last_number.group()) or re.match(r"^\d*\.", right):
                return

            if not last_number:
                num = "0."

        if self.expression == "0" and self.cursor_pos == 1 and num != ".":
            self.expression = num
            self.cursor_pos = len(num)
        else:
            self._insert_at_cursor(num)

        self.update_display()

    # Add operations at the cursor
    def set_operation(self, op):

        self._start_input(keep_result=True)

        op = {"*": "×", "/": "÷"}.get(op, op)
        left = self.expression[:self.cursor_pos]

        if not left:
            if op == "-":
                self._insert_at_cursor("-")

        elif left[-1] in "+-×÷^":

            if op == "-" and left[-1] != "-":
                self._insert_at_cursor("-")
            else:
                self.expression = (
                    left[:-1] + op + self.expression[self.cursor_pos:]
                )

        elif left[-1] == "(":
            if op == "-":
                self._insert_at_cursor("-")

        else:
            self._insert_at_cursor(op)

        self.update_display()

    # Add opening and closing parentheses at the cursor
    def append_parenthesis(self, bracket):

        self._start_input()

        left = self.expression[:self.cursor_pos]

        if bracket == "(":

            if self._needs_multiply():
                self._insert_at_cursor("×")

            self._insert_at_cursor("(")

        elif (left.count("(") >
              left.count(")")
              and left
              and left[-1] not in "+-×÷^("):

            self._insert_at_cursor(")")

        self.update_display()

    # Add a scientific function at the cursor
    def append_function(self, name):

        self._start_input()

        if self._needs_multiply():
            self._insert_at_cursor("×")

        self._insert_at_cursor(name + "(")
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

    # Add pi or Euler's number at the cursor
    def insert_constant(self, value):

        self._start_input()

        if self._needs_multiply():
            self._insert_at_cursor("×")

        self._insert_at_cursor("π" if value == math.pi else "e")
        self.update_display()

    # Use the previous answer at the cursor
    def insert_ans(self):

        self._start_input()

        if self._needs_multiply():
            self._insert_at_cursor("×")

        self._insert_at_cursor("Ans")
        self.update_display()

    # Change the sign of the number before the cursor
    def toggle_sign(self):

        self._start_input(keep_result=True)

        left = self.expression[:self.cursor_pos]
        right = self.expression[self.cursor_pos:]

        match = re.search(
            r"(?:\d+(?:\.\d*)?|\.\d+)$",
            left
        )

        if match:
            pos = match.start()

            if (pos > 0
                    and left[pos - 1] == "-"
                    and (pos == 1
                         or left[pos - 2] in "+-×÷^(")):

                self.expression = (
                    left[:pos - 1] +
                    left[pos:] +
                    right
                )
                self.cursor_pos -= 1

            else:
                self.expression = (
                    left[:pos] +
                    "-" +
                    left[pos:] +
                    right
                )
                self.cursor_pos += 1

        elif (not left
              or left[-1] in "+×÷^("):

            self._insert_at_cursor("-")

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
            self.cursor_pos = len(self.expression)
            self.start_new_input = True

            self.update_display()

        except (ValueError, OverflowError, ZeroDivisionError) as error:
            self.show_error(str(error))

    # Show errors without crashing
    def show_error(self, message):

        self.expression = ""
        self.cursor_pos = 0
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

    # Clear the whole expression
    def clear_screen(self):

        self.expression = ""
        self.cursor_pos = 0
        self.start_new_input = False

        self.update_display()

    # Delete the character or token before the cursor
    def backspace(self):

        self._start_input(keep_result=True)

        if self.cursor_pos > 0:
            left = self.expression[:self.cursor_pos]
            right = self.expression[self.cursor_pos:]

            if left.endswith("Ans"):
                self.expression = left[:-3] + right
                self.cursor_pos -= 3
            else:
                self.expression = left[:-1] + right
                self.cursor_pos -= 1

        self.update_display()


if __name__ == "__main__":

    app = QApplication(sys.argv)
    window = CalculatorApp()
    window.show()

    sys.exit(app.exec_())
