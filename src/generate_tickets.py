import random
import sqlite3
from datetime import datetime, timedelta

DB_PATH = "data/charging.db"

random.seed(42)  # reproducerbara resultat

ISSUES = {
    "Laddning startar inte": {
        "root_causes": ["Nätverksfel mot laddaren", "Hårdvarufel i kontakten",
                         "RFID-tagg registrerades inte", "Användarfel - fel appflöde"],
        "resolutions": ["Fjärromstart av laddaren", "Guidat kund genom appen på telefon",
                         "Ersatt/reparerat kontakt på plats",
                         "Ingen åtgärd behövdes - fungerade vid omförsök"],
    },
    "Betalning misslyckades": {
        "root_causes": ["Betalningsleverantör nere", "Utgånget kort",
                         "Fel i prissättningsregel", "Dubbeldebitering"],
        "resolutions": ["Manuell återbetalning", "Kund ombads uppdatera kortuppgifter",
                         "Eskalerad till betalningsleverantör", "Justerat pris i systemet"],
    },
    "App visar fel status": {
        "root_causes": ["Fördröjning i datasynk", "Mjukvarubugg i app",
                         "Laddaren rapporterar fel status till backend"],
        "resolutions": ["Manuell statuskorrigering", "Guidat kund att starta om appen",
                         "Eskalerad till utvecklingsteam"],
    },
    "Fel effekt / långsam laddning": {
        "root_causes": ["Överbelastning i lokalt elnät", "Fordonets egen begränsning",
                         "Feljusterad effektkurva i laddaren"],
        "resolutions": ["Förklarat begränsning för kund", "Schemalagd teknikerbesök",
                         "Fjärrjustering av effektinställning"],
    },
    "Kontakt/kabel skadad": {
        "root_causes": ["Fysiskt slitage", "Vandalisering", "Tillverkningsfel"],
        "resolutions": ["Skickad tekniker för byte", "Station avstängd i väntan på reparation"],
    },
}

CUSTOMER_TYPES = ["Privatperson", "Företag", "Flottkund"]

def weighted_escalation(root_cause):
    # Grundorsaker som kräver extern part/tekniker eskaleras oftare
    if any(word in root_cause for word in
           ["leverantör", "utvecklingsteam", "tekniker", "Vandalisering", "Tillverkningsfel"]):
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
        raise RuntimeError("Inga stationer hittades - kör build_database.py först.")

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
    print(f"Genererade {NUM_TICKETS} syntetiska supportärenden.")

if __name__ == "__main__":
    main()