from PySide6.QtWidgets import QMainWindow, QTabWidget
from sports_package import Tournament
from .teams_tab import TeamsTab
from .match_tab import MatchTab
from .stats_tab import StatsTab
from .reports_tab import ReportsTab


class MainWindow(QMainWindow):
    def __init__(self, tournament: Tournament):
        super().__init__()
        self.tournament = tournament
        self.setWindowTitle(f"Sports Tournament Manager — {tournament.name}")
        self.resize(1100, 750)

        self.tabs = QTabWidget()
        self.teams_tab = TeamsTab(tournament)
        self.match_tab = MatchTab(tournament)
        self.stats_tab = StatsTab(tournament)
        self.reports_tab = ReportsTab(tournament, main_window=self)

        self.tabs.addTab(self.teams_tab, "Команды и игроки")
        self.tabs.addTab(self.match_tab, "Матчи")
        self.tabs.addTab(self.stats_tab, "Статистика")
        self.tabs.addTab(self.reports_tab, "Отчёты и данные")

        self.tabs.currentChanged.connect(self._on_tab_changed)
        self.setCentralWidget(self.tabs)

    def _on_tab_changed(self, index: int):
        w = self.tabs.widget(index)
        if hasattr(w, "refresh"):
            w.refresh()

    def set_tournament(self, tournament: Tournament):
        self.tournament = tournament
        self.setWindowTitle(f"Sports Tournament Manager — {tournament.name}")
        for tab in (self.teams_tab, self.match_tab, self.stats_tab, self.reports_tab):
            if hasattr(tab, "set_tournament"):
                tab.set_tournament(tournament)