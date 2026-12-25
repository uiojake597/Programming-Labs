import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

from PySide6.QtCore import QSettings, Qt, Signal
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

ORGANIZATION = "PySideLabs"
APP_NAME = "TextFileManager"
AUTHOR = "Ряхин С.А."  

ALLOWED_EXTENSIONS = {".txt", ".md"}
FILE_FILTER = "Текстовые файлы (*.txt *.md)"


class EditorWindow(QMainWindow):
    """Отдельное окно просмотра и редактирования одного файла."""

    closed = Signal(str)
    saved = Signal()

    def __init__(self, path: Path, text: str) -> None:
        super().__init__()

        self.path = path

        self.resize(700, 500)
        self.text_edit = QPlainTextEdit()
        self.text_edit.setPlainText(text)
        self.text_edit.document().setModified(False)
        self.setCentralWidget(self.text_edit)

        save_action = QAction("Сохранить", self)
        save_action.setShortcut(QKeySequence("Ctrl+S"))
        save_action.triggered.connect(self.save_file)

        close_action = QAction("Закрыть", self)
        close_action.setShortcut(QKeySequence("Ctrl+W"))
        close_action.triggered.connect(self.close)

        file_menu = self.menuBar().addMenu("Файл")
        file_menu.addAction(save_action)
        file_menu.addAction(close_action)

        toolbar = self.addToolBar("Операции с файлом")
        toolbar.setMovable(False)
        toolbar.addAction(save_action)
        toolbar.addAction(close_action)

        self.text_edit.document().modificationChanged.connect(
            self._update_title
        )
        self.statusBar().showMessage(f"UTF-8 | {self.path}")
        self._update_title()

    def _update_title(self, *_args) -> None:
        """Добавляет звёздочку к названию при наличии изменений."""
        mark = "*" if self.text_edit.document().isModified() else ""
        self.setWindowTitle(f"{mark}{self.path.name} — редактор")

    def save_file(self) -> bool:
        """Сохраняет содержимое редактора в текущий файл."""
        try:
            self.path.write_text(
                self.text_edit.toPlainText(),
                encoding="utf-8",
            )
        except (OSError, UnicodeError) as error:
            QMessageBox.critical(
                self,
                "Ошибка сохранения",
                str(error),
            )
            return False

        self.text_edit.document().setModified(False)
        self.saved.emit()
        self.statusBar().showMessage(
            f"Файл сохранён: {self.path}",
            5000,
        )
        return True

    def _maybe_save(self) -> bool:
        """Предлагает сохранить изменения перед закрытием окна."""
        if not self.text_edit.document().isModified():
            return True

        answer = QMessageBox.warning(
            self,
            "Несохранённые изменения",
            f"Сохранить изменения в файле «{self.path.name}»?",
            QMessageBox.StandardButton.Save
            | QMessageBox.StandardButton.Discard
            | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Save,
        )

        if answer == QMessageBox.StandardButton.Save:
            return self.save_file()

        if answer == QMessageBox.StandardButton.Discard:
            self.text_edit.document().setModified(False)
            return True

        return False

    def closeEvent(self, event) -> None:
        """Проверяет несохранённые изменения при закрытии окна."""
        if not self._maybe_save():
            event.ignore()
            return

        self.closed.emit(str(self.path))
        event.accept()


class FileInfoDialog(QDialog):
    """Дополнительное окно с информацией о выбранном файле."""

    def __init__(self, path: Path, parent=None) -> None:
        super().__init__(parent)

        self.setWindowTitle("Информация о файле")
        self.resize(600, 250)

        stat = path.stat()
        modified = datetime.fromtimestamp(
            stat.st_mtime
        ).strftime("%d.%m.%Y %H:%M:%S")

        information = (
            f"Имя файла: {path.name}\n"
            f"Формат: {path.suffix.lower().lstrip('.').upper()}\n"
            f"Размер: {stat.st_size} байт\n"
            f"Дата изменения: {modified}\n\n"
            f"Полный путь:\n{path}"
        )

        layout = QVBoxLayout(self)

        label = QLabel(information)
        label.setWordWrap(True)
        label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        layout.addWidget(label)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Close
        )
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)


