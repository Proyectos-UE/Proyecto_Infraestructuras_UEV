"""Persistencia SQLite del catálogo y las ingestas."""
import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path


class DuplicateName(Exception):
    pass


class Database:
    def __init__(self, path: Path):
        self.path = Path(path)

    @contextmanager
    def connect(self, write: bool = False):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.path, timeout=30)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA foreign_keys = ON")
            with conn:
                conn.execute("BEGIN IMMEDIATE" if write else "BEGIN")
                yield conn
        finally:
            conn.close()

    def initialize(self, load_seed):
        with self.connect(write=True) as conn:
            if conn.execute("PRAGMA user_version").fetchone()[0] == 1:
                return
            conn.execute("""CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE COLLATE NOCASE,
                category TEXT NOT NULL, wiki_article TEXT, source TEXT NOT NULL
            )""")
            conn.execute("""CREATE TABLE IF NOT EXISTS series_points (
                product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
                date TEXT NOT NULL, value REAL NOT NULL CHECK (value >= 0),
                PRIMARY KEY (product_id, date)
            )""")
            conn.execute("""CREATE TABLE IF NOT EXISTS ingest_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                at TEXT NOT NULL, product_id INTEGER NOT NULL, name TEXT NOT NULL,
                source TEXT NOT NULL, status TEXT NOT NULL, detail TEXT NOT NULL
            )""")
            seed = load_seed()
            if len({p["id"] for p in seed}) != len(seed):
                raise ValueError("Duplicate product identifiers")
            if len({p["name"].lower() for p in seed}) != len(seed):
                raise ValueError("Duplicate product names")
            for product in seed:
                self._insert(conn, product)
            conn.execute("PRAGMA user_version = 1")

    def _insert(self, conn: sqlite3.Connection, product: dict) -> int:
        values = [product[k] for k in ("name", "category", "wiki_article", "source")]
        cursor = conn.execute(
            "INSERT INTO products (id, name, category, wiki_article, source) VALUES (?, ?, ?, ?, ?)",
            [product.get("id"), *values],
        )
        pid = cursor.lastrowid
        conn.executemany("INSERT INTO series_points VALUES (?, ?, ?)",
                         [(pid, p["date"], p["value"]) for p in product["series"]])
        return pid

    def _read(self, conn: sqlite3.Connection, row: sqlite3.Row) -> dict:
        product = dict(row)
        product["series"] = [dict(p) for p in conn.execute(
            "SELECT date, value FROM series_points WHERE product_id = ? ORDER BY date",
            (row["id"],))]
        return product

    def list_products(self) -> list[dict]:
        with self.connect() as conn:
            return [self._read(conn, row) for row in conn.execute("SELECT * FROM products ORDER BY id")]

    def get_product(self, pid: int) -> dict | None:
        if not 0 < pid <= 2**63 - 1:
            return None
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM products WHERE id = ?", (pid,)).fetchone()
            return self._read(conn, row) if row else None

    def create_product(self, product: dict) -> int:
        with self.connect(write=True) as conn:
            # lower() conserva también la comparación de nombres con tildes.
            if any(row["name"].lower() == product["name"].lower()
                   for row in conn.execute("SELECT name FROM products")):
                raise DuplicateName()
            return self._insert(conn, product)

    def delete_product(self, pid: int) -> bool:
        if not 0 < pid <= 2**63 - 1:
            return False
        with self.connect(write=True) as conn:
            return conn.execute("DELETE FROM products WHERE id = ?", (pid,)).rowcount > 0

    def save_series(self, pid: int, source: str, points: dict[date, float]) -> tuple[int, int, bool, int]:
        with self.connect(write=True) as conn:
            row = conn.execute("SELECT source FROM products WHERE id = ?", (pid,)).fetchone()
            if row is None:
                raise KeyError(pid)
            old = {p["date"]: p["value"] for p in conn.execute(
                "SELECT date, value FROM series_points WHERE product_id = ?", (pid,))}
            replaced = bool(points) and bool(old) and row["source"] != source
            if replaced:
                conn.execute("DELETE FROM series_points WHERE product_id = ?", (pid,))
                old = {}
            inserted = updated = 0
            for day, value in points.items():
                day = day.isoformat()
                if day not in old:
                    inserted += 1
                elif old[day] != value:
                    updated += 1
                conn.execute("""INSERT INTO series_points VALUES (?, ?, ?)
                    ON CONFLICT(product_id, date) DO UPDATE SET value = excluded.value""",
                    (pid, day, value))
            if points:
                conn.execute("UPDATE products SET source = ? WHERE id = ?", (source, pid))
                conn.execute("""DELETE FROM series_points WHERE product_id = ? AND date NOT IN (
                    SELECT date FROM series_points WHERE product_id = ? ORDER BY date DESC LIMIT 730
                )""", (pid, pid))
            total = conn.execute("SELECT COUNT(*) FROM series_points WHERE product_id = ?", (pid,)).fetchone()[0]
            return inserted, updated, replaced, total

    def record_run(self, run: dict) -> None:
        with self.connect(write=True) as conn:
            conn.execute("INSERT INTO ingest_runs (at, product_id, name, source, status, detail) VALUES (?, ?, ?, ?, ?, ?)",
                         [run[k] for k in ("at", "product_id", "name", "source", "status", "detail")])
            conn.execute("DELETE FROM ingest_runs WHERE id NOT IN (SELECT id FROM ingest_runs ORDER BY id DESC LIMIT 200)")

    def list_runs(self, limit: int) -> list[dict]:
        with self.connect() as conn:
            return [dict(row) for row in conn.execute(
                "SELECT at, product_id, name, source, status, detail FROM ingest_runs ORDER BY id DESC LIMIT ?", (limit,))]

    def count(self) -> dict[str, int]:
        with self.connect() as conn:
            return {"products_loaded": conn.execute("SELECT COUNT(*) FROM products").fetchone()[0],
                    "points_loaded": conn.execute("SELECT COUNT(*) FROM series_points").fetchone()[0]}
