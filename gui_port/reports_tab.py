from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QFileDialog, QMessageBox,
)
from sports_package import Tournament
from bd_port.storage_handlers import save_to_db, load_from_db
from im_port.loader import load_from_json
from ex_port.exporters import export_to_excel


class ReportsTab(QWidget):
    def __init__(self, tournament: Tournament, main_window):
        super().__init__()
        self.tournament = tournament
        self.main_window = main_window
        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("<h3>Экспорт и импорт</h3>"))
        row1 = QHBoxLayout()
        b1 = QPushButton("Экспортировать в Excel…"); b1.clicked.connect(self.export_excel)
        row1.addWidget(b1); row1.addStretch()
        layout.addLayout(row1)

        row2 = QHBoxLayout()
        b2 = QPushButton("Импортировать из JSON…"); b2.clicked.connect(self.import_json)
        row2.addWidget(b2); row2.addStretch()
        layout.addLayout(row2)

        layout.addWidget(QLabel("<h3>База данных (SQLite3)</h3>"))
        row3 = QHBoxLayout()
        b3 = QPushButton("Сохранить в БД"); b3.clicked.connect(self.save_db)
        b4 = QPushButton("Загрузить из БД"); b4.clicked.connect(self.load_db)
        row3.addWidget(b3); row3.addWidget(b4); row3.addStretch()
        layout.addLayout(row3)

        layout.addStretch()

    def set_tournament(self, tournament: Tournament):
        self.tournament = tournament

    def export_excel(self):
        if not self.tournament.teams:
            QMessageBox.warning(self, "Ошибка", "Нет данных для экспорта."); return
        path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить отчёт", "tournament_report.xlsx", "Excel (*.xlsx)"
        )
        if not path:
            return
        try:
            export_to_excel(self.tournament, output_path=path)
            QMessageBox.information(self, "Готово", f"Отчёт сохранён:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    def import_json(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Импорт из JSON", "", "JSON (*.json)"
        )
        if not path:
            return
        try:
            new_t = load_from_json(path)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e)); return
        if new_t is None:
            QMessageBox.warning(self, "Ошибка", "Не удалось загрузить турнир."); return
        self.main_window.set_tournament(new_t)
        try:
            save_to_db(new_t)
        except Exception as e:
            QMessageBox.warning(self, "Предупреждение",
                                f"Импорт выполнен, но сохранение в БД не удалось:\n{e}")
            return
        QMessageBox.information(
            self, "Готово",
            f"Импортировано: команд {len(new_t.teams)}, матчей {len(new_t.matches)}."
        )

    def save_db(self):
        try:
            save_to_db(self.tournament)
            QMessageBox.information(self, "Готово", "Турнир сохранён в БД.")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    def load_db(self):
        try:
            new_t = load_from_db()
            self.main_window.set_tournament(new_t)
            QMessageBox.information(self, "Готово", "Турнир загружен из БД.")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))