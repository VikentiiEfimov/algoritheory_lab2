from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QComboBox, QLabel, QMessageBox, QSpinBox, QDialog,
)
from sports_package import Tournament
from bd_port.storage_handlers import save_to_db
from .dialogs import PlayerStatsDialog


class MatchTab(QWidget):
    def __init__(self, tournament: Tournament):
        super().__init__()
        self.tournament = tournament
        layout = QVBoxLayout(self)

        row = QHBoxLayout()
        self.home_combo = QComboBox()
        self.away_combo = QComboBox()
        self.home_goals = QSpinBox(); self.home_goals.setRange(0, 99)
        self.away_goals = QSpinBox(); self.away_goals.setRange(0, 99)
        btn = QPushButton("Зафиксировать матч")
        btn.clicked.connect(self.record_match)

        row.addWidget(QLabel("Хозяева:")); row.addWidget(self.home_combo, 1)
        row.addWidget(QLabel("Счёт:"))
        row.addWidget(self.home_goals)
        row.addWidget(QLabel(":"))
        row.addWidget(self.away_goals)
        row.addWidget(QLabel("Гости:"));  row.addWidget(self.away_combo, 1)
        row.addWidget(btn)
        layout.addLayout(row)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["№", "Хозяева", "Счёт", "Гости"])
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

        self.refresh()

    def set_tournament(self, tournament: Tournament):
        self.tournament = tournament
        self.refresh()

    def record_match(self):
        h, a = self.home_combo.currentText(), self.away_combo.currentText()
        if not h or not a:
            QMessageBox.warning(self, "Ошибка", "Создайте хотя бы две команды."); return
        if h == a:
            QMessageBox.warning(self, "Ошибка", "Хозяева и гости должны отличаться."); return

        home = self.tournament.get_team(h)
        away = self.tournament.get_team(a)

        dialog = PlayerStatsDialog(home, away, self)
        if dialog.exec() != QDialog.Accepted:
            return

        try:
            self.tournament.play_match(
                h, a,
                self.home_goals.value(),
                self.away_goals.value(),
                dialog.get_stats(),
            )
        except ValueError as e:
            QMessageBox.warning(self, "Ошибка", str(e)); return

        save_to_db(self.tournament)
        self.refresh()

    def refresh(self):
        ch, ca = self.home_combo.currentText(), self.away_combo.currentText()
        self.home_combo.blockSignals(True); self.away_combo.blockSignals(True)
        self.home_combo.clear(); self.away_combo.clear()
        names = list(self.tournament.teams.keys())
        self.home_combo.addItems(names); self.away_combo.addItems(names)
        if ch in names: self.home_combo.setCurrentText(ch)
        if ca in names: self.away_combo.setCurrentText(ca)
        self.home_combo.blockSignals(False); self.away_combo.blockSignals(False)

        self.table.setRowCount(len(self.tournament.matches))
        for i, m in enumerate(self.tournament.matches):
            self.table.setItem(i, 0, QTableWidgetItem(str(i + 1)))
            self.table.setItem(i, 1, QTableWidgetItem(m.home_team.name))
            self.table.setItem(i, 2, QTableWidgetItem(f"{m.home_goals} : {m.away_goals}"))
            self.table.setItem(i, 3, QTableWidgetItem(m.away_team.name))
        self.table.resizeColumnsToContents()