from openpyxl import load_workbook
from sports_package import Player, Team, Tournament
from ex_port.exporters import export_to_excel


def test_export_empty_tournament(tmp_path):
    empty_t = Tournament("Пустой турнир")
    out_file = tmp_path / "empty_report.xlsx"
    export_to_excel(empty_t, output_path=str(out_file))
    assert not out_file.exists()


def test_export_to_excel_creates_sheets_and_data(tmp_path):
    t = Tournament("Чемпионат")
    t1 = Team("Зенит")
    t2 = Team("Краснодар")
    t1.add_player(Player("Максим", "Нападающий"))
    t.add_team(t1)
    t.add_team(t2)
    t.play_match("Зенит", "Краснодар", 1, 0, {"Максим": (1, 0)})

    out_file = tmp_path / "report.xlsx"
    export_to_excel(t, output_path=str(out_file))

    assert out_file.exists()

    wb = load_workbook(out_file)
    assert wb.sheetnames == [
        "Сводка и таблица",
        "Рейтинги игроков",
        "История матчей",
        "Составы команд",
    ]

    ws_main = wb["Сводка и таблица"]
    assert "Чемпионат" in str(ws_main["A1"].value)

    ws_matches = wb["История матчей"]
    values = [cell.value for row in ws_matches.iter_rows(values_only=False) for cell in row]
    assert "Зенит" in values
    assert "1:0" in values
