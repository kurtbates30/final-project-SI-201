# Name: Kurt Bates
# Email: Kurtbts@Umich.edu
# Date: 11-26-2025
# Description: Test code for project 

import requests
import os # Useful for loading sensitive keys from environment variables

# 1. IMPORTANT: Replace 'YOUR_GENIUS_ACCESS_TOKEN' with your actual token
# It's best practice to load this from an environment variable (e.g., os.environ.get('GENIUS_TOKEN'))
GENIUS_TOKEN = "YOUR_GENIUS_ACCESS_TOKEN" 

# Example Endpoint: Search for a song
search_term = "Imagine Dragons Believer"
search_url = "https://api.genius.com/search"

# Pass the token in the 'Authorization' header
headers = {
    'Authorization': f'Bearer {GENIUS_TOKEN}'
}

# Pass the search term as a query parameter 'q'
params = {
    'q': search_term
}

try:
    response = requests.get(search_url, headers=headers, params=params)
    response.raise_for_status() # Check for bad status codes (4xx or 5xx)

    data = response.json()
    
    print("✅ Genius API Search Successful:")
    print("-" * 30)

    # Extract and print the first hit's title and artist
    if data['response']['hits']:
        first_hit = data['response']['hits'][0]['result']
        print(f"Song Title: **{first_hit.get('title')}**")
        print(f"Artist: **{first_hit.get('artist_names')}**")
        print(f"Genius URL: {first_hit.get('url')}")
    else:
        print("No results found.")

except requests.exceptions.RequestException as e:
    print(f"❌ Error connecting to Genius API: {e}")
    # A 401 Unauthorized error often means the token is invalid or missing


# KKbox

# Endpoint to get available territories (usually does not require authentication)
territories_url = "https://api.kkbox.com/v1.1/territories"

try:
    response = requests.get(territories_url)
    response.raise_for_status() 

    data = response.json()
    
    print("✅ KKBOX Territory List Successful:")
    print("-" * 30)

    # Print the first few territories
    if data.get('territories'):
        print("Available Territories (First 3):")
        for territory in data['territories'][:3]:
            print(f"- **{territory.get('name')}** (ID: {territory.get('id')})")
    else:
        print("Could not retrieve territory list.")

except requests.exceptions.RequestException as e:
    print(f"❌ Error connecting to KKBOX API: {e}")

# NOTE: For most KKBOX endpoints (like getting track data), you would need to 
# request an 'Access Token' and include it in the 'Authorization' header, 
# similar to the Genius example above.

#