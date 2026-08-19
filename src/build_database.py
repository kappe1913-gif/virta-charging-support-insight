import json
import sqlite3

DB_PATH = "data/charging.db"
RAW_PATH = "data/raw/finland_stations.json"

SCHEMA = """
CREATE TABLE IF NOT EXISTS stations (
    id INTEGER PRIMARY KEY,
    title TEXT,
    city TEXT,
    postcode TEXT,
    latitude REAL,
    longitude REAL,
    operator TEXT,
    num_points INTEGER
);

CREATE TABLE IF NOT EXISTS connections (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    station_id INTEGER REFERENCES stations(id),
    connection_type TEXT,
    power_kw REAL,
    current_type TEXT,
    quantity INTEGER
);
"""

def is_virta(station):
    op = station.get("OperatorInfo")
    if not op or not op.get("Title"):
        return False
    return "virta" in op["Title"].lower()

def main():
    with open(RAW_PATH, encoding="utf-8") as f:
        stations = json.load(f)

    virta_stations = [s for s in stations if is_virta(s)]
    print(f"Found {len(virta_stations)} Virta stations out of {len(stations)} total.")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.executescript(SCHEMA)

    for s in virta_stations:
        addr = s.get("AddressInfo") or {}
        op = s.get("OperatorInfo") or {}

        cur.execute(
            """INSERT OR REPLACE INTO stations
               (id, title, city, postcode, latitude, longitude, operator, num_points)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                s.get("ID"),
                addr.get("Title"),
                addr.get("Town"),
                addr.get("Postcode"),
                addr.get("Latitude"),
                addr.get("Longitude"),
                op.get("Title"),
                s.get("NumberOfPoints"),
            ),
        )

        for c in s.get("Connections") or []:
            ctype = c.get("ConnectionType") or {}
            current = c.get("CurrentType") or {}
            cur.execute(
                """INSERT INTO connections
                   (station_id, connection_type, power_kw, current_type, quantity)
                   VALUES (?, ?, ?, ?, ?)""",
                (
                    s.get("ID"),
                    ctype.get("Title"),
                    c.get("PowerKW"),
                    current.get("Title"),
                    c.get("Quantity"),
                ),
            )

    conn.commit()
    conn.close()
    print(f"Database built: {DB_PATH}")

if __name__ == "__main__":
    main()