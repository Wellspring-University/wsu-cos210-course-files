# WSU-COS 210 LabBook | Practical 5: what SQL injection does, and why placeholders stop it
# Run from the project folder:  python -m tools.injection_demo
from labbook.repository import SqliteStore, connect, init_db
from labbook.seed import load_resources


def main():
    conn = connect(":memory:")
    init_db(conn)
    store = SqliteStore(conn)
    load_resources(store, "data/resources.csv")
    for text in ("scope", "' OR 1=1 --", "x' UNION SELECT name, sql FROM sqlite_master --"):
        print(f"search for: {text}")
        print(f"  SQL built with an f-string: SELECT id, name FROM resource WHERE name LIKE '%{text}%' ORDER BY id")
        try:
            rows = store.search_unsafe(text)
            print(f"  unsafe search -> {len(rows)} row(s): {[r[0] for r in rows][:4]}{' ...' if len(rows) > 4 else ''}")
        except Exception as e:
            print(f"  unsafe search -> error: {e}")
        rows = store.search(text)
        print(f"  safe search   -> {len(rows)} row(s): {[r[0] for r in rows]}")


if __name__ == "__main__":
    main()
