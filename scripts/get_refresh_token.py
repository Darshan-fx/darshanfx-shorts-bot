"""One-time helper to generate YOUTUBE_REFRESH_TOKEN for GitHub Actions.

Usage:
  1. Download OAuth Client JSON from Google Cloud Console (Desktop app).
  2. Save it here as `client_secret.json` (ignored by .gitignore).
  3. Run: python scripts/get_refresh_token.py
  4. Copy the printed CLIENT_ID, CLIENT_SECRET & REFRESH_TOKEN into GitHub Secrets.
"""

from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def main() -> None:
    secret_path = Path(__file__).resolve().parent.parent / "client_secret.json"
    if not secret_path.exists():
        raise FileNotFoundError(
            f"Missing {secret_path}\n"
            "Google Cloud Console -> APIs & Services -> Credentials -> "
            "Download OAuth 2.0 Client ID (Desktop App) as client_secret.json"
        )

    flow = InstalledAppFlow.from_client_secrets_file(str(secret_path), SCOPES)
    creds = flow.run_local_server(
        port=8080,
        prompt="consent",
        access_type="offline",
    )

    print("\n" + "=" * 60)
    print("COPY THESE 3 VALUES INTO GITHUB -> SETTINGS -> SECRETS -> ACTIONS")
    print("=" * 60)
    print(f"YOUTUBE_CLIENT_ID={creds.client_id}")
    print(f"YOUTUBE_CLIENT_SECRET={creds.client_secret}")
    print(f"YOUTUBE_REFRESH_TOKEN={creds.refresh_token}")
    print("=" * 60)
    print("IMPORTANT: Never share or commit client_secret.json or these tokens!")


if __name__ == "__main__":
    main()
