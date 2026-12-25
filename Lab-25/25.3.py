import sys
from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import QSize, Qt, Slot
from PySide6.QtGui import QAction, QIcon, QKeySequence
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QHBoxLayout,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStatusBar,
    QStyle,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

# Сведения для окна «О программе».
APP_NAME = "MyToDo"
APP_VERSION = "1.0.0"
APP_AUTHOR = "Ряхин С.А., группа 151518"
APP_CREATED = "25.06.2026"

# Текстовые метки состояния задачи (как на макете заказчика).
STATUS_WORK = "☐"
STATUS_DONE = "☒"

# Роли, под которыми в элементе списка хранятся данные задачи.
TITLE_ROLE = Qt.ItemDataRole.UserRole
DONE_ROLE = Qt.ItemDataRole.UserRole + 1

ICON_SIZE = 16
MESSAGE_TIMEOUT_MS = 3000

ICONS_DIR = Path(__file__).resolve().parent / "icons"
StandardPixmap = QStyle.StandardPixmap

# Условное имя иконки -> (файл в каталоге icons, запасная иконка Qt).
ICONS = {
    "app": ("to-do-list.png", StandardPixmap.SP_FileDialogDetailedView),
    "add": ("plus.png", StandardPixmap.SP_FileDialogNewFolder),
    "delete": ("cross.png", StandardPixmap.SP_TrashIcon),
    "done": ("tick.png", StandardPixmap.SP_DialogApplyButton),
    "undone": ("arrow-curve-180-left.png", StandardPixmap.SP_BrowserReload),
    "about": ("information.png", StandardPixmap.SP_MessageBoxInformation),
    "exit": ("door-open-out.png", StandardPixmap.SP_DialogCloseButton),
}

ABOUT_TEXT = (
    f"<h3>{APP_NAME}</h3>"
    "<p>Приложение для ведения списка задач (ToDo List).<br>"
    "Лабораторная работа № 3, Python + PySide6.</p>"
    f"<p><b>Автор:</b> {APP_AUTHOR}<br>"
    f"<b>Версия:</b> {APP_VERSION}<br>"
    f"<b>Дата создания:</b> {APP_CREATED}</p>"
    "<p>Иконки: Fugue Icons, Yusuke Kamiyamane (CC BY 3.0).</p>"
)


def load_icon(name: str) -> QIcon:
    """Вернуть иконку по её условному имени из словаря ``ICONS``.

    Иконка загружается из каталога ``icons`` рядом с программой.
    Если файла там нет, возвращается стандартная иконка Qt, поэтому
    приложение запускается и без набора иконок.
    """
    file_name, fallback = ICONS[name]
    path = ICONS_DIR / file_name
    if path.is_file():
        return QIcon(str(path))
    return QApplication.style().standardIcon(fallback)


