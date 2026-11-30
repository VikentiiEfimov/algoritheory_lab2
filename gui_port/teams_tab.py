from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLineEdit, QComboBox,
    QLabel, QTableWidget, QTableWidgetItem, QMessageBox,
)
from sports_package import Tournament, Team, Player
from bd_port.storage_handlers import save_to_db


class TeamsTab(QWidget):
    def __init__(self, tournament: Tournament):
        super().__init__()
        self.tournament = tournament
        layout = QVBoxLayout(self)

        row1 = QHBoxLayout()
        self.team_name = QLineEdit()
        self.team_name.setPlaceholderText("Название команды")
        btn_add_team = QPushButton("Добавить команду")
        btn_add_team.clicked.connect(self.add_team)
        row1.addWidget(self.team_name, 1)
        row1.addWidget(btn_add_team)
        layout.addLayout(row1)

        row2 = QHBoxLayout()
        self.player_team = QComboBox()
        self.player_name = QLineEdit()
        self.player_name.setPlaceholderText("Имя игрока")
        self.player_pos = QComboBox()
        self.player_pos.addItems(sorted(Player.VALID_POSITIONS))
        btn_add_player = QPushButton("Добавить игрока")
        btn_add_player.clicked.connect(self.add_player)
        row2.addWidget(QLabel("Команда:")); row2.addWidget(self.player_team, 1)
        row2.addWidget(self.player_name, 1)
        row2.addWidget(self.player_pos)
        row2.addWidget(btn_add_player)
        layout.addLayout(row2)

        self.table = QTableWidget(0, len(Team.HEADER_LABELS))
        self.table.setHorizontalHeaderLabels(Team.HEADER_LABELS)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

        self.refresh()

    def set_tournament(self, tournament: Tournament):
        self.tournament = tournament
        self.refresh()

    def add_team(self):
        name = self.team_name.text().strip()
        if not name:
            QMessageBox.warning(self, "Ошибка", "Название не может быть пустым."); return
        if name in self.tournament.teams:
            QMessageBox.warning(self, "Ошибка", "Такая команда уже существует."); return
        self.tournament.add_team(Team(name))
        self.team_name.clear()
        save_to_db(self.tournament)
        self.refresh()

    def add_player(self):
        t_name = self.player_team.currentText()
        if not t_name:
            QMessageBox.warning(self, "Ошибка", "Сначала создайте команду."); return
        try:
            self.tournament.get_team(t_name).add_player(
                Player(self.player_name.text(), self.player_pos.currentText())
            )
        except ValueError as e:
            QMessageBox.warning(self, "Ошибка", str(e)); return
        self.player_name.clear()
        save_to_db(self.tournament)
        self.refresh()

    def refresh(self):
        current = self.player_team.currentText()
        self.player_team.blockSignals(True)
        self.player_team.clear()
        self.player_team.addItems(self.tournament.teams.keys())
        if current in self.tournament.teams:
            self.player_team.setCurrentText(current)
        self.player_team.blockSignals(False)

        teams = self.tournament.get_table()
        self.table.setRowCount(len(teams))
        for i, t in enumerate(teams):
            for j, v in enumerate(t.to_excel_row()):
                self.table.setItem(i, j, QTableWidgetItem(str(v)))
        self.table.resizeColumnsToContents()