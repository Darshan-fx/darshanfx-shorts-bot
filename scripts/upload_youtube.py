"""Upload a generated Short MP4 to YouTube via YouTube Data API v3 (OAuth2)."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, List

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
TOKEN_URI = "https://oauth2.googleapis.com/token"


def _require_env(name: str) -> str:
    val = os.getenv(name, "").strip()
    if not val:
        raise EnvironmentError(
            f"Missing required environment variable: {name}. "
            "Check GitHub Repository Secrets or local .env file."
        )
    return val


def build_youtube_client():
    client_id = _require_env("YOUTUBE_CLIENT_ID")
    client_secret = _require_env("YOUTUBE_CLIENT_SECRET")
    refresh_token = _require_env("YOUTUBE_REFRESH_TOKEN")

    creds = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri=TOKEN_URI,
        client_id=client_id,
        client_secret=client_secret,
        scopes=SCOPES,
    )
    creds.refresh(Request())
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def build_description(tip: Dict) -> str:
    steps_block = "\n".join(f"{i + 1}. {s}" for i, s in enumerate(tip.get("steps", [])))
    shortcut = tip.get("shortcut", "")
    badge = tip.get("badge", "GRAPHIC DESIGN")
    cat_tag = tip.get("category", "design").replace(" ", "")
    channel_name = os.getenv("CHANNEL_NAME", "Darshan Fx")
    handle = os.getenv("CHANNEL_HANDLE", "@DarshanFx01")

    return (
        f"{tip['title'].replace('#Shorts', '').strip()}\n\n"
        f"Category: {badge}\n"
        + (f"Key Shortcut / Rule: {shortcut}\n\n" if shortcut else "\n")
        + f"Quick Steps:\n{steps_block}\n\n"
        f"Daily graphic design, Photoshop, Illustrator, CorelDRAW & Real Estate poster tips ke liye subscribe karein {channel_name} ({handle})!\n\n"
        f"#Shorts #YouTubeShorts #DarshanFx #GraphicDesign #{cat_tag} "
        f"#PhotoshopTips #IllustratorTips #CorelDRAW #DesignTips #HindiTutorial"
    )


def upload_short(
    video_path: Path,
    tip: Dict,
    privacy_status: str | None = None,
) -> str:
    """Upload MP4 Short and return the YouTube video ID."""
    if not video_path.exists():
        raise FileNotFoundError(f"Video file not found: {video_path}")

    privacy = (privacy_status or os.getenv("YOUTUBE_PRIVACY", "public")).strip().lower()
    if privacy not in {"public", "unlisted", "private"}:
        privacy = "public"

    title = tip["title"].strip()
    if "#shorts" not in title.lower():
        title = f"{title} #Shorts"
    title = title[:100]

    tags: List[str] = list(
        dict.fromkeys(
            [
                *tip.get("tags", []),
                "shorts",
                "youtube shorts",
                "graphic design tips",
                "hindi",
                "darshan fx",
            ]
        )
    )[:15]

    body = {
        "snippet": {
            "title": title,
            "description": build_description(tip),
            "tags": tags,
            "categoryId": "27",  # Education
            "defaultLanguage": "hi",
            "defaultAudioLanguage": "hi",
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
        },
    }

    youtube = build_youtube_client()
    media = MediaFileUpload(
        str(video_path),
        mimetype="video/mp4",
        chunksize=4 * 1024 * 1024,
        resumable=True,
    )

    print(f"[youtube] Uploading '{title}' ({privacy})...")
    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media,
    )

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"[youtube] Upload progress: {int(status.progress() * 100)}%")

    video_id = response["id"]
    print(f"[youtube] Uploaded successfully! https://youtube.com/shorts/{video_id}")
    return video_id
