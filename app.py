
import os
import time
import requests
import streamlit as st
from dotenv import load_dotenv

from agno.agent import Agent
from agno.models.groq import Groq

load_dotenv()

st.set_page_config(
    page_title="YouTube AI Summarizer",
    page_icon="🎥",
    layout="centered"
)

st.title("🎥 YouTube AI Summarizer")
st.write(
    "Get short, easy-to-understand summaries "
    "of YouTube videos using AI."
)
st.divider()

video_url = st.text_input(
    "Enter YouTube Video URL",
    placeholder="https://www.youtube.com/watch?v=..."
)

def get_transcript(url):
    api_key = os.getenv("SUPADATA_API_KEY")

    if not api_key:
        raise Exception("Supadata API key is missing. Check your .env file.")

    headers = {"x-api-key": api_key}

    response = requests.get(
        "https://api.supadata.ai/v1/transcript",
        headers=headers,
        params={
            "url": url,
            "text": "true",
            "mode": "native"
        },
        timeout=40
    )

    data = response.json()

    if response.status_code not in (200, 202):
        message = data.get("message", "Transcript could not be fetched.")
        raise Exception(message)

    # Handle long-video processing jobs
    if "jobId" in data:
        job_id = data["jobId"]

        for _ in range(30):
            time.sleep(3)

            job_response = requests.get(
                f"https://api.supadata.ai/v1/transcript/{job_id}",
                headers=headers,
                timeout=30
            )

            job_data = job_response.json()

            if job_data.get("status") == "completed":
                data = job_data.get("result", job_data)
                break

            if job_data.get("status") == "failed":
                raise Exception("Transcript processing failed.")

        else:
            raise Exception("Transcript is taking too long. Please try again.")

    content = data.get("content")

    if not content:
        raise Exception("No transcript is available for this video.")

    if isinstance(content, list):
        transcript_text = " ".join(
            item.get("text", "") for item in content
        )
    else:
        transcript_text = content

    if not transcript_text.strip():
        raise Exception("Transcript is empty.")

    return transcript_text

if st.button("Generate Summary", type="primary"):

    if not video_url.strip():
        st.warning("Please enter a YouTube video URL.")

    elif not (
        "youtube.com/" in video_url or "youtu.be/" in video_url
    ):
        st.warning("Please enter a valid YouTube URL.")

    else:
        try:
            with st.spinner("Fetching video transcript..."):
                transcript = get_transcript(video_url)

            with st.spinner("AI is analyzing your video..."):
                agent = Agent(
                    model=Groq(id="openai/gpt-oss-120b"),
                    instructions=[
                        "Summarize the video in simple English.",
                        "Explain the main idea clearly.",
                        "List the most important points.",
                        "Provide a short conclusion.",
                        "Use clear headings and bullet points."
                    ],
                    markdown=True
                )

                response = agent.run(
                    f"Summarize this YouTube video transcript:\n\n{transcript}"
                )

            st.success("Summary Generated Successfully!")
            st.markdown(response.content)

        except Exception as e:
            st.error(f"Unable to generate summary: {e}")

st.divider()
st.caption("Powered by Python, Supadata, Agno and Groq AI")
