
import streamlit as st
from dotenv import load_dotenv
from youtube_transcript_api import YouTubeTranscriptApi
from agno.agent import Agent
from agno.models.groq import Groq
from agno.tools.youtube import YouTubeTools

# Load API key
load_dotenv()

# Website configuration
st.set_page_config(
    page_title="YouTube AI Summarizer",
    page_icon="🎥",
    layout="centered"
)

# Website heading
st.title("🎥 YouTube AI Summarizer")

st.write(
    "Convert long YouTube videos into short, "
    "easy-to-understand summaries using AI."
)

st.divider()
from urllib.parse import urlparse, parse_qs

def get_video_id(url):
    parsed_url = urlparse(url)

    if parsed_url.hostname in ["youtu.be", "www.youtu.be"]:
        return parsed_url.path.lstrip("/")

    if parsed_url.hostname in ["youtube.com", "www.youtube.com", "m.youtube.com"]:
        return parse_qs(parsed_url.query).get("v", [None])[0]

    return None
# Get YouTube URL
video_url = st.text_input(
    "Enter YouTube Video URL",
    placeholder="https://www.youtube.com/watch?v=..."
)

# Generate summary button
if st.button("Generate Summary", type="primary"):

    if not video_url.strip():
        st.warning("Please enter a YouTube video URL.")

    elif "youtube.com/" not in video_url and "youtu.be/" not in video_url:
        st.warning("Please enter a valid YouTube URL.")

    else:
        with st.spinner("AI is analyzing your video..."):

            try:
                agent = Agent(
                    model=Groq(
                        id="openai/gpt-oss-120b"
                    ),

                    tools=[YouTubeTools(languages=["en", "hi", "te"])],

                    instructions=[
                        "Extract the available captions from the video.",
                        "Summarize the video in simple English.",
                        "List the important points.",
                        "Provide a short conclusion."
                    ],

                    markdown=True
                )

                response = agent.run(
                    f"Summarize this YouTube video: {video_url}"
                )

                st.success("Summary Generated Successfully!")

                st.markdown(response.content)

            except Exception as e:
                st.error(f"Something went wrong: {e}")

st.divider()

st.caption("Powered by Python, Agno and Groq AI")
