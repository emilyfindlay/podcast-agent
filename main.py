from openai import OpenAI
import feedparser
import requests

# create client
client = OpenAI()

print("Podcast agent is starting...")
podcast_name = input("Enter the podcast name: ")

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

# Check if any podcasts found
if not results:
    print("No podcasts found. Try a different name.")
    exit()

# Show options
print("\nSelect a podcast:")
for i, podcast in enumerate(results):
    print(f"{i + 1}. {podcast['collectionName']}")

# User selects
choice = int(input("Enter number: ")) - 1

selected_podcast = results[choice]
feed_url = selected_podcast.get("feedUrl")

# Check RSS exists
if not feed_url:
    print("No RSS feed found for this podcast.")
    exit()

print("\nSelected:", selected_podcast["collectionName"])
print("RSS Feed:", feed_url)

# Now parse the feed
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

print("\nAI Analysis:\n")

# print the AI response
print(response.output_text)