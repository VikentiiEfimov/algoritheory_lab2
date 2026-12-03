from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QTableWidget,
    QTableWidgetItem, QMessageBox,
)
from sports_package import Tournament, Team, Player


class StatsTab(QWidget):
    VIEWS = [
        "Турнирная таблица",
        "Сводка турнира",
        "Топ бомбардиров (Топ-10)",
        "Топ ассистентов (Топ-10)",
        "Топ по очкам (Топ-10)",
        "Статистика по позициям",
        "Карточка игрока",
        "Карточка команды",
    ]

    def __init__(self, tournament: Tournament):
        super().__init__()
        self.tournament = tournament
        layout = QVBoxLayout(self)

        row = QHBoxLayout()
        row.addWidget(QLabel("Показать:"))
        self.view_combo = QComboBox()
        self.view_combo.addItems(self.VIEWS)
        self.view_combo.currentIndexChanged.connect(self._on_view_change)
        row.addWidget(self.view_combo, 1)

        self.secondary_combo = QComboBox()
        self.secondary_combo.setVisible(False)
        self.secondary_combo.currentIndexChanged.connect(self.refresh)
        row.addWidget(self.secondary_combo, 1)
        layout.addLayout(row)

        self.title_label = QLabel("Турнирная таблица")
        self.title_label.setStyleSheet("font-size: 15px; font-weight: bold; padding: 6px 0;")
        layout.addWidget(self.title_label)

        self.table = QTableWidget()
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

        self._on_view_change()

    def set_tournament(self, tournament: Tournament):
        self.tournament = tournament
        self._populate_secondary()
        self.refresh()

    def _on_view_change(self):
        idx = self.view_combo.currentIndex()
        needs = idx in (6, 7)
        self.secondary_combo.setVisible(needs)
        if needs:
            self._populate_secondary()
        self.refresh()

    def _populate_secondary(self):
        self.secondary_combo.blockSignals(True)
        self.secondary_combo.clear()
        idx = self.view_combo.currentIndex()
        if idx == 6:
            for t in self.tournament.teams.values():
                for p in t.players.values():
                    self.secondary_combo.addItem(p.name)
        elif idx == 7:
            for t in self.tournament.teams.values():
                self.secondary_combo.addItem(t.name)
        self.secondary_combo.blockSignals(False)

    def _fill(self, headers, rows, title: str):
        self.title_label.setText(title)
        self.table.clear()
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        self.table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            for j, v in enumerate(row):
                self.table.setItem(i, j, QTableWidgetItem(str(v)))
        self.table.resizeColumnsToContents()

    def refresh(self):
        idx = self.view_combo.currentIndex()
        if idx == 0: self._table()
        elif idx == 1: self._summary()
        elif idx == 2: self._top("scorers")
        elif idx == 3: self._top("assisters")
        elif idx == 4: self._top("points")
        elif idx == 5: self._positions()
        elif idx == 6: self._player_card()
        elif idx == 7: self._team_card()

    def _table(self):
        teams = self.tournament.get_table()
        headers = ["#"] + list(Team.HEADER_LABELS) + ["ЗМ", "ПМ", "РМ", "% побед"]
        rows = []
        for i, t in enumerate(teams, 1):
            gf, ga = self.tournament.get_team_goals(t.name)
            gd = f"{gf - ga:+d}" if gf != ga else "0"
            total_matches = t.get_total_matches()
            win_rate = f"{(t.wins / total_matches * 100):.1f}%" if total_matches else "0.0%"
            rows.append([i] + t.to_excel_row() + [gf, ga, gd, win_rate])
        self._fill(headers, rows, "Турнирная таблица")

    def _summary(self):
        t = self.tournament
        tm = len(t.matches)
        tg = sum(m.home_goals + m.away_goals for m in t.matches)
        avg = round(tg / tm, 2) if tm else 0.0
        rows = [["Команд", len(t.teams)], ["Матчей", tm], ["Голов", tg], ["Среднее голов за матч", avg]]
        if t.matches:
            top = max(t.matches, key=lambda m: m.home_goals + m.away_goals)
            rows.append(["Самый результативный матч",
                         f"{top.get_result_info()} (голов: {top.home_goals + top.away_goals})"])
        self._fill(["Параметр", "Значение"], rows, "Сводка турнира")

    def _top(self, kind: str):
        if kind == "scorers":
            data, title = self.tournament.get_top_scorers_with_team(10), "Топ бомбардиров (Топ-10)"
        elif kind == "assisters":
            data, title = self.tournament.get_top_assisters_with_team(10), "Топ ассистентов (Топ-10)"
        else:
            data, title = self.tournament.get_top_points_with_team(10), "Топ по системе Гол + Пас (Топ-10)"
        headers = ["#", "Команда"] + list(Player.HEADER_LABELS)
        rows = [[i, t_name] + p.to_excel_row() for i, (t_name, p) in enumerate(data, 1)]
        self._fill(headers, rows, title)

    def _positions(self):
        rows = self.tournament.get_position_stats()
        self._fill(
            ["Позиция", "Всего игроков", "Голы", "Пасы", "Всего очков (Г+П)"],
            rows, "Статистика по позициям",
        )

    def _player_card(self):
        name = self.secondary_combo.currentText()
        if not name:
            self._fill(["Инфо"], [["Игроков нет"]], "Карточка игрока"); return
        try:
            player, team_name = self.tournament.get_player(name)
        except KeyError as e:
            QMessageBox.warning(self, "Ошибка", str(e)); return
        all_players = [p for t in self.tournament.teams.values() for p in t.players.values()]
        ordered = sorted(all_players, key=lambda p: (-p.goals, -p.get_points(), p.name))
        place = next((i for i, p in enumerate(ordered, 1) if p is player), "—")
        excel = player.to_excel_row()  # [name, position, matches, "g+a (pts)", avg]
        rows = [
            ["Имя", player.name],
            ["Позиция", player.position],
            ["Команда", team_name],
            ["Матчей", excel[2]],
            ["Голы", player.goals],
            ["Пасы", player.assists],
            ["Очки (Г+П)", player.get_points()],
            ["Среднее голов", excel[4]],
            ["Место в бомбардирах", place],
            ["Создан", player.created_at],
        ]
        self._fill(["Параметр", "Значение"], rows, f"Карточка игрока: {player.name}")

    def _team_card(self):
        name = self.secondary_combo.currentText()
        if not name:
            self._fill(["Инфо"], [["Команд нет"]], "Карточка команды"); return
        try:
            team = self.tournament.get_team(name)
        except KeyError as e:
            QMessageBox.warning(self, "Ошибка", str(e)); return
        gf, ga = self.tournament.get_team_goals(name)
        wr = (team.wins / team.get_total_matches() * 100) if team.get_total_matches() else 0.0
        rows = [
            ["Команда", team.name],
            ["Игр", team.get_total_matches()],
            ["Очки", team.get_points()],
            ["Победы", team.wins],
            ["Ничьи", team.draws],
            ["Поражения", team.losses],
            ["Забито", gf],
            ["Пропущено", ga],
            ["Разница", f"{gf - ga:+d}"],
            ["Процент побед", f"{wr:.1f}%"],
            ["Игроков в составе", len(team.players)],
            ["Создана", team.created_at],
        ]
        self._fill(["Параметр", "Значение"], rows, f"Карточка команды: {team.name}")