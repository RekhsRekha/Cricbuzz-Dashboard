import requests
import pyodbc



# ---------------- API ----------------
url = "https://cricbuzz-cricket.p.rapidapi.com/matches/v1/recent"
headers = {
    "X-RapidAPI-Key": "34073d83a3msh2a94c0bfee11171p12ff1cjsnb0603b8292c6",
    "X-RapidAPI-Host": "cricbuzz-cricket.p.rapidapi.com"
}

response = requests.get(url, headers=headers)
print("Status Code:", response.status_code)

data = response.json()

# ---------------- DB CONNECTION ----------------
conn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=cricket_db;"
    "Trusted_Connection=yes;"
)

cursor = conn.cursor()
print("Connected successfully!")

# ---------------- COUNTERS ----------------
total_series = 0
total_matches = 0

# ---------------- MAIN LOOP ----------------
if "typeMatches" in data:

    for match_type in data["typeMatches"]:
        for series in match_type.get("seriesMatches", []):

            series_wrapper = series.get("seriesAdWrapper")
            if not series_wrapper:
                continue

            series_id = series_wrapper.get("seriesId")
            series_name = series_wrapper.get("seriesName")

            print("Series:", series_name)

            # ---------------- INSERT SERIES ----------------
            try:
                cursor.execute("""
                    IF NOT EXISTS (SELECT 1 FROM series WHERE series_id = ?)
                    INSERT INTO series (series_id, series_name)
                    VALUES (?, ?)
                """, (series_id, series_id, series_name))
                total_series += 1
            except Exception as e:
                print("Series Insert Error:", e)

            # ---------------- MATCH LOOP ----------------
            for match in series_wrapper.get("matches", []):

                match_info = match.get("matchInfo", {})

                # ✅ FILTER ONLY COMPLETED MATCHES
                if match_info.get("state") != "Complete":
                    continue

                match_id = match_info.get("matchId")

                team1 = match_info.get("team1", {}).get("teamName", "Unknown")
                team2 = match_info.get("team2", {}).get("teamName", "Unknown")

                match_desc = match_info.get("matchDesc", "N/A")
                match_format = match_info.get("matchFormat", "N/A")
                status = match_info.get("status", "N/A")
                venue = match_info.get("venueInfo", {}).get("ground", "N/A")

                print(match_id, team1, "vs", team2)

                # ---------------- INSERT MATCH ----------------
                try:
                    cursor.execute("""
                        IF NOT EXISTS (SELECT 1 FROM matches WHERE match_id = ?)
                        INSERT INTO matches 
                        (match_id, series_id, team1, team2, match_desc, match_format, status, venue)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        match_id,
                        match_id,
                        series_id,
                        team1,
                        team2,
                        match_desc,
                        match_format,
                        status,
                        venue
                    ))

                    total_matches += 1

                except Exception as e:
                    print("Match Insert Error:", e)
                    
            players_data = [
    # RCB
    (101, "Virat Kohli", 1, "Batsman"),
    (102, "Faf du Plessis", 1, "Batsman"),
    (103, "Glenn Maxwell", 1, "All-rounder"),

    # CSK
    (201, "MS Dhoni", 2, "Wicketkeeper"),
    (202, "Ruturaj Gaikwad", 2, "Batsman"),
    (203, "Ravindra Jadeja", 2, "All-rounder"),

    # MI
    (301, "Rohit Sharma", 3, "Batsman"),
    (302, "Suryakumar Yadav", 3, "Batsman"),
    (303, "Jasprit Bumrah", 3, "Bowler"),

    # KKR
    (401, "Shreyas Iyer", 4, "Batsman"),
    (402, "Andre Russell", 4, "All-rounder"),
    (403, "Sunil Narine", 4, "All-rounder"),

    # SRH
    (501, "Pat Cummins", 5, "All-rounder"),
    (502, "Travis Head", 5, "Batsman"),
    (503, "Abhishek Sharma", 5, "All-rounder"),
]
           

conn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=cricket_db;"
    "Trusted_Connection=yes;"
)

cursor = conn.cursor()

for player in players_data:
    try:
        cursor.execute("""
            IF NOT EXISTS (SELECT 1 FROM players WHERE player_id = ?)
            INSERT INTO players (player_id, player_name, team_id, role)
            VALUES (?, ?, ?, ?)
        """, (player[0], player[0], player[1], player[2], player[3]))

    except Exception as e:
        print("Insert Error:", e)

conn.commit()
print("✅ Players inserted successfully")


# ---------------- COMMIT ----------------
conn.commit()

print("\n✅ FINAL COUNTS")
print("Series:", total_series)
print("Matches:", total_matches)

cursor.close()
conn.close()