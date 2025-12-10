# short_pipeline_run.py
import time
import sqlite3
from project_utils import (
    kkbox_search_track, kkbox_get_artist,
    get_song_metadata_genius, insert_track,
    insert_genius_meta, insert_lyrics, create_tables
)
from project_utils import analyze_lyrics
from project_utils import insert_artist
from project_utils import kkbox_get_artist_top_tracks
from project_utils import get_lyrics

KKBOX_ACCESS_TOKEN = "YOUR_KKBOX_ACCESS_TOKEN"   # must be provided
DB_PATH = "project.db"

# up to 25 search terms per run
SEARCH_TERMS = [
    "Taylor Swift", "Drake", "SZA", "The Weeknd", "Kendrick Lamar",
    "Ariana Grande", "Bad Bunny", "Olivia Rodrigo", "Doja Cat", "21 Savage",
    "Metro Boomin", "Future", "Billie Eilish", "Post Malone", "J. Cole",
    "Bruno Mars", "Travis Scott", "Coldplay", "Dua Lipa", "Ed Sheeran",
    "Frank Ocean", "Playboi Carti", "Paramore", "Lana Del Rey", "Lil Baby"
]

def run_pipeline_once():
    print("Starting a 25-item pipeline run...")

    # create database if not exists
    create_tables(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    count_added = 0

    for term in SEARCH_TERMS:
        if count_added >= 25:
            break
        
        print(f"\nSearching KKBOX for: {term}")

        result = kkbox_search_track(term, term, KKBOX_ACCESS_TOKEN)
        if result is None:
            print("No track found.")
            continue
        
        kkbox_id = result["id"]
        title = result["name"]
        artist = result["album"]["artist"]["name"]
        listens = result.get("play_count", None)

        # avoid duplicates
        cur.execute("SELECT 1 FROM tracks WHERE kkbox_track_id=?", (kkbox_id,))
        if cur.fetchone():
            print("Duplicate track — skipping.")
            continue

        print("Inserting track...")
        insert_track(conn, kkbox_id, title, artist, listens)

        # GENIUS metadata
        print("Getting Genius metadata...")
        meta = get_song_metadata_genius(title, artist)
        if meta:
            insert_genius_meta(conn, kkbox_id, meta)

        # LYRICS
        print("Fetching lyrics...")
        lyrics = get_lyrics(title, artist)
        if lyrics:
            insert_lyrics(conn, kkbox_id, lyrics)

        # ARTIST DATA (optional but strong for your heatmap)
        artist_id = result["album"]["artist"]["id"]
        print("Fetching artist details...")
        artist_data = kkbox_get_artist(artist_id, KKBOX_ACCESS_TOKEN)
        
        if artist_data:
            territories = artist_data.get("territories", [])
            territories_string = ",".join(territories)
            insert_artist(conn, artist_id, artist, territories_string)

        # Slow down slightly to avoid rate limits
        time.sleep(0.3)

        count_added += 1
        print(f"Added item #{count_added}")

    conn.close()
    print("\nPipeline run complete.")
    print(f"Total new items added this run: {count_added}")

if __name__ == "__main__":
    run_pipeline_once()
