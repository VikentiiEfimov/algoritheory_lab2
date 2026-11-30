from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QSpinBox,
    QDialogButtonBox, QScrollArea, QWidget,
)
from sports_package import Team


class PlayerStatsDialog(QDialog):
    """Ввод статистики игроков обеих команд за матч."""

    def __init__(self, home_team: Team, away_team: Team, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Статистика игроков за матч")
        self.resize(620, 600)

        outer = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        inner = QVBoxLayout(content)
        self.widgets: list[tuple[str, QSpinBox, QSpinBox]] = []

        for team, role in ((home_team, "Хозяева"), (away_team, "Гости")):
            header = QLabel(f"<b>{role}: {team.name}</b>")
            header.setStyleSheet("margin-top: 8px;")
            inner.addWidget(header)
            if not team.players:
                inner.addWidget(QLabel("  (игроков нет)"))
                continue
            for player in team.players.values():
                row = QHBoxLayout()
                row.addWidget(QLabel(player.name), 1)
                row.addWidget(QLabel("Голы:"))
                g = QSpinBox(); g.setRange(0, 99); row.addWidget(g)
                row.addWidget(QLabel("Пасы:"))
                a = QSpinBox(); a.setRange(0, 99); row.addWidget(a)
                inner.addLayout(row)
                self.widgets.append((player.name, g, a))

        inner.addStretch()
        scroll.setWidget(content)
        outer.addWidget(scroll)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        outer.addWidget(buttons)

    def get_stats(self) -> dict:
        return {name: (g.value(), a.value()) for name, g, a in self.widgets}