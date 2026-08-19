import sqlite3

DB_PATH = "data/charging.db"

QUERIES = {
    "Ticket count per issue category": """
        SELECT issue_category, COUNT(*) AS count
        FROM tickets
        GROUP BY issue_category
        ORDER BY count DESC;
    """,
    "Average resolution time (minutes) per category": """
        SELECT issue_category, ROUND(AVG(time_to_resolution_minutes), 1) AS avg_minutes
        FROM tickets
        GROUP BY issue_category
        ORDER BY avg_minutes DESC;
    """,
    "Escalation rate per connector type (JOIN)": """
        SELECT c.connection_type,
               COUNT(*) AS ticket_count,
               ROUND(100.0 * SUM(t.escalated) / COUNT(*), 1) AS escalation_rate_percent
        FROM tickets t
        JOIN stations s ON t.station_id = s.id
        JOIN connections c ON c.station_id = s.id
        GROUP BY c.connection_type
        ORDER BY escalation_rate_percent DESC;
    """,
    "Cities with the most tickets (JOIN)": """
        SELECT s.city, COUNT(*) AS ticket_count
        FROM tickets t
        JOIN stations s ON t.station_id = s.id
        WHERE s.city IS NOT NULL
        GROUP BY s.city
        ORDER BY ticket_count DESC
        LIMIT 10;
    """,
    "Power distribution among Virta connectors": """
        SELECT connection_type,
               COUNT(*) AS count,
               ROUND(AVG(power_kw), 1) AS avg_kw
        FROM connections
        GROUP BY connection_type
        ORDER BY count DESC;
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