class MainWindow(QMainWindow):
    """Главное окно приложения и управление хранилищем."""

    def __init__(self, storage: Optional[Path]) -> None:
        super().__init__()

        self.settings = QSettings(ORGANIZATION, APP_NAME)
        self.storage: Optional[Path] = None
        self.editors: dict[Path, EditorWindow] = {}

        self.setWindowTitle("Менеджер текстовых файлов")
        self.resize(900, 650)

        self._create_actions()
        self._build_interface()
        self._create_menus_and_toolbar()
        self._set_storage(storage)

    def _make_action(self, text, slot, shortcut=None):
        """Создаёт действие для меню и панели инструментов."""
        action = QAction(text, self)

        if shortcut:
            action.setShortcut(QKeySequence(shortcut))

        action.triggered.connect(slot)
        return action

    def _create_actions(self) -> None:
        """Создаёт действия приложения."""
        self.new_file_action = self._make_action(
            "Создать файл",
            self.create_file,
            "Ctrl+N",
        )
        self.open_file_action = self._make_action(
            "Открыть файл",
            self.open_file_dialog,
            "Ctrl+O",
        )
        self.delete_file_action = self._make_action(
            "Удалить файл",
            self.delete_file,
        )
        self.file_info_action = self._make_action(
            "Информация о файле",
            self.show_file_info,
            "Ctrl+I",
        )

        self.create_storage_action = self._make_action(
            "Создать хранилище",
            self.create_storage,
        )
        self.open_storage_action = self._make_action(
            "Открыть хранилище",
            self.open_storage,
        )
        self.rename_storage_action = self._make_action(
            "Переименовать хранилище",
            self.rename_storage,
        )
        self.move_storage_action = self._make_action(
            "Переместить хранилище",
            self.move_storage,
        )
        self.delete_storage_action = self._make_action(
            "Удалить хранилище",
            self.delete_storage,
        )
        self.refresh_action = self._make_action(
            "Обновить список",
            self.refresh_files,
            "Ctrl+R",
        )

        self.exit_action = self._make_action(
            "Выход",
            self.close,
            "Ctrl+Q",
        )
        self.about_action = self._make_action(
            "О программе",
            self.show_about,
        )

    def _build_interface(self) -> None:
        """Создаёт список файлов и инструменты управления."""
        central_widget = QWidget()
        main_layout = QVBoxLayout(central_widget)

        self.storage_label = QLabel()
        self.storage_label.setWordWrap(True)
        self.storage_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        main_layout.addWidget(self.storage_label)

        main_layout.addWidget(QLabel("Файлы хранилища:"))

        self.file_list = QListWidget()
        self.file_list.itemDoubleClicked.connect(
            lambda _item: self.open_selected_file()
        )
        main_layout.addWidget(self.file_list, 1)

        file_buttons_layout = QHBoxLayout()

        file_buttons = (
            ("Создать", self.create_file),
            ("Открыть", self.open_selected_file),
            ("Удалить", self.delete_file),
            ("Информация", self.show_file_info),
        )

        for text, slot in file_buttons:
            button = QPushButton(text)
            button.clicked.connect(slot)
            file_buttons_layout.addWidget(button)

        main_layout.addLayout(file_buttons_layout)

        storage_group = QGroupBox("Управление хранилищем")
        storage_grid = QGridLayout(storage_group)

        storage_buttons = (
            ("Создать", self.create_storage),
            ("Открыть", self.open_storage),
            ("Обновить", self.refresh_files),
            ("Переименовать", self.rename_storage),
            ("Переместить", self.move_storage),
            ("Удалить", self.delete_storage),
        )

        for index, (text, slot) in enumerate(storage_buttons):
            button = QPushButton(text)
            button.clicked.connect(slot)
            storage_grid.addWidget(
                button,
                index // 3,
                index % 3,
            )

        main_layout.addWidget(storage_group)
        self.setCentralWidget(central_widget)

    def _create_menus_and_toolbar(self) -> None:
        """Создаёт меню и панель инструментов главного окна."""
        file_menu = self.menuBar().addMenu("Файл")
        file_menu.addAction(self.new_file_action)
        file_menu.addAction(self.open_file_action)
        file_menu.addAction(self.delete_file_action)
        file_menu.addAction(self.file_info_action)
        file_menu.addSeparator()
        file_menu.addAction(self.exit_action)

        storage_menu = self.menuBar().addMenu("Хранилище")
        storage_menu.addAction(self.create_storage_action)
        storage_menu.addAction(self.open_storage_action)
        storage_menu.addSeparator()
        storage_menu.addAction(self.rename_storage_action)
        storage_menu.addAction(self.move_storage_action)
        storage_menu.addAction(self.delete_storage_action)
        storage_menu.addSeparator()
        storage_menu.addAction(self.refresh_action)

        help_menu = self.menuBar().addMenu("Справка")
        help_menu.addAction(self.about_action)

        toolbar = self.addToolBar("Основные операции")
        toolbar.setMovable(False)

        for action in (
            self.new_file_action,
            self.open_file_action,
            self.delete_file_action,
            self.file_info_action,
        ):
            toolbar.addAction(action)

        toolbar.addSeparator()

        for action in (
            self.create_storage_action,
            self.open_storage_action,
            self.rename_storage_action,
            self.move_storage_action,
            self.delete_storage_action,
        ):
            toolbar.addAction(action)

    def _set_storage(self, storage: Optional[Path]) -> None:
        """Устанавливает текущее хранилище и запоминает его путь."""
        self.storage = storage.resolve() if storage else None

        if self.storage:
            self.settings.setValue(
                "storagePath",
                str(self.storage),
            )
            self.storage_label.setText(
                f"Текущее хранилище:\n{self.storage}"
            )
        else:
            self.settings.remove("storagePath")
            self.storage_label.setText(
                "Хранилище не выбрано. "
                "Создайте или откройте его через меню «Хранилище»."
            )

        self._update_action_state()
        self.refresh_files()

    def _update_action_state(self) -> None:
        """Отключает операции, если хранилище не выбрано."""
        enabled = self.storage is not None

        for action in (
            self.new_file_action,
            self.open_file_action,
            self.delete_file_action,
            self.file_info_action,
            self.rename_storage_action,
            self.move_storage_action,
            self.delete_storage_action,
            self.refresh_action,
        ):
            action.setEnabled(enabled)

    def _require_storage(self) -> bool:
        """Проверяет наличие доступного хранилища."""
        if self.storage is None:
            QMessageBox.information(
                self,
                "Хранилище не выбрано",
                "Сначала создайте или откройте хранилище.",
            )
            return False

        if not self.storage.is_dir():
            QMessageBox.warning(
                self,
                "Хранилище недоступно",
                f"Каталог не найден:\n{self.storage}",
            )
            return False

        return True

    def refresh_files(self) -> None:
        """Обновляет список TXT- и MD-файлов в хранилище."""
        self.file_list.clear()
        storage = self.storage

        if storage is None or not storage.is_dir():
            self.statusBar().showMessage(
                "Хранилище не выбрано или недоступно"
            )
            return

        try:
            files = sorted(
                (
                    path
                    for path in storage.iterdir()
                    if path.is_file()
                    and not path.is_symlink()
                    and path.suffix.lower() in ALLOWED_EXTENSIONS
                ),
                key=lambda path: path.name.lower(),
            )
        except OSError as error:
            self.statusBar().showMessage(str(error))
            return

        for path in files:
            item = QListWidgetItem(path.name)
            item.setData(Qt.ItemDataRole.UserRole, str(path))
            item.setToolTip(str(path))
            self.file_list.addItem(item)

        self.statusBar().showMessage(
            f"Файлов: {len(files)} | {storage}"
        )

    def _selected_path(self) -> Optional[Path]:
        """Возвращает путь к файлу, выбранному в списке."""
        item = self.file_list.currentItem()

        if item is None:
            return None

        return Path(item.data(Qt.ItemDataRole.UserRole))

    @staticmethod
    def _valid_name(name: str) -> bool:
        """Проверяет, что название не содержит путь к каталогу."""
        return (
            bool(name)
            and name not in {".", ".."}
            and "/" not in name
            and "\\" not in name
            and not Path(name).is_absolute()
        )

    @staticmethod
    def _is_protected_directory(path: Path) -> bool:
        """Запрещает опасные операции с корневым и домашним каталогом."""
        path = path.resolve()
        return (
            path == Path(path.anchor)
            or path == Path.home().resolve()
        )

    def _close_all_editors(self) -> bool:
        """Закрывает окна редакторов с проверкой изменений."""
        for editor in list(self.editors.values()):
            if not editor.close():
                return False

        return True

    def create_file(self) -> None:
        """Создаёт новый TXT- или MD-файл в хранилище."""
        if not self._require_storage():
            return

        name, accepted = QInputDialog.getText(
            self,
            "Новый файл",
            "Введите имя файла, например note.txt или note.md:",
            QLineEdit.EchoMode.Normal,
            "note.txt",
        )

        if not accepted:
            return

        name = name.strip()

        if not self._valid_name(name):
            QMessageBox.warning(
                self,
                "Некорректное имя",
                "Введите только имя файла без пути к каталогу.",
            )
            return

        storage = self.storage
        assert storage is not None

        path = storage / name

        if not path.suffix:
            path = path.with_suffix(".txt")

        if (
            path.suffix.lower() not in ALLOWED_EXTENSIONS
            or not path.stem
        ):
            QMessageBox.warning(
                self,
                "Некорректный формат",
                "Разрешены только расширения .txt и .md.",
            )
            return

        if path.exists():
            QMessageBox.warning(
                self,
                "Файл существует",
                "Файл с таким именем уже существует.",
            )
            return

        try:
            path.write_text("", encoding="utf-8")
        except OSError as error:
            QMessageBox.critical(
                self,
                "Ошибка создания",
                str(error),
            )
            return

        self.refresh_files()
        self.open_file(path)

    def open_file_dialog(self) -> None:
        """Открывает диалог выбора файла из текущего хранилища."""
        if not self._require_storage():
            return

        file_name, _ = QFileDialog.getOpenFileName(
            self,
            "Открыть текстовый файл",
            str(self.storage),
            FILE_FILTER,
        )

        if file_name:
            self.open_file(Path(file_name))

    def open_selected_file(self) -> None:
        """Открывает файл, выбранный в списке."""
        path = self._selected_path()

        if path is None:
            QMessageBox.information(
                self,
                "Открытие файла",
                "Сначала выберите файл в списке.",
            )
            return

        self.open_file(path)

    def open_file(self, path: Path) -> None:
        """Открывает файл в отдельном окне редактора."""
        if not self._require_storage():
            return

        storage = self.storage
        assert storage is not None

        path = path.resolve()

        if (
            path.parent != storage
            or path.suffix.lower() not in ALLOWED_EXTENSIONS
            or not path.is_file()
        ):
            QMessageBox.warning(
                self,
                "Открытие запрещено",
                "Можно открывать только TXT- и MD-файлы "
                "непосредственно из текущего хранилища.",
            )
            return

        existing_editor = self.editors.get(path)

        if existing_editor is not None:
            existing_editor.show()
            existing_editor.raise_()
            existing_editor.activateWindow()
            return

        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            QMessageBox.critical(
                self,
                "Ошибка открытия",
                f"Не удалось открыть файл:\n{error}\n\n"
                "Поддерживаемая кодировка: UTF-8.",
            )
            return

        editor = EditorWindow(path, text)
        self.editors[path] = editor

        editor.closed.connect(self._editor_closed)
        editor.saved.connect(self.refresh_files)
        editor.show()

    def _editor_closed(self, path: str) -> None:
        """Удаляет закрытый редактор из словаря открытых окон."""
        self.editors.pop(Path(path), None)

    def delete_file(self) -> None:
        """Удаляет выбранный файл после подтверждения."""
        if not self._require_storage():
            return

        path = self._selected_path()

        if path is None:
            QMessageBox.information(
                self,
                "Удаление файла",
                "Сначала выберите файл в списке.",
            )
            return

        answer = QMessageBox.question(
            self,
            "Подтверждение удаления",
            f"Удалить файл «{path.name}»?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        editor = self.editors.get(path)

        if editor is not None and not editor.close():
            return

        try:
            path.unlink()
        except OSError as error:
            QMessageBox.critical(
                self,
                "Ошибка удаления",
                str(error),
            )
            return

        self.refresh_files()

    def show_file_info(self) -> None:
        """Открывает дополнительное окно информации о файле."""
        path = self._selected_path()

        if path is None:
            QMessageBox.information(
                self,
                "Информация о файле",
                "Сначала выберите файл в списке.",
            )
            return

        try:
            dialog = FileInfoDialog(path, self)
        except OSError as error:
            QMessageBox.critical(
                self,
                "Ошибка",
                str(error),
            )
            return

        dialog.exec()

    def create_storage(self) -> None:
        """Создаёт новое хранилище и переключается на него."""
        start_directory = (
            str(self.storage.parent)
            if self.storage
            else str(Path.home())
        )

        parent_name = QFileDialog.getExistingDirectory(
            self,
            "Выберите родительский каталог",
            start_directory,
        )

        if not parent_name:
            return

        name, accepted = QInputDialog.getText(
            self,
            "Новое хранилище",
            "Введите название нового каталога:",
            QLineEdit.EchoMode.Normal,
            "NewStorage",
        )

        if not accepted:
            return

        name = name.strip()

        if not self._valid_name(name):
            QMessageBox.warning(
                self,
                "Некорректное название",
                "Введите только название каталога.",
            )
            return

        new_storage = Path(parent_name).resolve() / name

        if new_storage.exists():
            QMessageBox.warning(
                self,
                "Каталог существует",
                "Каталог с таким именем уже существует.",
            )
            return

        if not self._close_all_editors():
            return

        try:
            new_storage.mkdir()
        except OSError as error:
            QMessageBox.critical(
                self,
                "Ошибка создания хранилища",
                str(error),
            )
            return

        self._set_storage(new_storage)

    def open_storage(self) -> None:
        """Открывает существующий каталог как хранилище."""
        start_directory = (
            str(self.storage) if self.storage else str(Path.home())
        )

        directory = QFileDialog.getExistingDirectory(
            self,
            "Выберите хранилище",
            start_directory,
        )

        if not directory:
            return

        path = Path(directory).resolve()

        if self._is_protected_directory(path):
            QMessageBox.warning(
                self,
                "Небезопасный каталог",
                "Выберите отдельный каталог, а не домашний "
                "или корневой каталог.",
            )
            return

        if not self._close_all_editors():
            return

        self._set_storage(path)

    def rename_storage(self) -> None:
        """Переименовывает каталог хранилища вместе с файлами."""
        if not self._require_storage():
            return

        storage = self.storage
        assert storage is not None

        if self._is_protected_directory(storage):
            QMessageBox.warning(
                self,
                "Операция запрещена",
                "Нельзя переименовать выбранный системный каталог.",
            )
            return

        name, accepted = QInputDialog.getText(
            self,
            "Переименование хранилища",
            "Введите новое название:",
            QLineEdit.EchoMode.Normal,
            storage.name,
        )

        if not accepted:
            return

        name = name.strip()

        if not self._valid_name(name):
            QMessageBox.warning(
                self,
                "Некорректное название",
                "Введите только название каталога.",
            )
            return

        new_storage = storage.with_name(name)

        if new_storage == storage:
            return

        if new_storage.exists():
            QMessageBox.warning(
                self,
                "Каталог существует",
                "Каталог с таким именем уже существует.",
            )
            return

        if not self._close_all_editors():
            return

        try:
            storage.rename(new_storage)
        except OSError as error:
            QMessageBox.critical(
                self,
                "Ошибка переименования",
                str(error),
            )
            return

        self._set_storage(new_storage)

    def move_storage(self) -> None:
        """Перемещает хранилище со всеми файлами в другой каталог."""
        if not self._require_storage():
            return

        storage = self.storage
        assert storage is not None

        if self._is_protected_directory(storage):
            QMessageBox.warning(
                self,
                "Операция запрещена",
                "Нельзя переместить выбранный системный каталог.",
            )
            return

        directory = QFileDialog.getExistingDirectory(
            self,
            "Выберите каталог назначения",
            str(storage.parent),
        )

        if not directory:
            return

        destination = Path(directory).resolve()

        if (
            destination == storage
            or storage in destination.parents
        ):
            QMessageBox.warning(
                self,
                "Некорректное назначение",
                "Нельзя переместить хранилище внутрь самого себя.",
            )
            return

        target = destination / storage.name

        if target == storage:
            QMessageBox.information(
                self,
                "Перемещение",
                "Хранилище уже находится в этом каталоге.",
            )
            return

        if target.exists():
            QMessageBox.warning(
                self,
                "Каталог существует",
                f"В каталоге назначения уже есть:\n{target}",
            )
            return

        if not self._close_all_editors():
            return

        try:
            shutil.move(str(storage), str(target))
        except (OSError, shutil.Error) as error:
            QMessageBox.critical(
                self,
                "Ошибка перемещения",
                str(error),
            )
            return

        self._set_storage(target)

    def delete_storage(self) -> None:
        """Удаляет хранилище после ручного ввода его названия."""
        if not self._require_storage():
            return

        storage = self.storage
        assert storage is not None

        if self._is_protected_directory(storage):
            QMessageBox.warning(
                self,
                "Удаление запрещено",
                "Запрещено удалять домашний или корневой каталог.",
            )
            return

        name, accepted = QInputDialog.getText(
            self,
            "Подтверждение удаления хранилища",
            f"Для подтверждения введите название хранилища:\n"
            f"{storage.name}",
            QLineEdit.EchoMode.Normal,
            "",
        )

        if not accepted:
            return

        if name != storage.name:
            QMessageBox.warning(
                self,
                "Удаление отменено",
                "Название введено неверно. Хранилище не удалено.",
            )
            return

        if not self._close_all_editors():
            return

        answer = QMessageBox.warning(
            self,
            "Окончательное подтверждение",
            f"Каталог:\n{storage}\n\n"
            "будет удалён вместе со всем содержимым. Продолжить?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            shutil.rmtree(storage)
        except OSError as error:
            QMessageBox.critical(
                self,
                "Ошибка удаления",
                str(error),
            )
            return

        self._set_storage(None)
        self.statusBar().showMessage(
            "Хранилище удалено. Создайте или откройте новое.",
            10000,
        )

    def show_about(self) -> None:
        """Показывает сведения о приложении."""
        QMessageBox.about(
            self,
            "О программе",
            f"<h3>Менеджер текстовых файлов</h3>"
            f"<p>Версия: 1.0<br>Автор: {AUTHOR}</p>"
            "<p>Лабораторная работа №4. "
            "Многооконное приложение на PySide6.</p>",
        )

    def closeEvent(self, event) -> None:
        """Закрывает все редакторы перед выходом из приложения."""
        if not self._close_all_editors():
            event.ignore()
            return

        event.accept()


def main() -> int:
    """Создаёт приложение и открывает сохранённое хранилище."""
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setOrganizationName(ORGANIZATION)

    settings = QSettings(ORGANIZATION, APP_NAME)
    saved_path = settings.value("storagePath", "")

    storage = None
    error_message = ""

    if saved_path:
        candidate = Path(str(saved_path)).expanduser()

        if candidate.is_dir():
            storage = candidate.resolve()
        else:
            error_message = (
                "Сохранённое хранилище недоступно:\n"
                f"{candidate}"
            )
    else:
        candidate = Path.home() / "MyTextStorage"

        try:
            candidate.mkdir(parents=True, exist_ok=True)
            storage = candidate.resolve()
        except OSError as error:
            error_message = (
                f"Не удалось создать хранилище:\n{error}"
            )

    window = MainWindow(storage)
    window.show()

    if error_message:
        QMessageBox.warning(
            window,
            "Хранилище",
            error_message
            + "\n\nСоздайте или откройте хранилище через меню.",
        )

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())