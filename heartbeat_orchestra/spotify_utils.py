import os
import time
from typing import Optional, Dict, Any, List

import requests


SPOTIFY_TOKEN_URL = "https://accounts.spotify.com/api/token"
SPOTIFY_API_BASE = "https://api.spotify.com/v1"


class SpotifyClient:
    """Simple helper client for Spotify Web API using Client Credentials flow.

    This class ONLY uses the **Client Credentials** flow (no user login),
    which is enough for:
      - searching tracks
      - reading audio features
      - reading track metadata
    """

    def __init__(self, client_id: str, client_secret: str) -> None:
        self.client_id = client_id
        self.client_secret = client_secret
        self._access_token: Optional[str] = None
        self._expires_at: float = 0.0

    def _ensure_token(self) -> None:
        """Fetch a new access token if the current one is missing or expired."""
        now = time.time()
        if self._access_token and now < self._expires_at - 30:
            return

        auth_resp = requests.post(
            SPOTIFY_TOKEN_URL,
            data={"grant_type": "client_credentials"},
            auth=(self.client_id, self.client_secret),
            timeout=10,
        )
        auth_resp.raise_for_status()
        data = auth_resp.json()
        self._access_token = data["access_token"]
        # expires_in is seconds
        self._expires_at = now + float(data.get("expires_in", 3600))

    def _get_headers(self) -> Dict[str, str]:
        self._ensure_token()
        return {"Authorization": f"Bearer {self._access_token}"}

    # ---------- Public helpers ----------

    def search_track(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Search tracks by query string.

        Returns a list of simplified track dicts with:
        - id, name, artists, album, release_year, image_url
        """
        params = {
            "q": query,
            "type": "track",
            "limit": limit,
        }
        resp = requests.get(
            f"{SPOTIFY_API_BASE}/search",
            headers=self._get_headers(),
            params=params,
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        items = data.get("tracks", {}).get("items", []) or []
        results: List[Dict[str, Any]] = []
        for t in items:
            album = t.get("album", {}) or {}
            images = album.get("images", []) or []
            # pick medium size if available
            image_url = images[1]["url"] if len(images) > 1 else (images[0]["url"] if images else None)
            artists = ", ".join(a.get("name", "") for a in t.get("artists", []) or [])
            release_date = album.get("release_date", "") or ""
            release_year = release_date.split("-")[0] if release_date else ""
            results.append(
                {
                    "id": t.get("id"),
                    "name": t.get("name", "Unknown"),  # track name
                    "artists": artists,
                    "album": album.get("name", ""),
                    "release_year": release_year,
                    "image_url": image_url,
                }
            )
        return results

    def get_audio_features(self, track_id: str) -> Dict[str, Any]:
        """Get Spotify audio features for a given track id."""
        resp = requests.get(
            f"{SPOTIFY_API_BASE}/audio-features/{track_id}",
            headers=self._get_headers(),
            timeout=10,
        )
        resp.raise_for_status()
        return resp.json()

    def get_track_details(self, track_id: str) -> Dict[str, Any]:
        """Get full track metadata (including album / images)."""
        resp = requests.get(
            f"{SPOTIFY_API_BASE}/tracks/{track_id}",
            headers=self._get_headers(),
            timeout=10,
        )
        resp.raise_for_status()
        return resp.json()


def init_spotify_client_from_env() -> SpotifyClient:
    """Create SpotifyClient from environment variables or raise a helpful error.

    Expected variables:
      - SPOTIFY_CLIENT_ID
      - SPOTIFY_CLIENT_SECRET
    """
    client_id = os.getenv("SPOTIFY_CLIENT_ID")
    client_secret = os.getenv("SPOTIFY_CLIENT_SECRET")
    if not client_id or not client_secret:
        raise RuntimeError(
            "Spotify credentials not found. Please set SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET "            "as environment variables or in Streamlit secrets."
        )
    return SpotifyClient(client_id, client_secret)
