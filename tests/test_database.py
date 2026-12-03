import pytest
from sports_package import Player, Team, Tournament
from bd_port import database, storage_handlers


@pytest.fixture
def sample_tournament() -> Tournament:
    t = Tournament("Тестовая лига")
    t1 = Team("Спартак")
    t2 = Team("Динамо")
    t1.add_player(Player("Иван", "Нападающий"))
    t2.add_player(Player("Алексей", "Вратарь"))
    t.add_team(t1)
    t.add_team(t2)
    t.play_match("Спартак", "Динамо", 3, 1, {"Иван": (2, 1)})
    return t


def test_db_save_and_load_cycle(tmp_path, sample_tournament):
    db_file = tmp_path / "test_tournament.db"
    conn = database.get_connection(str(db_file))
    database.init_db(conn)
    database.save_tournament(sample_tournament, conn)

    loaded = database.load_tournament(conn, tournament_name="Тестовая лига")
    conn.close()

    assert len(loaded.teams) == 2
    assert len(loaded.matches) == 1
    assert loaded.get_team("Спартак").get_points() == 3
    assert loaded.get_team("Динамо").losses == 1

    player, team_name = loaded.get_player("Иван")
    assert team_name == "Спартак"
    assert player.goals == 2
    assert player.assists == 1


def test_db_overwrite_existing_data(tmp_path, sample_tournament):
    db_file = tmp_path / "overwrite.db"
    conn = database.get_connection(str(db_file))
    database.init_db(conn)

    # Первое сохранение
    database.save_tournament(sample_tournament, conn)

    # Второе сохранение (пустой турнир с одной командой) должно перезаписать старые данные
    new_t = Tournament("Новый сезон")
    new_t.add_team(Team("Локомотив"))
    database.save_tournament(new_t, conn)

    loaded = database.load_tournament(conn)
    conn.close()

    assert list(loaded.teams.keys()) == ["Локомотив"]
    assert len(loaded.matches) == 0


def test_storage_handlers_with_monkeypatch(tmp_path, monkeypatch, sample_tournament):
    db_file = str(tmp_path / "handler_test.db")
    monkeypatch.setattr(database, "DB_NAME", db_file)

    storage_handlers.save_to_db(sample_tournament)
    loaded = storage_handlers.load_from_db()

    assert len(loaded.teams) == 2
    assert loaded.get_team("Спартак").wins == 1
