import sqlite3
from datetime import date, timedelta

import pytest

from db import Database, DuplicateName


def seed():
    return [{"id": 1, "name": "Café", "category": "hogar", "wiki_article": None,
             "source": "demo", "series": [{"date": "2026-01-01", "value": 10}]}]


@pytest.fixture
def database(tmp_path):
    db = Database(tmp_path / "test.db")
    db.initialize(seed)
    return db


def test_siembra_una_vez(database):
    database.initialize(lambda: pytest.fail("No debe volver a sembrar"))
    assert database.count() == {"products_loaded": 1, "points_loaded": 1}


def test_no_resiembra_catalogo_vacio(database):
    database.delete_product(1)
    database.initialize(lambda: pytest.fail("No debe volver a sembrar"))
    assert database.list_products() == []


def test_nombre_duplicado(database):
    product = seed()[0]
    del product["id"]
    product["name"] = "CAFÉ"
    with pytest.raises(DuplicateName):
        database.create_product(product)


def test_borrado_en_cascada(database):
    assert database.delete_product(1)
    assert database.count() == {"products_loaded": 0, "points_loaded": 0}


def test_ingesta_idempotente(database):
    points = {date(2026, 1, 2): 5.0}
    assert database.save_series(1, "demo", points) == (1, 0, False, 2)
    assert database.save_series(1, "demo", points) == (0, 0, False, 2)


def test_id_no_reutilizado(database):
    database.delete_product(1)
    product = seed()[0]
    del product["id"]
    assert Database(database.path).create_product(product) > 1


def test_persistencia_al_reabrir(database):
    database.save_series(1, "simulated", {date(2026, 1, 2): 20})
    run = {"at": "2026-01-03T00:00:00Z", "product_id": 1, "name": "Café",
           "source": "simulated", "status": "ok", "detail": "prueba"}
    database.record_run(run)
    reopened = Database(database.path)
    reopened.initialize(seed)
    assert reopened.get_product(1)["series"] == [{"date": "2026-01-02", "value": 20}]
    assert reopened.get_product(1)["source"] == "simulated"
    assert reopened.list_runs(1) == [run]


def test_ingesta_atomica(database):
    before = database.get_product(1)
    with pytest.raises(sqlite3.IntegrityError):
        database.save_series(1, "simulated", {date(2026, 1, 2): 20, date(2026, 1, 3): -1})
    assert database.get_product(1) == before


def test_limite_de_puntos(database):
    points = {date(2020, 1, 1) + timedelta(days=i): 1 for i in range(731)}
    assert database.save_series(1, "simulated", points) == (731, 0, True, 730)
    assert database.get_product(1)["series"][0]["date"] == "2020-01-02"


def test_limite_de_ingestas(database):
    run = {"at": "2026-01-03T00:00:00Z", "product_id": 1, "name": "Café",
           "source": "simulated", "status": "ok", "detail": ""}
    for i in range(201):
        database.record_run({**run, "detail": str(i)})
    runs = database.list_runs(300)
    assert len(runs) == 200 and runs[0]["detail"] == "200" and runs[-1]["detail"] == "1"
