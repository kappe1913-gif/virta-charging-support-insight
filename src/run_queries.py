import sqlite3

DB_PATH = "data/charging.db"

QUERIES = {
    "Antal ärenden per problemkategori": """
        SELECT issue_category, COUNT(*) AS antal
        FROM tickets
        GROUP BY issue_category
        ORDER BY antal DESC;
    """,
    "Genomsnittlig lösningstid (minuter) per kategori": """
        SELECT issue_category, ROUND(AVG(time_to_resolution_minutes), 1) AS snitt_minuter
        FROM tickets
        GROUP BY issue_category
        ORDER BY snitt_minuter DESC;
    """,
    "Andel eskalerade ärenden per kontakttyp (JOIN)": """
        SELECT c.connection_type,
               COUNT(*) AS antal_arenden,
               ROUND(100.0 * SUM(t.escalated) / COUNT(*), 1) AS andel_eskalerade_procent
        FROM tickets t
        JOIN stations s ON t.station_id = s.id
        JOIN connections c ON c.station_id = s.id
        GROUP BY c.connection_type
        ORDER BY andel_eskalerade_procent DESC;
    """,
    "Städer med flest ärenden (JOIN)": """
        SELECT s.city, COUNT(*) AS antal_arenden
        FROM tickets t
        JOIN stations s ON t.station_id = s.id
        WHERE s.city IS NOT NULL
        GROUP BY s.city
        ORDER BY antal_arenden DESC
        LIMIT 10;
    """,
    "Effektfördelning bland Virtas kontakter": """
        SELECT connection_type,
               COUNT(*) AS antal,
               ROUND(AVG(power_kw), 1) AS snitt_kw
        FROM connections
        GROUP BY connection_type
        ORDER BY antal DESC;
    """,
}

def main():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    for title, sql in QUERIES.items():
        print(f"\n=== {title} ===")
        cur.execute(sql)
        columns = [desc[0] for desc in cur.description]
        print(" | ".join(columns))
        for row in cur.fetchall():
            print(" | ".join(str(x) for x in row))

    conn.close()

if __name__ == "__main__":
    main()