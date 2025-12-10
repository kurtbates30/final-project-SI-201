# Name: Kurt Bates
# Email: Kurtbts@Umich.edu
# Date: 11-26-2025
# Description: Test code for project 

import requests
import os

# KKbox APi 

from kkbox_developer_sdk.auth_flow import KKBOXOAuth

#auth = KKBOXOAuth(CLIENT_ID, CLIENT_SECRET)
#token = auth.fetch_access_token_by_client_credentials()

#export GENIUS_TOKEN="your_api_key_here"


def get_lyrics(song_title, artist_name):
    """
    Fetch lyrics from the Lyrics.ovh API.
    
    Input:
        song_title (str): Name of the song.
        artist_name (str): Name of the artist.
    
    Output:
        str: Raw lyrics text, or None if not found.
    """
    base_url = "https://api.lyrics.ovh/v1"
    url = f"{base_url}/{artist_name}/{song_title}"

    try:
        response = requests.get(url)
        
        # If the request failed (404, 500, etc.)
        if response.status_code != 200:
            print(f"Error: Could not retrieve lyrics for {artist_name} - {song_title}")
            return None

        data = response.json()

        # Lyrics.ovh returns a dict: {"lyrics": "..."}
        lyrics = data.get("lyrics", None)

        if not lyrics:
            print(f"No lyrics found for {artist_name} - {song_title}")
            return None

        return lyrics

    except Exception as e:
        print("Request failed:", e)
        return None

# Example usage
lyrics = get_lyrics("Come Together", "The Beatles")
#lyrics = get_lyrics("Blinding Lights", "The Weeknd")
print(lyrics) 


def get_song_metadata(song_title, artist_name):

    token = os.getenv("GENIUS_TOKEN")
    if not token:
        print("Error: GENIUS_TOKEN not found.")
        return None

    headers = {"Authorization": f"Bearer {token}"}

    # 1. SEARCH GENIUS FOR THE SONG
    search_url = "https://api.genius.com/search"
    params = {"q": f"{song_title} {artist_name}"}

    try:
        search_response = requests.get(search_url, params=params, headers=headers)

        if search_response.status_code != 200:
            print("Error: search request failed.")
            return None
        
        results = search_response.json()["response"]["hits"]

        if not results:
            print("No results found on Genius.")
            return None

        # Take the top result
        top_hit = results[0]["result"]
        song_id = top_hit["id"]

    except Exception as e:
        print("Search request failed:", e)
        return None
"""
    # 2. FETCH SONG DETAILS USING THE SONG ID
    song_url = f"https://api.genius.com/songs/{song_id}"

    try:
        detail_response = requests.get(song_url, headers=headers)

        if detail_response.status_code != 200:
            print("Error: Genius song data request failed.")
            return None

        song_data = detail_response.json()["response"]["song"]

        return {
            "song_id": song_id,
            "full_title": song_data.get("full_title"),
            "annotation_count": song_data.get("annotation_count", 0),
            "pyongs_count": song_data.get("pyongs_count", 0),
            "stats_pageviews": song_data.get("stats", {}).get("pageviews", 0)
        }

    except Exception as e:
        print("Song metadata request failed:", e)
        return None
        """