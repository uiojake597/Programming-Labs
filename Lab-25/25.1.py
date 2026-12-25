import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QLineEdit, QPushButton, QLabel, QTabWidget
)


class ConverterTab(QWidget):
    """Вкладка с конвертером метров в сантиметры, миллиметры и километры."""

    def __init__(self):
        """Инициализация виджетов конвертера."""
        super().__init__()
        layout = QVBoxLayout(self)

        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Введите значение в метрах")
        layout.addWidget(self.input_field)

        self.convert_button = QPushButton("Перевести")
        self.convert_button.clicked.connect(self.convert)
        layout.addWidget(self.convert_button)

        self.result_cm = QLabel("Сантиметры: ")
        self.result_mm = QLabel("Миллиметры: ")
        self.result_km = QLabel("Километры: ")
        layout.addWidget(self.result_cm)
        layout.addWidget(self.result_mm)
        layout.addWidget(self.result_km)

    def convert(self):
        """Выполняет конвертацию и обновляет метки с результатами."""
        try:
            meters = float(self.input_field.text())
            cm = meters * 100
            mm = meters * 1000
            km = meters / 1000
            self.result_cm.setText(f"Сантиметры: {cm:.2f}")
            self.result_mm.setText(f"Миллиметры: {mm:.2f}")
            self.result_km.setText(f"Километры: {km:.6f}")
        except ValueError:
            self.result_cm.setText("Ошибка: введите число")
            self.result_mm.setText("")
            self.result_km.setText("")


class CalculatorTab(QWidget):
    """Вкладка с калькулятором арифметических выражений."""

    def __init__(self):
        """Инициализация виджетов калькулятора."""
        super().__init__()
        layout = QVBoxLayout(self)

        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Введите выражение (например, 2 + 3 * 4)")
        layout.addWidget(self.input_field)

        self.calc_button = QPushButton("Вычислить")
        self.calc_button.clicked.connect(self.calculate)
        layout.addWidget(self.calc_button)

        self.result_field = QLineEdit()
        self.result_field.setReadOnly(True)
        self.result_field.setPlaceholderText("Результат")
        layout.addWidget(self.result_field)

    def calculate(self):
        """Вычисляет выражение и выводит результат."""
        expression = self.input_field.text()
        try:
            # Ограничиваем допустимые символы для безопасности
            allowed = {"+", "-", "*", "/", "(", ")", ".", " "}
            if not all(c.isdigit() or c in allowed for c in expression):
                self.result_field.setText("Ошибка: недопустимые символы")
                return
            result = eval(expression)
            self.result_field.setText(str(result))
        except Exception:
            self.result_field.setText("Ошибка: неверное выражение")


class MainWindow(QMainWindow):
    """Главное окно с вкладками."""

    def __init__(self):
        """Инициализация главного окна и добавление вкладок."""
        super().__init__()
        self.setWindowTitle("Конвертер + Калькулятор")
        self.setFixedSize(400, 300)

        tabs = QTabWidget()
        tabs.addTab(ConverterTab(), "Конвертер")
        tabs.addTab(CalculatorTab(), "Калькулятор")
        self.setCentralWidget(tabs)


def main():
    """Точка входа в приложение."""
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
"""
1. Что такое Qt?
   Qt — это кроссплатформенный фреймворк для разработки приложений на C++ и Python (через PySide6).
   Предоставляет инструменты для GUI, сетей, баз данных, многопоточности и т.д.
   Ключевая особенность — механизм сигналов и слотов.

2. В чем отличие QtWidgets от QtGui?
   QtGui — модуль низкого уровня для работы с графикой, окнами, событиями и вводом/выводом.
   QtWidgets — модуль высокого уровня, содержащий готовые элементы интерфейса (виджеты),
   построенный поверх QtGui. В Qt5 виджеты были выделены в отдельный модуль.

3. Зачем нужен модуль QtCore? Можно ли создать приложение только с помощью этого модуля?
   QtCore — ядро Qt: сигналы/слоты, контейнеры, потоки, файлы, ввод/вывод.
   Можно создать консольное приложение только с QtCore, но для GUI-приложения нужны
   также QtGui и QtWidgets.

4. Перечислите все родительские классы для QPushButton
   Цепочка наследования:
   QPushButton → QAbstractButton → QWidget → QObject

5. Почему в документации к классу QPushButton нет описания сигнала clicked?
   Где его найти?
   Сигнал clicked() описан в родительском классе QAbstractButton, так как он общий
   для всех кнопок. Описание следует искать в документации к QAbstractButton.

"""    