# project_utils.py
import os, requests, sqlite3, time
from collections import Counter
from textblob import TextBlob
import matplotlib.pyplot as plt

# ---------- KKBOX helpers (user supplies access_token) ----------
def kkbox_search_track(track_name, artist_name, access_token, limit=1):
    """
    Return top track dict from KKBOX search result. Caller must supply access_token.
    """
    url = "https://api.kkbox.com/v1.1/search"  # KKBOX base search path (v1.1)
    headers = {"Authorization": f"Bearer {access_token}"}
    params = {"q": f"{track_name} {artist_name}", "type": "track", "limit": limit}
    r = requests.get(url, headers=headers, params=params)
    r.raise_for_status()
    hits = r.json().get("tracks", {}).get("data", [])
    return hits[0] if hits else None

def kkbox_get_artist(artist_id, access_token):
    url = f"https://api.kkbox.com/v1.1/artists/{artist_id}"
    headers = {"Authorization": f"Bearer {access_token}"}
    r = requests.get(url, headers=headers)
    r.raise_for_status()
    return r.json().get("data")

def kkbox_get_artist_top_tracks(artist_id, access_token, territory="TW", limit=50):
    url = f"https://api.kkbox.com/v1.1/artists/{artist_id}/top-tracks"
    headers = {"Authorization": f"Bearer {access_token}"}
    params = {"territory": territory, "limit": limit}
    r = requests.get(url, headers=headers, params=params)
    r.raise_for_status()
    return r.json().get("data", [])

# ---------- Genius metadata (uses GENIUS_TOKEN env var) ----------
def get_song_metadata_genius(song_title, artist_name, token=None):
    token = token or os.getenv("GENIUS_TOKEN")
    if not token: raise RuntimeError("GENIUS_TOKEN required")
    headers = {"Authorization": f"Bearer {token}"}
    s = requests.get("https://api.genius.com/search", params={"q":f"{song_title} {artist_name}"}, headers=headers)
    s.raise_for_status()
    hits = s.json()["response"]["hits"]
    if not hits: return None
    song_id = hits[0]["result"]["id"]
    d = requests.get(f"https://api.genius.com/songs/{song_id}", headers=headers); d.raise_for_status()
    song = d.json()["response"]["song"]
    return {
        "song_id": song_id,
        "full_title": song.get("full_title"),
        "annotation_count": song.get("annotation_count", 0),
        "pyongs_count": song.get("pyongs_count", 0),
        "pageviews": song.get("stats", {}).get("pageviews", 0)
    }

# ---------- SQLite helpers ----------
def create_tables(db_path="project.db"):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.executescript("""
    CREATE TABLE IF NOT EXISTS tracks (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      kkbox_track_id TEXT UNIQUE,
      title TEXT,
      artist TEXT,
      listens INTEGER
    );
    CREATE TABLE IF NOT EXISTS genius_meta (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      kkbox_track_id TEXT,
      song_id INTEGER,
      annotation_count INTEGER,
      pyongs_count INTEGER,
      pageviews INTEGER,
      FOREIGN KEY(kkbox_track_id) REFERENCES tracks(kkbox_track_id)
    );
    CREATE TABLE IF NOT EXISTS lyrics (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      kkbox_track_id TEXT,
      lyrics TEXT,
      FOREIGN KEY(kkbox_track_id) REFERENCES tracks(kkbox_track_id)
    );
    CREATE TABLE IF NOT EXISTS artists (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      artist_id TEXT UNIQUE,
      name TEXT,
      territories TEXT
    );
    """)
    conn.commit(); conn.close()

def insert_track(conn, kkbox_id, title, artist, listens=None):
    cur = conn.cursor()
    cur.execute("""
      INSERT OR IGNORE INTO tracks (kkbox_track_id,title,artist,listens) VALUES (?,?,?,?)
    """, (kkbox_id, title, artist, listens))
    conn.commit()

def insert_genius_meta(conn, kkbox_id, meta):
    cur = conn.cursor()
    cur.execute("""
      INSERT INTO genius_meta (kkbox_track_id,song_id,annotation_count,pyongs_count,pageviews)
      VALUES (?,?,?,?,?)
    """, (kkbox_id, meta["song_id"], meta["annotation_count"], meta["pyongs_count"], meta["pageviews"]))
    conn.commit()

def insert_lyrics(conn, kkbox_id, lyrics_text):
    cur = conn.cursor()
    cur.execute("INSERT INTO lyrics (kkbox_track_id,lyrics) VALUES (?,?)", (kkbox_id, lyrics_text))
    conn.commit()

def insert_artist(conn, artist_id, name, territories_str):
    cur = conn.cursor()
    cur.execute("INSERT OR IGNORE INTO artists (artist_id,name,territories) VALUES (?,?,?)",
                (artist_id, name, territories_str))
    conn.commit()

# ---------- Text analysis ----------
def analyze_lyrics(lyrics_text, top_n=30):
    tokens = [w.lower() for w in lyrics_text.split() if w.isalpha() or w.isalnum()]
    freq = Counter(tokens)
    sentiment = TextBlob(lyrics_text).sentiment.polarity
    return {"freq": freq.most_common(top_n), "sentiment": sentiment}

# ---------- Visualizations (Matplotlib) ----------
def plot_annotations_vs_listens(annotation_counts, listens, outpath="scatter.png"):
    plt.figure()
    plt.scatter(listens, annotation_counts)
    plt.xlabel("Listens (KKBOX)")
    plt.ylabel("Annotation count (Genius)")
    plt.title("Annotations vs Listens")
    plt.savefig(outpath); plt.close()

def plot_annotation_histogram(annotation_counts, outpath="hist.png"):
    plt.figure()
    plt.hist(annotation_counts, bins=20)
    plt.xlabel("Annotation count")
    plt.ylabel("Number of tracks")
    plt.title("Annotation count distribution")
    plt.savefig(outpath); plt.close()

def plot_region_bar(territory_counts, outpath="territory_bar.png"):
    # territory_counts: dict {territory: count}
    names = list(territory_counts.keys()); vals = list(territory_counts.values())
    plt.figure(figsize=(8,4)); plt.bar(names, vals)
    plt.xlabel("Territory"); plt.ylabel("Top tracks count")
    plt.title("Top tracks per territory")
    plt.tight_layout(); plt.savefig(outpath); plt.close()

# ---------- Usage note ----------
# 1) create_tables()
# 2) call kkbox_search_track(...) to get track dict, insert_track(...)
# 3) get song metadata from Genius, insert_genius_meta(...)
# 4) fetch lyrics (use get_lyrics from earlier message), insert_lyrics(...)
# 5) analyze_lyrics(), then create plots