class MainWindow(QMainWindow):
    """Главное окно приложения «ToDo List»."""

    def __init__(self) -> None:
        """Создать окно, действия, меню, панель и виджеты."""
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(load_icon("app"))
        self.resize(460, 540)
        self.setStatusBar(QStatusBar(self))

        self._create_actions()
        self._create_menu()
        self._create_toolbar()
        self._create_central_widget()
        self._update_actions()

    # ----- Построение интерфейса -----

    def _create_actions(self) -> None:
        """Создать действия, общие для меню, панели и кнопок."""
        self.add_action = self._make_action(
            "add", "&Добавить", "Ctrl+N",
            "Добавить новую задачу в список", self.add_task,
        )
        self.delete_action = self._make_action(
            "delete", "&Удалить", "Del",
            "Удалить выбранные задачи из списка", self.delete_tasks,
        )
        self.done_action = self._make_action(
            "done", "&Выполнено", "Ctrl+D",
            "Отметить выбранные задачи как выполненные", self.mark_done,
        )
        self.undone_action = self._make_action(
            "undone", "&Не выполнено", "Ctrl+Shift+D",
            "Отметить выбранные задачи как невыполненные", self.mark_undone,
        )
        self.about_action = self._make_action(
            "about", "&О программе", "F1",
            "Показать сведения о программе", self.show_about,
        )
        self.exit_action = self._make_action(
            "exit", "В&ыход", "Ctrl+Q",
            "Закрыть приложение", self.close,
        )

    def _make_action(
        self,
        icon_name: str,
        text: str,
        shortcut: str,
        tip: str,
        slot: Callable[[], object],
    ) -> QAction:
        """Создать действие и связать его с обработчиком ``slot``.

        Действие получает иконку ``icon_name``, подпись ``text``,
        горячую клавишу ``shortcut`` и подсказку ``tip``, которая
        показывается в строке состояния и во всплывающей подсказке.
        """
        action = QAction(load_icon(icon_name), text, self)
        action.setShortcut(QKeySequence(shortcut))
        action.setStatusTip(tip)
        action.setToolTip(f"{tip} ({shortcut})")
        action.triggered.connect(slot)
        return action

    def _create_menu(self) -> None:
        """Создать главное меню приложения."""
        task_menu = self.menuBar().addMenu("&Задача")
        task_menu.addAction(self.add_action)
        task_menu.addAction(self.delete_action)
        task_menu.addSeparator()
        task_menu.addAction(self.done_action)
        task_menu.addAction(self.undone_action)
        task_menu.addSeparator()
        task_menu.addAction(self.exit_action)

        help_menu = self.menuBar().addMenu("&Справка")
        help_menu.addAction(self.about_action)

    def _create_toolbar(self) -> None:
        """Создать панель инструментов с основными функциями."""
        toolbar = QToolBar("Панель инструментов", self)
        toolbar.setIconSize(QSize(ICON_SIZE, ICON_SIZE))
        toolbar.setToolButtonStyle(
            Qt.ToolButtonStyle.ToolButtonTextUnderIcon
        )
        toolbar.setMovable(False)
        toolbar.addAction(self.add_action)
        toolbar.addAction(self.delete_action)
        toolbar.addSeparator()
        toolbar.addAction(self.done_action)
        toolbar.addAction(self.undone_action)
        toolbar.addSeparator()
        toolbar.addAction(self.about_action)
        self.addToolBar(toolbar)

    def _create_central_widget(self) -> None:
        """Создать список задач, поле ввода и кнопки управления."""
        self.task_list = QListWidget()
        self.task_list.setSelectionMode(
            QAbstractItemView.SelectionMode.ExtendedSelection
        )
        self.task_list.setContextMenuPolicy(
            Qt.ContextMenuPolicy.ActionsContextMenu
        )
        self.task_list.addActions(
            [self.done_action, self.undone_action, self.delete_action]
        )
        self.task_list.itemSelectionChanged.connect(self._update_actions)

        self.task_input = QLineEdit()
        self.task_input.setPlaceholderText("Введите название новой задачи")
        self.task_input.returnPressed.connect(self.add_action.trigger)

        status_buttons = QHBoxLayout()
        status_buttons.addWidget(self._make_button(self.done_action))
        status_buttons.addWidget(self._make_button(self.undone_action))

        layout = QVBoxLayout()
        layout.addWidget(self.task_list)
        layout.addWidget(self._make_button(self.delete_action))
        layout.addLayout(status_buttons)
        layout.addWidget(self.task_input)
        layout.addWidget(self._make_button(self.add_action))

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)
        self.task_input.setFocus()

    @staticmethod
    def _make_button(action: QAction) -> QPushButton:
        """Создать кнопку, дублирующую действие ``action``."""
        button = QPushButton(action.icon(), action.text())
        button.setToolTip(action.toolTip())
        button.setStatusTip(action.statusTip())
        button.setEnabled(action.isEnabled())
        button.clicked.connect(action.trigger)
        action.enabledChanged.connect(button.setEnabled)
        return button

    # ----- Обработчики действий -----

    @Slot()
    def add_task(self) -> None:
        """Добавить в список задачу с названием из поля ввода."""
        title = self.task_input.text().strip()
        self.task_input.setFocus()
        if not title:
            self._show_message("Введите название задачи")
            return
        item = QListWidgetItem()
        item.setData(TITLE_ROLE, title)
        self._set_done(item, False)
        self.task_list.addItem(item)
        self.task_list.scrollToItem(item)
        self.task_input.clear()
        self._show_message(f"Добавлена задача «{title}»")

    @Slot()
    def delete_tasks(self) -> None:
        """Удалить из списка все выбранные задачи."""
        items = self.task_list.selectedItems()
        for item in items:
            self.task_list.takeItem(self.task_list.row(item))
        self._show_message(f"Удалено задач: {len(items)}")

    @Slot()
    def mark_done(self) -> None:
        """Отметить выбранные задачи как выполненные."""
        self._mark_selected(True)

    @Slot()
    def mark_undone(self) -> None:
        """Отметить выбранные задачи как невыполненные."""
        self._mark_selected(False)

    @Slot()
    def show_about(self) -> None:
        """Показать окно со сведениями о программе."""
        QMessageBox.about(self, "О программе", ABOUT_TEXT)

    # ----- Вспомогательные методы -----

    def _mark_selected(self, done: bool) -> None:
        """Установить отметку ``done`` всем выбранным задачам."""
        for item in self.task_list.selectedItems():
            self._set_done(item, done)
        self._update_actions()

    @staticmethod
    def _set_done(item: QListWidgetItem, done: bool) -> None:
        """Сохранить в элементе отметку о выполнении и обновить вид."""
        status = STATUS_DONE if done else STATUS_WORK
        item.setData(DONE_ROLE, done)
        item.setText(f"[{status}] {item.data(TITLE_ROLE)}")
        font = item.font()
        font.setStrikeOut(done)
        item.setFont(font)

    @Slot()
    def _update_actions(self) -> None:
        """Включить только те действия, которые сейчас применимы."""
        states = [
            item.data(DONE_ROLE) for item in self.task_list.selectedItems()
        ]
        self.delete_action.setEnabled(bool(states))
        self.done_action.setEnabled(not all(states))
        self.undone_action.setEnabled(any(states))

    def _show_message(self, text: str) -> None:
        """Показать временное сообщение в строке состояния."""
        self.statusBar().showMessage(text, MESSAGE_TIMEOUT_MS)


def main() -> int:
    """Запустить приложение и вернуть код его завершения."""
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())