import sys
from PySide6.QtWidgets import QApplication
from gui_port.main_window import MainWindow
from bd_port.storage_handlers import load_from_db

if __name__ == "__main__":
    app = QApplication(sys.argv)
    tournament = load_from_db()   # стартуем с БД, а не пустыми
    window = MainWindow(tournament)
    window.show()
    sys.exit(app.exec())