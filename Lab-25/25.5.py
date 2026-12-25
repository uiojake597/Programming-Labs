"""Приложение для учёта доходов и расходов на PySide6 и Pandas."""

import math
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
from PySide6.QtCore import (
    QAbstractTableModel,
    QDate,
    QModelIndex,
    Qt,
    Signal,
)
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QComboBox,
    QDateEdit,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QStackedWidget,
    QStyledItemDelegate,
    QTableView,
    QVBoxLayout,
    QWidget,
)

INCOME = "доход"
EXPENSE = "расход"

COLUMNS = ["id", "date", "type", "amount", "balance", "comment"]
HEADERS = ["№", "Дата", "Тип", "Сумма", "Баланс", "Комментарий"]

ID_COLUMN = 0
DATE_COLUMN = 1
TYPE_COLUMN = 2
AMOUNT_COLUMN = 3
BALANCE_COLUMN = 4
COMMENT_COLUMN = 5

AUTHOR = "Ряхин С.А."  


def empty_dataframe():
    """Возвращает пустую таблицу транзакций."""
    return pd.DataFrame(
        {
            "id": pd.Series(dtype="int64"),
            "date": pd.Series(dtype="object"),
            "type": pd.Series(dtype="object"),
            "amount": pd.Series(dtype="float64"),
            "balance": pd.Series(dtype="float64"),
            "comment": pd.Series(dtype="object"),
        }
    )


def recalculate_balances(dataframe):
    """Рассчитывает баланс после каждой транзакции в порядке строк."""
    result = dataframe.loc[:, COLUMNS].copy().reset_index(drop=True)

    if result.empty:
        result["balance"] = pd.Series(dtype="float64")
        return result

    result["amount"] = pd.to_numeric(
        result["amount"], errors="raise"
    ).astype(float).round(2)

    amounts = result["amount"]
    signed_amounts = amounts.where(
        result["type"].eq(INCOME),
        -amounts,
    )
    result["balance"] = signed_amounts.cumsum().round(2)

    return result


def write_database(dataframe, path):
    """Сохраняет таблицу транзакций в CSV-файл."""
    path.parent.mkdir(parents=True, exist_ok=True)
    dataframe.loc[:, COLUMNS].to_csv(
        path,
        index=False,
        encoding="utf-8-sig",
    )


