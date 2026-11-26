
import os
from dotenv import load_dotenv

from agno.agent import Agent
from agno.models.groq import Groq
from agno.tools.youtube import YouTubeTools

# Load API key
load_dotenv()

# Create YouTube AI Agent
agent = Agent(
    model=Groq(
        id="openai/gpt-oss-120b"
    ),

    tools=[YouTubeTools()],

    description="You are a YouTube AI assistant.",

    instructions=[
        "Extract captions from the YouTube video.",
        "Summarize the video in simple English.",
        "List the important points.",
        "Give a short conclusion."
    ],

    markdown=True,
    
)

# YouTube video URL
video_url = "https://www.youtube.com/watch?v=vStJoetOxJg"

# Generate summary
agent.print_response(
    f"Summarize this YouTube video: {video_url}",
    stream=True
)
