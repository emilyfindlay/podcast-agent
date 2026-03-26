from openai import OpenAI
import feedparser

# create client
client = OpenAI()

print("Podcast agent is starting...")
podcast_name = input("Enter the podcast name: ")

# STEP 1: Get podcast feed
feed_url = "https://feeds.simplecast.com/54nAGcIl"  # example podcast
feed = feedparser.parse(feed_url)

# STEP 2: Check if feed worked
if not feed.entries:
    print("Error: Could not find any podcast episodes. Check the RSS feed URL.")
    exit()

# STEP 3: Get latest episode
latest_episode = feed.entries[0]

title = latest_episode.title
description = latest_episode.summary

print("\nLatest Episode:")
print("Title:", title)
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