def read_database(path):
    """Загружает и проверяет транзакции из CSV-файла."""
    if not path.exists():
        dataframe = empty_dataframe()
        write_database(dataframe, path)
        return dataframe

    try:
        dataframe = pd.read_csv(path)
    except pd.errors.EmptyDataError:
        return empty_dataframe()

    missing = [
        column for column in COLUMNS
        if column not in dataframe.columns
    ]
    if missing:
        raise ValueError(
            "Отсутствуют столбцы: " + ", ".join(missing)
        )

    dataframe = dataframe.loc[:, COLUMNS].copy()

    if dataframe.empty:
        return empty_dataframe()

    try:
        ids = pd.to_numeric(dataframe["id"], errors="raise")

        if not ids.map(
            lambda value: float(value).is_integer()
        ).all():
            raise ValueError("номер транзакции должен быть целым числом")

        dataframe["id"] = ids.astype(int)
        dataframe["date"] = pd.to_datetime(
            dataframe["date"],
            format="%Y-%m-%d",
            errors="raise",
        ).dt.strftime("%Y-%m-%d")
        dataframe["amount"] = pd.to_numeric(
            dataframe["amount"],
            errors="raise",
        ).astype(float)
    except (TypeError, ValueError) as error:
        raise ValueError(
            f"Некорректные данные в CSV: {error}"
        ) from error

    dataframe["type"] = (
        dataframe["type"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
    )
    dataframe["comment"] = (
        dataframe["comment"].fillna("").astype(str)
    )

    if (
        dataframe["id"].duplicated().any()
        or (dataframe["id"] <= 0).any()
    ):
        raise ValueError(
            "Номера транзакций должны быть положительными и уникальными."
        )

    if not dataframe["type"].isin([INCOME, EXPENSE]).all():
        raise ValueError(
            "Тип транзакции должен быть «доход» или «расход»."
        )

    if (
        not dataframe["amount"].map(math.isfinite).all()
        or (dataframe["amount"] <= 0).any()
    ):
        raise ValueError("Сумма транзакции должна быть больше нуля.")

    return recalculate_balances(dataframe)


class TransactionModel(QAbstractTableModel):
    """Model/View-модель, связывающая DataFrame и QTableView."""

    changed = Signal()
    errorOccurred = Signal(str)

    def __init__(self, dataframe, parent=None):
        super().__init__(parent)
        self._df = recalculate_balances(dataframe)

    def rowCount(self, parent=QModelIndex()):
        if parent.isValid():
            return 0
        return len(self._df.index)

    def columnCount(self, parent=QModelIndex()):
        if parent.isValid():
            return 0
        return len(COLUMNS)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None

        row = index.row()
        column = index.column()
        value = self._df.iat[row, column]

        if role in (
            Qt.ItemDataRole.DisplayRole,
            Qt.ItemDataRole.EditRole,
        ):
            if pd.isna(value):
                return ""

            if (
                role == Qt.ItemDataRole.DisplayRole
                and column in (AMOUNT_COLUMN, BALANCE_COLUMN)
            ):
                return f"{float(value):.2f}"

            if column == ID_COLUMN:
                return int(value)

            if (
                role == Qt.ItemDataRole.EditRole
                and column in (AMOUNT_COLUMN, BALANCE_COLUMN)
            ):
                return float(value)

            return str(value)

        transaction_type = self._df.iat[row, TYPE_COLUMN]

        # Светлый фон и цвет текста для всей строки транзакции.
        if role == Qt.ItemDataRole.BackgroundRole:
            if transaction_type == INCOME:
                return QColor("#BBBBBB")
            if transaction_type == EXPENSE:
                return QColor("#000000")

        if role == Qt.ItemDataRole.ForegroundRole:
            if transaction_type == INCOME:
                return QColor("#000000")
            if transaction_type == EXPENSE:
                return QColor("#ffffff")

        if (
            role == Qt.ItemDataRole.TextAlignmentRole
            and column in (
                ID_COLUMN,
                AMOUNT_COLUMN,
                BALANCE_COLUMN,
            )
        ):
            return int(
                Qt.AlignmentFlag.AlignRight
                | Qt.AlignmentFlag.AlignVCenter
            )

        return None

    def headerData(
        self,
        section,
        orientation,
        role=Qt.ItemDataRole.DisplayRole,
    ):
        if role != Qt.ItemDataRole.DisplayRole:
            return None

        if orientation == Qt.Orientation.Horizontal:
            if 0 <= section < len(HEADERS):
                return HEADERS[section]
            return None

        return str(section + 1)

    def flags(self, index):
        if not index.isValid():
            return Qt.ItemFlag.NoItemFlags

        flags = (
            Qt.ItemFlag.ItemIsEnabled
            | Qt.ItemFlag.ItemIsSelectable
        )

        # Баланс является вычисляемым полем, поэтому не редактируется.
        if index.column() != BALANCE_COLUMN:
            flags |= Qt.ItemFlag.ItemIsEditable

        return flags

    def setData(
        self,
        index,
        value,
        role=Qt.ItemDataRole.EditRole,
    ):
        if (
            role != Qt.ItemDataRole.EditRole
            or not index.isValid()
            or index.column() == BALANCE_COLUMN
        ):
            return False

        row = index.row()
        column = index.column()

        try:
            if column == ID_COLUMN:
                new_value = int(value)

                if new_value <= 0:
                    raise ValueError(
                        "Номер транзакции должен быть положительным."
                    )

                other_ids = self._df["id"].drop(
                    index=self._df.index[row]
                )
                if (other_ids == new_value).any():
                    raise ValueError(
                        "Транзакция с таким номером уже существует."
                    )

            elif column == DATE_COLUMN:
                if isinstance(value, QDate):
                    new_value = value.toString("yyyy-MM-dd")
                else:
                    new_value = str(value)

                try:
                    datetime.strptime(new_value, "%Y-%m-%d")
                except ValueError as error:
                    raise ValueError(
                        "Дата должна иметь формат ГГГГ-ММ-ДД."
                    ) from error

            elif column == TYPE_COLUMN:
                new_value = str(value).strip().lower()

                if new_value not in (INCOME, EXPENSE):
                    raise ValueError(
                        "Выберите тип «доход» или «расход»."
                    )

            elif column == AMOUNT_COLUMN:
                new_value = float(
                    str(value).replace(",", ".")
                )

                if (
                    not math.isfinite(new_value)
                    or new_value <= 0
                ):
                    raise ValueError(
                        "Сумма должна быть больше нуля."
                    )

                new_value = round(new_value, 2)

            elif column == COMMENT_COLUMN:
                new_value = "" if value is None else str(value)

            else:
                return False

        except (TypeError, ValueError) as error:
            self.errorOccurred.emit(str(error))
            return False

        updated = self._df.copy()
        updated.iat[row, column] = new_value
        self._df = recalculate_balances(updated)

        # Мог измениться не только редактируемый столбец,
        # но и баланс остальных строк.
        self.dataChanged.emit(
            self.index(0, 0),
            self.index(self.rowCount() - 1, self.columnCount() - 1),
        )
        self.changed.emit()
        return True

    def dataframe(self):
        """Возвращает копию текущих данных."""
        return self._df.copy()

    def set_dataframe(self, dataframe):
        """Полностью заменяет данные модели."""
        self.beginResetModel()
        self._df = recalculate_balances(dataframe)
        self.endResetModel()


class TransactionDelegate(QStyledItemDelegate):
    """Предоставляет удобные редакторы для ячеек таблицы."""

    def createEditor(self, parent, option, index):
        column = index.column()

        if column == ID_COLUMN:
            editor = QSpinBox(parent)
            editor.setRange(1, 2_000_000_000)
            return editor

        if column == DATE_COLUMN:
            editor = QDateEdit(parent)
            editor.setCalendarPopup(True)
            editor.setDisplayFormat("yyyy-MM-dd")
            return editor

        if column == TYPE_COLUMN:
            editor = QComboBox(parent)
            editor.addItems([INCOME, EXPENSE])
            return editor

        if column == AMOUNT_COLUMN:
            editor = QDoubleSpinBox(parent)
            editor.setRange(0.01, 1_000_000_000_000.0)
            editor.setDecimals(2)
            return editor

        return super().createEditor(parent, option, index)

    def setEditorData(self, editor, index):
        column = index.column()
        value = index.data(Qt.ItemDataRole.EditRole)

        if column == ID_COLUMN:
            editor.setValue(int(value))
        elif column == DATE_COLUMN:
            date_value = QDate.fromString(
                str(value), "yyyy-MM-dd"
            )
            editor.setDate(
                date_value
                if date_value.isValid()
                else QDate.currentDate()
            )
        elif column == TYPE_COLUMN:
            editor.setCurrentText(str(value))
        elif column == AMOUNT_COLUMN:
            editor.setValue(float(value))
        else:
            super().setEditorData(editor, index)

    def setModelData(self, editor, model, index):
        column = index.column()

        if column == ID_COLUMN:
            model.setData(
                index,
                editor.value(),
                Qt.ItemDataRole.EditRole,
            )
        elif column == DATE_COLUMN:
            model.setData(
                index,
                editor.date().toString("yyyy-MM-dd"),
                Qt.ItemDataRole.EditRole,
            )
        elif column == TYPE_COLUMN:
            model.setData(
                index,
                editor.currentText(),
                Qt.ItemDataRole.EditRole,
            )
        elif column == AMOUNT_COLUMN:
            model.setData(
                index,
                editor.value(),
                Qt.ItemDataRole.EditRole,
            )
        else:
            super().setModelData(editor, model, index)


class MainWindow(QMainWindow):
    """Главное и единственное окно приложения."""

    def __init__(self, dataframe, database_path):
        super().__init__()

        self.database_path = database_path
        self._dirty = False

        self.setWindowTitle("Учёт доходов и расходов")
        self.resize(1100, 700)

        self._build_ui()

        self.model = TransactionModel(dataframe, self)
        self.table.setModel(self.model)

        self.delegate = TransactionDelegate(self.table)
        self.table.setItemDelegate(self.delegate)

        self.model.changed.connect(self._on_model_changed)
        self.model.errorOccurred.connect(self._show_model_error)

        self._refresh_summary()
        self._set_next_id()
        self.statusBar().showMessage(
            f"База данных: {self.database_path}"
        )

    def _build_ui(self):
        """Создаёт боковое меню и страницы приложения."""
        central_widget = QWidget(self)
        main_layout = QHBoxLayout(central_widget)

        self.sidebar = QListWidget()
        self.sidebar.setFixedWidth(190)
        self.sidebar.addItems([
            "База данных",
            "О приложении",
        ])
        main_layout.addWidget(self.sidebar)

        self.pages = QStackedWidget()
        main_layout.addWidget(self.pages, 1)

        # Страница работы с базой данных.
        database_page = QWidget()
        page_layout = QVBoxLayout(database_page)

        self.table = QTableView()
        self.table.setAlternatingRowColors(True)
        self.table.setWordWrap(False)
        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.DoubleClicked
            | QAbstractItemView.EditTrigger.SelectedClicked
            | QAbstractItemView.EditTrigger.EditKeyPressed
        )
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        page_layout.addWidget(self.table, 1)

        self.summary_label = QLabel()
        page_layout.addWidget(self.summary_label)

        form_group = QGroupBox("Новая транзакция")
        form_layout = QFormLayout(form_group)

        self.id_input = QSpinBox()
        self.id_input.setRange(1, 2_000_000_000)

        self.date_input = QDateEdit(QDate.currentDate())
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("yyyy-MM-dd")

        self.type_input = QComboBox()
        self.type_input.addItems([INCOME, EXPENSE])

        self.amount_input = QDoubleSpinBox()
        self.amount_input.setRange(
            0.0, 1_000_000_000_000.0
        )
        self.amount_input.setDecimals(2)

        self.comment_input = QLineEdit()
        self.comment_input.setPlaceholderText(
            "Необязательный комментарий"
        )

        self.add_button = QPushButton("Добавить транзакцию")

        form_layout.addRow("Уникальный №", self.id_input)
        form_layout.addRow("Дата", self.date_input)
        form_layout.addRow("Тип", self.type_input)
        form_layout.addRow("Сумма", self.amount_input)
        form_layout.addRow("Комментарий", self.comment_input)
        form_layout.addRow("", self.add_button)

        page_layout.addWidget(form_group)

        buttons_layout = QHBoxLayout()

        self.delete_button = QPushButton("Удалить выбранную")
        self.save_button = QPushButton("Сохранить CSV")
        self.reload_button = QPushButton("Перезагрузить CSV")

        buttons_layout.addWidget(self.delete_button)
        buttons_layout.addWidget(self.save_button)
        buttons_layout.addWidget(self.reload_button)
        buttons_layout.addStretch()

        page_layout.addLayout(buttons_layout)
        self.pages.addWidget(database_page)

        # Страница с основной информацией.
        info_page = QWidget()
        info_layout = QVBoxLayout(info_page)

        info_label = QLabel()
        info_label.setWordWrap(True)
        info_label.setAlignment(
            Qt.AlignmentFlag.AlignTop
            | Qt.AlignmentFlag.AlignLeft
        )
        info_label.setText(
            f"""
            <h2>Учёт доходов и расходов</h2>
            <p>
                <b>Версия:</b> 1.0<br>
                <b>Автор:</b> {AUTHOR}
            </p>
            <p>
                Приложение хранит транзакции в одном CSV-файле
                и отображает их через QTableView.
            </p>
            <ol>
                <li>Заполните форму и нажмите
                    «Добавить транзакцию».</li>
                <li>Для изменения дважды щёлкните по ячейке таблицы.</li>
                <li>Для удаления выберите строку и нажмите
                    «Удалить выбранную».</li>
                <li>Нажмите «Сохранить CSV», чтобы записать изменения
                    в файл.</li>
            </ol>
            """
        )

        info_layout.addWidget(info_label)
        info_layout.addStretch()
        self.pages.addWidget(info_page)

        self.setCentralWidget(central_widget)

        self.sidebar.currentRowChanged.connect(
            self.pages.setCurrentIndex
        )
        self.sidebar.setCurrentRow(0)

        self.add_button.clicked.connect(self.add_transaction)
        self.comment_input.returnPressed.connect(
            self.add_transaction
        )
        self.delete_button.clicked.connect(self.delete_transaction)
        self.save_button.clicked.connect(self.save_csv)
        self.reload_button.clicked.connect(self.reload_csv)

    def add_transaction(self):
        """Добавляет транзакцию, введённую в форме."""
        dataframe = self.model.dataframe()
        transaction_id = self.id_input.value()
        amount = round(self.amount_input.value(), 2)

        if (dataframe["id"] == transaction_id).any():
            QMessageBox.warning(
                self,
                "Ошибка добавления",
                "Транзакция с таким номером уже существует.",
            )
            return

        if amount <= 0:
            QMessageBox.warning(
                self,
                "Ошибка добавления",
                "Введите сумму больше нуля.",
            )
            return

        new_row = pd.DataFrame(
            [
                {
                    "id": transaction_id,
                    "date": self.date_input.date().toString(
                        "yyyy-MM-dd"
                    ),
                    "type": self.type_input.currentText(),
                    "amount": amount,
                    "balance": 0.0,
                    "comment": self.comment_input.text().strip(),
                }
            ],
            columns=COLUMNS,
        )

        updated = pd.concat(
            [dataframe, new_row],
            ignore_index=True,
        )
        self.model.set_dataframe(updated)

        row = len(updated) - 1
        self.table.selectRow(row)
        self.table.scrollTo(self.model.index(row, 0))

        self.amount_input.setValue(0.0)
        self.comment_input.clear()
        self.comment_input.setFocus()

        self._after_change("Транзакция добавлена.")

    def delete_transaction(self):
        """Удаляет выбранную в QTableView транзакцию."""
        index = self.table.currentIndex()

        if not index.isValid():
            QMessageBox.information(
                self,
                "Удаление",
                "Сначала выберите строку в таблице.",
            )
            return

        row = index.row()
        dataframe = self.model.dataframe()
        transaction_id = int(dataframe.iat[row, ID_COLUMN])

        answer = QMessageBox.question(
            self,
            "Подтверждение удаления",
            f"Удалить транзакцию № {transaction_id}?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        updated = dataframe.drop(
            index=dataframe.index[row]
        ).reset_index(drop=True)

        self.model.set_dataframe(updated)
        self._after_change("Транзакция удалена.")

    def save_csv(self):
        """Сохраняет текущую таблицу в CSV через Pandas."""
        try:
            write_database(
                self.model.dataframe(),
                self.database_path,
            )
        except (OSError, TypeError, ValueError) as error:
            QMessageBox.critical(
                self,
                "Ошибка сохранения",
                str(error),
            )
            return False

        self._dirty = False
        self.statusBar().showMessage(
            f"Данные сохранены: {self.database_path}",
            7000,
        )
        return True

    def reload_csv(self):
        """Заново загружает данные из CSV-файла."""
        if self._dirty:
            answer = QMessageBox.question(
                self,
                "Перезагрузка данных",
                "Несохранённые изменения будут потеряны. Продолжить?",
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )

            if answer != QMessageBox.StandardButton.Yes:
                return

        try:
            dataframe = read_database(self.database_path)
        except (OSError, ValueError) as error:
            QMessageBox.critical(
                self,
                "Ошибка загрузки",
                str(error),
            )
            return

        self.model.set_dataframe(dataframe)
        self._dirty = False
        self._refresh_summary()
        self._set_next_id()
        self.statusBar().showMessage("Данные загружены из CSV.", 7000)

    def closeEvent(self, event):
        """Предлагает сохранить изменения перед закрытием."""
        if not self._dirty:
            event.accept()
            return

        buttons = (
            QMessageBox.StandardButton.Save
            | QMessageBox.StandardButton.Discard
            | QMessageBox.StandardButton.Cancel
        )

        answer = QMessageBox.warning(
            self,
            "Несохранённые изменения",
            "Сохранить изменения в CSV перед выходом?",
            buttons,
            QMessageBox.StandardButton.Save,
        )

        if answer == QMessageBox.StandardButton.Save:
            if self.save_csv():
                event.accept()
            else:
                event.ignore()
        elif answer == QMessageBox.StandardButton.Discard:
            event.accept()
        else:
            event.ignore()

    def _on_model_changed(self):
        self._after_change("Изменения в таблице приняты.")

    def _after_change(self, message):
        self._dirty = True
        self._refresh_summary()
        self._set_next_id()
        self.statusBar().showMessage(
            message + " Нажмите «Сохранить CSV».",
            8000,
        )

    def _refresh_summary(self):
        """Обновляет итоговую информацию над формой."""
        dataframe = self.model.dataframe()

        income = float(
            dataframe.loc[
                dataframe["type"] == INCOME, "amount"
            ].sum()
        )
        expense = float(
            dataframe.loc[
                dataframe["type"] == EXPENSE, "amount"
            ].sum()
        )
        balance = income - expense

        self.summary_label.setText(
            f"Операций: {len(dataframe)}"
            f"    |    Доходы: {income:.2f}"
            f"    |    Расходы: {expense:.2f}"
            f"    |    Текущий баланс: {balance:.2f}"
        )

    def _set_next_id(self):
        """Предлагает следующий свободный номер транзакции."""
        dataframe = self.model.dataframe()

        if dataframe.empty:
            next_id = 1
        else:
            next_id = int(dataframe["id"].max()) + 1

        self.id_input.setValue(next_id)

    def _show_model_error(self, message):
        QMessageBox.warning(
            self,
            "Некорректное значение",
            message,
        )


def main():
    """Загружает базу данных и запускает приложение."""
    app = QApplication(sys.argv)
    app.setApplicationName("Учёт доходов и расходов")

    if len(sys.argv) > 1:
        database_path = Path(sys.argv[1])
    else:
        database_path = Path(__file__).resolve().with_name(
            "transactions.csv"
        )

    try:
        dataframe = read_database(database_path)
    except (OSError, ValueError) as error:
        QMessageBox.critical(
            None,
            "Ошибка базы данных",
            f"Не удалось открыть {database_path}:\n{error}",
        )
        return 1

    window = MainWindow(dataframe, database_path)
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())