import os
from typing import Optional

import streamlit as st
import numpy as np
import pandas as pd
from PIL import Image
import requests

from spotify_utils import SpotifyClient, init_spotify_client_from_env
from ecg_visualizer import generate_ecg_art


def get_spotify_client() -> Optional[SpotifyClient]:
    """Try to read Spotify credentials from st.secrets first, then env vars."""
    client_id = None
    client_secret = None

    # Prefer Streamlit secrets if available
    try:
        client_id = st.secrets.get("SPOTIFY_CLIENT_ID", None)  # type: ignore[attr-defined]
        client_secret = st.secrets.get("SPOTIFY_CLIENT_SECRET", None)  # type: ignore[attr-defined]
    except Exception:
        pass

    if not client_id or not client_secret:
        client_id = os.getenv("SPOTIFY_CLIENT_ID")
        client_secret = os.getenv("SPOTIFY_CLIENT_SECRET")

    if not client_id or not client_secret:
        st.error(
            "Spotify credentials not found. Please set SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET "            "in Streamlit secrets or as environment variables."
        )
        return None

    return SpotifyClient(client_id, client_secret)


def load_album_image(url: Optional[str]) -> Optional[Image.Image]:
    if not url:
        return None
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        return Image.open(st.BytesIO(resp.content))  # type: ignore[attr-defined]
    except Exception:
        return None


def main() -> None:
    st.set_page_config(
        page_title="Heartbeat Orchestra",
        page_icon="❤️",
        layout="wide",
    )

    st.title("Heartbeat Orchestra 🎵❤️")
    st.caption("Music-driven emotional ECG visualization using Spotify audio features.")

    # Layout: sidebar for controls, main area for info + visualization
    st.sidebar.subheader("1) Song Search (Spotify)")
    query = st.sidebar.text_input("Song title, artist, or both", value="Love wins all IU")

    spotify_client = get_spotify_client()
    selected_track = None
    audio_features = None

    if spotify_client:
        if st.sidebar.button("Search & Select Track", type="primary"):
            with st.spinner("Searching on Spotify..."):
                results = spotify_client.search_track(query, limit=5)
            if not results:
                st.sidebar.warning("No tracks found. Try a different query.")
            else:
                # Let user pick one in main area
                st.session_state["search_results"] = results  # type: ignore[index]

    results = st.session_state.get("search_results", [])  # type: ignore[index]
    col_left, col_right = st.columns([2, 3])

    with col_left:
        if results:
            options = [f"{r['name']} – {r['artists']} ({r['release_year']})" for r in results]
            idx = st.selectbox("Select a track", range(len(results)), format_func=lambda i: options[i])
            selected_track = results[idx]
            with st.spinner("Fetching audio features..."):
                audio_features = spotify_client.get_audio_features(selected_track["id"])  # type: ignore[arg-type]

            st.markdown("### Track Information")

            # Display album cover + metadata
            track_details = spotify_client.get_track_details(selected_track["id"])  # type: ignore[arg-type]
            album = track_details.get("album", {}) or {}
            images = album.get("images", []) or []
            image_url = images[0]["url"] if images else selected_track.get("image_url")  # type: ignore[union-attr]

            cols = st.columns([1, 2])
            with cols[0]:
                if image_url:
                    st.image(image_url, use_column_width=True)
            with cols[1]:
                st.markdown(f"**{track_details.get('name', 'Unknown track')}**")
                artists = ", ".join(a.get("name", "") for a in track_details.get("artists", []) or [])
                st.write(artists)
                st.write(album.get("name", ""))

                release_date = album.get("release_date", "")
                if release_date:
                    st.write(f"Release: {release_date}")
                duration_ms = track_details.get("duration_ms", 0) or 0
                if duration_ms:
                    minutes = int(duration_ms // 60000)
                    seconds = int((duration_ms % 60000) // 1000)
                    st.write(f"Duration: {minutes}:{seconds:02d}")

            if audio_features:
                st.markdown("#### Spotify Audio Features")
                feat_keys = [
                    "energy",
                    "valence",
                    "danceability",
                    "tempo",
                    "acousticness",
                    "instrumentalness",
                    "liveness",
                ]
                data = {k: [audio_features.get(k, None)] for k in feat_keys}
                df = pd.DataFrame(data, index=["value"])
                st.dataframe(df, use_container_width=True)

        else:
            st.info("Use the sidebar to search for a track on Spotify.")
    # Sidebar controls for ECG styling
    st.sidebar.subheader("2) Waveform Structure")
    peak_height = st.sidebar.slider("Peak height", 0.5, 2.0, 1.2, 0.05)
    heart_freq = st.sidebar.slider("Heartbeat frequency scale", 0.5, 2.0, 1.0, 0.05)
    smoothness = st.sidebar.slider("Smoothness", 0.0, 1.0, 0.5, 0.05)

    st.sidebar.subheader("3) Artistic Style")
    style = st.sidebar.selectbox("ECG style", ["classic", "neon", "soft", "galaxy"], index=1)
    color_theme = st.sidebar.selectbox(
        "Color theme", ["auto", "warm", "cool", "neon", "mono"], index=0
    )
    line_width = st.sidebar.slider("Line thickness", 1.0, 8.0, 2.5, 0.5)
    glow_strength = st.sidebar.slider("Glow strength", 0.0, 1.0, 0.6, 0.05)
    background_style = st.sidebar.selectbox(
        "Background style", ["clean", "soft", "noise"], index=0
    )

    st.sidebar.subheader("4) Data Mapping Strength")
    tempo_influence = st.sidebar.slider("Tempo influence", 0.0, 1.0, 1.0, 0.05)
    energy_influence = st.sidebar.slider("Energy influence", 0.0, 1.0, 1.0, 0.05)
    valence_influence = st.sidebar.slider("Valence influence", 0.0, 1.0, 1.0, 0.05)

    st.sidebar.subheader("5) Generation Control")
    duration_sec = st.sidebar.slider("Visualization duration (seconds)", 5, 20, 10, 1)
    seed = st.sidebar.slider("Random seed", 0, 9999, 42, 1)
    dpi = st.sidebar.selectbox("Resolution (DPI)", [100, 150, 200, 300], index=1)

    with col_right:
        st.markdown("### Emotional ECG Visualization")

        if selected_track and audio_features:
            # Use audio feature values, modulated by sliders
            bpm = float(audio_features.get("tempo", 120.0)) * heart_freq
            energy = float(audio_features.get("energy", 0.5))
            valence = float(audio_features.get("valence", 0.5))
            danceability = float(audio_features.get("danceability", 0.5))

            fig, png_bytes = generate_ecg_art(
                duration_sec=duration_sec,
                bpm=bpm,
                energy=energy,
                valence=valence,
                danceability=danceability,
                style=style,
                color_theme=color_theme,
                line_width=line_width,
                smoothness=smoothness,
                glow_strength=glow_strength,
                tempo_influence=tempo_influence,
                energy_influence=energy_influence,
                valence_influence=valence_influence,
                seed=seed,
                dpi=dpi,
                background_style=background_style,
            )

            st.pyplot(fig, use_container_width=True)
            st.download_button(
                label="Download ECG as PNG",
                data=png_bytes,
                file_name="heartbeat_ecg.png",
                mime="image/png",
            )
        else:
            st.info("Once you select a track, the emotional ECG visualization will appear here.")


if __name__ == "__main__":
    main()
