# Heartbeat Orchestra 🎵❤️

Music-driven emotional ECG visualization using the Spotify Web API + Streamlit.

This project is a **template** you can push directly to GitHub and deploy on **Streamlit Cloud**.
It uses the **Spotify Web API** to fetch audio features for a given track (energy, valence, tempo, etc.)
and then generates a **generative-art style ECG image** based on those features.

---

## 1. Features

- Search a song by name (via Spotify Search API)
- Display basic track info:
  - Album cover
  - Track name / artist / album / release year
  - Key audio features (energy, valence, danceability, tempo, etc.)
- Generate an **artistic ECG-style visualization** driven by Spotify audio features
- Let the user adjust:
  - ECG style
  - Color theme
  - Line thickness
  - Smoothness
  - Glow strength (visual effect)
  - Music → waveform mapping strength (tempo / energy / valence)
- Download the generated ECG as a PNG

---

## 2. Setup

### 2.1. Create a Spotify application

1. Go to the Spotify Developer Dashboard:  
   https://developer.spotify.com/dashboard
2. Log in with your Spotify account.
3. Create a new app.
4. Copy the **Client ID** and **Client Secret**.

### 2.2. Set environment variables (local development)

On macOS / Linux (zsh / bash):

```bash
export SPOTIFY_CLIENT_ID="your_client_id_here"
export SPOTIFY_CLIENT_SECRET="your_client_secret_here"
```

On Windows (PowerShell):

```powershell
$Env:SPOTIFY_CLIENT_ID="your_client_id_here"
$Env:SPOTIFY_CLIENT_SECRET="your_client_secret_here"
```

On Streamlit Cloud, add these as **secrets**:

```toml
SPOTIFY_CLIENT_ID = "your_client_id_here"
SPOTIFY_CLIENT_SECRET = "your_client_secret_here"
```

(Then in the app we read them via `st.secrets`.)

---

## 3. Installation

```bash
pip install -r requirements.txt
```

---

## 4. Run locally

```bash
streamlit run streamlit_app.py
```

Then open the URL shown in the terminal (usually http://localhost:8501).

---

## 5. Files overview

- `streamlit_app.py`  
  Main Streamlit app (UI + control flow).

- `spotify_utils.py`  
  Helper functions for talking to the Spotify Web API
  (authenticate, search tracks, get audio features, etc.).

- `ecg_visualizer.py`  
  Functions for generating ECG-like generative-art images
  using Matplotlib + NumPy.

You can safely modify the ECG styles, color mapping, and layout to match your
visual taste or professor's feedback.

---

## 6. Deployment (Streamlit Cloud)

1. Push this folder to a public GitHub repository.
2. Go to https://share.streamlit.io or Streamlit Community Cloud.
3. Create a new app, point it to your repo + `streamlit_app.py`.
4. In **App settings → Secrets**, add:

```toml
SPOTIFY_CLIENT_ID = "your_client_id_here"
SPOTIFY_CLIENT_SECRET = "your_client_secret_here"
```

5. Deploy. Now you have a live URL you can submit for your class.

---

Have fun turning songs into heartbeats ❤
