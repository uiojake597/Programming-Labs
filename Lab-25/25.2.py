import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QGridLayout, QLineEdit, QPushButton, QComboBox
)


class Calculator(QMainWindow):
    """Главное окно калькулятора."""

    def __init__(self):
        """Инициализация окна, создание виджетов и подключение сигналов."""
        super().__init__()
        self.setWindowTitle("Калькулятор")
        self.setFixedSize(300, 400)

        # Центральный виджет и общий вертикальный layout
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        # Поле для отображения ввода и результата
        self.display = QLineEdit()
        self.display.setReadOnly(True)
        self.display.setAlignment(Qt.AlignRight)
        self.display.setFixedHeight(50)
        main_layout.addWidget(self.display)

        # Выпадающий список для выбора раскладки
        layout_selector = QComboBox()
        layout_selector.addItems(["Стандартная", "Альтернативная"])
        layout_selector.currentTextChanged.connect(self.switch_layout)
        main_layout.addWidget(layout_selector)

        # Стек для хранения двух виджетов с сетками (переключаем видимость)
        self.layout_stack = QWidget()
        stack_layout = QVBoxLayout(self.layout_stack)
        stack_layout.setContentsMargins(0, 0, 0, 0)

        # Создаём два виджета для каждой раскладки
        self.standard_widget = QWidget()
        self.standard_grid = self.create_standard_layout()
        self.standard_widget.setLayout(self.standard_grid)

        self.alternative_widget = QWidget()
        self.alternative_grid = self.create_alternative_layout()
        self.alternative_widget.setLayout(self.alternative_grid)

        # Добавляем оба виджета в стек, прячем альтернативный
        stack_layout.addWidget(self.standard_widget)
        stack_layout.addWidget(self.alternative_widget)
        self.alternative_widget.hide()

        main_layout.addWidget(self.layout_stack)

        # Текущее выражение и флаг для сброса после вычисления
        self.current_expression = ""
        self.reset_on_next_digit = False

    def create_standard_layout(self) -> QGridLayout:
        """
        Создаёт стандартную раскладку кнопок (как на обычном калькуляторе).

        Returns:
            QGridLayout: сетка с кнопками.
        """
        grid = QGridLayout()
        buttons = [
            ('7', 0, 0), ('8', 0, 1), ('9', 0, 2), ('/', 0, 3),
            ('4', 1, 0), ('5', 1, 1), ('6', 1, 2), ('*', 1, 3),
            ('1', 2, 0), ('2', 2, 1), ('3', 2, 2), ('-', 2, 3),
            ('0', 3, 0), ('.', 3, 1), ('C', 3, 2), ('+', 3, 3),
            ('=', 4, 0, 1, 4)  # кнопка "=" на всю ширину
        ]
        for item in buttons:
            if len(item) == 3:
                text, row, col = item
                btn = QPushButton(text)
                btn.clicked.connect(self.on_button_click)
                grid.addWidget(btn, row, col)
            elif len(item) == 5:  # для = с span
                text, row, col, rowspan, colspan = item
                btn = QPushButton(text)
                btn.clicked.connect(self.on_button_click)
                grid.addWidget(btn, row, col, rowspan, colspan)
        return grid

    def create_alternative_layout(self) -> QGridLayout:
        """
        Создаёт альтернативную раскладку с дополнительными кнопками (скобки, %).

        Returns:
            QGridLayout: сетка с кнопками.
        """
        grid = QGridLayout()
        buttons = [
            ('(', 0, 0), (')', 0, 1), ('%', 0, 2), ('C', 0, 3),
            ('7', 1, 0), ('8', 1, 1), ('9', 1, 2), ('/', 1, 3),
            ('4', 2, 0), ('5', 2, 1), ('6', 2, 2), ('*', 2, 3),
            ('1', 3, 0), ('2', 3, 1), ('3', 3, 2), ('-', 3, 3),
            ('0', 4, 0), ('.', 4, 1), ('=', 4, 2), ('+', 4, 3)
        ]
        for item in buttons:
            if len(item) == 3:
                text, row, col = item
                btn = QPushButton(text)
                btn.clicked.connect(self.on_button_click)
                grid.addWidget(btn, row, col)
            elif len(item) == 5:
                text, row, col, rowspan, colspan = item
                btn = QPushButton(text)
                btn.clicked.connect(self.on_button_click)
                grid.addWidget(btn, row, col, rowspan, colspan)
        return grid

    def switch_layout(self, layout_name: str):
        """
        Переключает видимость сеток в зависимости от выбранной раскладки.

        Args:
            layout_name: название выбранной раскладки ("Стандартная" или "Альтернативная").
        """
        if layout_name == "Стандартная":
            self.standard_widget.show()
            self.alternative_widget.hide()
        else:
            self.standard_widget.hide()
            self.alternative_widget.show()

    def on_button_click(self):
        """
        Обрабатывает нажатие на любую кнопку калькулятора.
        """
        btn = self.sender()
        text = btn.text()

        if text == 'C':
            self.clear_display()
            return

        if text == '=':
            self.evaluate_expression()
            return

        # Если после вычисления нажата цифра или точка, начинаем новое выражение
        if self.reset_on_next_digit:
            if text.isdigit() or text == '.':
                self.current_expression = ""
                self.reset_on_next_digit = False

        self.current_expression += text
        self.display.setText(self.current_expression)

    def clear_display(self):
        """Очищает поле ввода и сбрасывает состояние."""
        self.current_expression = ""
        self.display.setText("")
        self.reset_on_next_digit = False

    def evaluate_expression(self):
        """Вычисляет текущее выражение и отображает результат."""
        try:
            expr = self.current_expression
            # Безопасность: разрешены только цифры, операторы, скобки, точка и пробел
            allowed = set("0123456789+-*/().% ")
            if not all(ch in allowed for ch in expr):
                self.display.setText("Ошибка")
                self.reset_on_next_digit = True
                return
            # Заменяем % на /100
            expr = expr.replace('%', '/100')
            result = eval(expr)
            self.display.setText(str(result))
            self.current_expression = str(result)
            self.reset_on_next_digit = True
        except Exception:
            self.display.setText("Ошибка")
            self.reset_on_next_digit = True


def main():
    """Точка входа в приложение."""
    app = QApplication(sys.argv)
    window = Calculator()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()