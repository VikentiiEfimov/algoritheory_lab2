import json
from im_port.loader import load_from_json


def test_load_from_valid_json(tmp_path):
    json_data = {
        "name": "Кубок Весны",
        "teams": [
            {
                "name": "Рубин",
                "players": [
                    {"name": "Марат", "position": "Нападающий"},
                    {"name": "Тимур", "position": "Полузащитник"},
                ],
            },
            {
                "name": "Ростов",
                "players": [
                    {"name": "Денис", "position": "Защитник"},
                ],
            },
        ],
        "matches": [
            {
                "home_team": "Рубин",
                "away_team": "Ростов",
                "home_goals": 2,
                "away_goals": 0,
                "player_stats": {
                    "Рубин": {
                        "Марат": {"goals": 2, "assists": 0},
                        "Тимур": {"goals": 0, "assists": 2},
                    }
                },
            }
        ],
    }

    file_path = tmp_path / "tournament.json"
    file_path.write_text(json.dumps(json_data, ensure_ascii=False), encoding="utf-8")

    tournament = load_from_json(str(file_path))
    assert tournament is not None
    assert tournament.name == "Кубок Весны"
    assert len(tournament.teams) == 2
    assert len(tournament.matches) == 1
    assert tournament.get_team("Рубин").get_points() == 3

    marat, _ = tournament.get_player("Марат")
    assert marat.goals == 2
    assert marat.get_points() == 2


def test_load_from_missing_file(tmp_path):
    missing = tmp_path / "non_existent.json"
    assert load_from_json(str(missing)) is None


def test_load_from_corrupted_json(tmp_path):
    bad_file = tmp_path / "broken.json"
    bad_file.write_text("{ invalid json: [1, 2", encoding="utf-8")
    assert load_from_json(str(bad_file)) is None
