import random
import sqlite3
from datetime import datetime, timedelta

DB_PATH = "data/charging.db"

random.seed(42)  # reproducible results

ISSUES = {
    "Charging won't start": {
        "root_causes": ["Network error to the charger", "Hardware fault in the connector",
                         "RFID tag was not registered", "User error - wrong app flow"],
        "resolutions": ["Remote restart of the charger", "Guided customer through the app by phone",
                         "Replaced/repaired connector on site",
                         "No action needed - worked on retry"],
    },
    "Payment failed": {
        "root_causes": ["Payment provider down", "Expired card",
                         "Pricing rule error", "Duplicate charge"],
        "resolutions": ["Manual refund", "Customer asked to update card details",
                         "Escalated to payment provider", "Adjusted price in the system"],
    },
    "App shows wrong status": {
        "root_causes": ["Delay in data sync", "Software bug in the app",
                         "Charger reports wrong status to backend"],
        "resolutions": ["Manual status correction", "Guided customer to restart the app",
                         "Escalated to development team"],
    },
    "Wrong power / slow charging": {
        "root_causes": ["Overload on the local power grid", "Vehicle's own limitation",
                         "Misconfigured power curve on the charger"],
        "resolutions": ["Explained limitation to customer", "Scheduled technician visit",
                         "Remote adjustment of power setting"],
    },
    "Connector/cable damaged": {
        "root_causes": ["Physical wear", "Vandalism", "Manufacturing defect"],
        "resolutions": ["Sent technician for replacement", "Station taken offline pending repair"],
    },
}

CUSTOMER_TYPES = ["Individual", "Business", "Fleet customer"]

def weighted_escalation(root_cause):
    # Root causes requiring an external party escalate more often
    if any(word in root_cause for word in ["provider", "Vandalism", "Manufacturing defect"]):
        return random.random() < 0.6
    return random.random() < 0.15

def random_datetime(days_back=180):
    start = datetime.now() - timedelta(days=days_back)
    return start + timedelta(
        days=random.randint(0, days_back),
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59),
    )

def main():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
            station_id INTEGER REFERENCES stations(id),
            customer_type TEXT,
            issue_category TEXT,
            root_cause TEXT,
            resolution TEXT,
            escalated INTEGER,
            time_to_resolution_minutes INTEGER,
            created_at TEXT
        )
    """)

    cur.execute("SELECT id FROM stations")
    station_ids = [row[0] for row in cur.fetchall()]

    if not station_ids:
        raise RuntimeError("No stations found - run build_database.py first.")

    NUM_TICKETS = 400

    for _ in range(NUM_TICKETS):
        station_id = random.choice(station_ids)
        category = random.choice(list(ISSUES.keys()))
        root_cause = random.choice(ISSUES[category]["root_causes"])
        resolution = random.choice(ISSUES[category]["resolutions"])
        escalated = weighted_escalation(root_cause)

        base_time = random.randint(10, 90)
        time_to_resolution = base_time + (random.randint(60, 300) if escalated else 0)

        cur.execute(
            """INSERT INTO tickets
               (station_id, customer_type, issue_category, root_cause, resolution,
                escalated, time_to_resolution_minutes, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                station_id,
                random.choice(CUSTOMER_TYPES),
                category,
                root_cause,
                resolution,
                int(escalated),
                time_to_resolution,
                random_datetime().isoformat(),
            ),
        )

    conn.commit()
    conn.close()
    print(f"Generated {NUM_TICKETS} synthetic support tickets.")

if __name__ == "__main__":
    main()