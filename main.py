from openai import OpenAI
import feedparser
import requests
import smtplib
from email.message import EmailMessage
import os
import re
from html import unescape

# create client
client = OpenAI()

def get_user_email():
    while True:
        user_email = input("Enter your email address: ").strip()
        
        if "@" in user_email and "." in user_email:
            return user_email
        else:
            print("Invalid email. Please enter a valid email address.")

def search_podcasts(podcast_name):
    search_url = "https://itunes.apple.com/search"

    params = {
        "term": podcast_name,
        "media": "podcast",
        "limit": 5
    }

    response = requests.get(search_url, params=params)
    data = response.json()

    return data.get("results", [])

def filter_valid_podcasts(results):
    valid_podcasts = []

    print("\nSearching for working podcasts...\n")

    for podcast in results:
        feed_url = podcast.get("feedUrl")

        if not feed_url:
            continue

        feed = feedparser.parse(feed_url)

        if feed.entries:
            valid_podcasts.append(podcast)

    return valid_podcasts

def choose_podcast(valid_podcasts):
    print("Select a podcast:")
    for i, podcast in enumerate(valid_podcasts):
        print(f"{i + 1}. {podcast['collectionName']}")

    while True:
        try:
            choice = int(input("Enter number: ")) - 1

            if 0 <= choice < len(valid_podcasts):
                return valid_podcasts[choice]

            print("Please enter a valid number.")
        except ValueError:
            print("Please enter a number.")

def clean_html(text):
    if not text:
        return "No description available."

    # Convert HTML entities like &amp; into normal characters
    text = unescape(text)

    # Remove HTML tags
    text = re.sub(r"<.*?>", "", text)

    # Replace multiple spaces/newlines with a single space
    text = re.sub(r"\s+", " ", text).strip()

    return text


print("Podcast agent is starting...")
podcast_name = input("Enter the podcast name: ")
user_email = get_user_email()

results = search_podcasts(podcast_name)
valid_podcasts = filter_valid_podcasts(results)

# Check if any valid podcasts found
if not valid_podcasts:
    print("No valid podcasts with episodes found. Try another search.")
    exit()

selected_podcast = choose_podcast(valid_podcasts)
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
raw_description = latest_episode.get("summary", "No description available.")
description = clean_html(raw_description)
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

# STEP: Send email
sender_email = os.getenv("SENDER_EMAIL")
sender_password = os.getenv("SENDER_APP_PASSWORD")

if not sender_email or not sender_password:
    print("\nEmail not sent: missing sender email or app password in environment variables.")
    exit()

msg = EmailMessage()
msg["Subject"] = f"Podcast Summary: {title}"
msg["From"] = sender_email
msg["To"] = user_email

msg.set_content(f"""
Podcast: {selected_podcast["collectionName"]}
Episode: {title}
Published: {published_date}

AI Summary:

{ai_summary}
""")

with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
    smtp.login(sender_email, sender_password)
    smtp.send_message(msg)

print(f"\nEmail sent successfully to {user_email}")
