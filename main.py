from openai import OpenAI
import feedparser
import requests

# create client
client = OpenAI()

print("Podcast agent is starting...")
podcast_name = input("Enter the podcast name: ")
while True:
    user_email = input("Enter your email address: ")
    
    if "@" in user_email and "." in user_email:
        break
    else:
        print("Invalid email. Please enter a valid email address.")


# STEP: Search for podcast
search_url = "https://itunes.apple.com/search"

params = {
    "term": podcast_name,
    "media": "podcast",
    "limit": 5
}

response = requests.get(search_url, params=params)
data = response.json()

results = data.get("results", [])

valid_podcasts = []

print("\nSearching for working podcasts...\n")

for podcast in results:
    feed_url = podcast.get("feedUrl")
    
    if not feed_url:
        continue

    feed = feedparser.parse(feed_url)
    
    if feed.entries:  # only keep if it has episodes
        valid_podcasts.append(podcast)

# Check if any valid podcasts found
if not valid_podcasts:
    print("No valid podcasts with episodes found. Try another search.")
    exit()

# Show only valid ones
print("Select a podcast:")
for i, podcast in enumerate(valid_podcasts):
    print(f"{i + 1}. {podcast['collectionName']}")

choice = int(input("Enter number: ")) - 1

selected_podcast = valid_podcasts[choice]
feed_url = selected_podcast.get("feedUrl")

print("\nSelected:", selected_podcast["collectionName"])
print("RSS Feed:", feed_url)

# Parse again for use later
feed = feedparser.parse(feed_url)

print("\nEpisodes found in feed:")
for episode in feed.entries[:5]:
    print("Title:", episode.title)
    print("Published:", episode.get("published", "No date found"))
    print("---")

# STEP 2: Check if feed worked
if not feed.entries:
    print("Error: Could not find any podcast episodes. Check the RSS feed URL.")
    exit()

# STEP 3: Get latest episode
latest_episode = feed.entries[0]

title = latest_episode.title
description = latest_episode.summary
published_date = latest_episode.get("published", "No date found")

print("\nLatest Episode:")
print("Title:", title)
print("Published:", published_date)
print("Description:", description[:500])

# send a prompt to AI
response = client.responses.create(
    model="gpt-5-mini",
    input=f"""
ROLE:
You are a personal podcast assistant.

TASK:
Summarise and extract actionable insights from this podcast episode.

CONTEXT:
Title: {title}

Description:
{description}

OUTPUT FORMAT:
Summary:
- ...

Key Insights:
- ...

Action Plan:
- Today:
- This Week:
- This Month:

RULES:
- Be practical and concise
- Do not ask follow-up questions
- Do not include anything outside the format
"""
)

ai_summary = response.output_text

print("\nAI Analysis:\n")
print(ai_summary)


# print the AI response
print(response.output_text)