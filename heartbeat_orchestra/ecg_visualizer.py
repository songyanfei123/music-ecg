from typing import Tuple, Dict
import io
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.figure import Figure


def _generate_base_ecg(num_beats: int, points_per_beat: int = 200) -> np.ndarray:
    """Generate a simple synthetic ECG-like waveform for a given number of beats.

    This is **not medical** ECG; it only mimics the general visual pattern:
    small p-wave, sharp QRS, then a t-wave.
    """
    # One beat template in [0, 1]
    t = np.linspace(0, 1, points_per_beat)
    # p-wave: small bump
    p = 0.15 * np.exp(-((t - 0.2) ** 2) / 0.002)
    # qrs complex: sharp tall spike
    qrs = -0.25 * np.exp(-((t - 0.45) ** 2) / 0.0005) + 1.0 * np.exp(-((t - 0.5) ** 2) / 0.0002) - 0.3 * np.exp(
        -((t - 0.55) ** 2) / 0.0005
    )
    # t-wave: medium bump
    tw = 0.35 * np.exp(-((t - 0.75) ** 2) / 0.004)
    beat = p + qrs + tw
    # Tile beats
    signal = np.tile(beat, num_beats)
    return signal


def generate_ecg_art(
    *,
    duration_sec: float,
    bpm: float,
    energy: float,
    valence: float,
    danceability: float,
    style: str = "classic",
    color_theme: str = "auto",
    line_width: float = 2.5,
    smoothness: float = 0.5,
    glow_strength: float = 0.6,
    tempo_influence: float = 1.0,
    energy_influence: float = 1.0,
    valence_influence: float = 1.0,
    seed: int = 42,
    dpi: int = 150,
    background_style: str = "clean",
) -> Tuple[Figure, bytes]:
    """Generate an ECG-like generative artwork as a Matplotlib figure and PNG bytes.

    Parameters are intentionally **artistic**, not medically accurate.
    """
    rng = np.random.default_rng(seed)

    # Compute number of beats based on duration & bpm (with tempo_influence)
    effective_bpm = max(40.0, bpm * (0.5 + tempo_influence * 0.5))
    beats_per_sec = effective_bpm / 60.0
    num_beats = max(2, int(duration_sec * beats_per_sec))

    base = _generate_base_ecg(num_beats, points_per_beat=220)

    # Energy affects amplitude
    amp_scale = 0.6 + energy_influence * energy * 1.4  # ~0.6–2.0
    signal = base * amp_scale

    # Add noise / jitter influenced by danceability + energy
    noise_level = 0.02 + 0.1 * energy + 0.15 * danceability
    noise = rng.normal(scale=noise_level, size=signal.shape)
    signal += noise

    # Smoothness control: 0 -> raw, 1 -> heavily smoothed
    if smoothness > 0:
        kernel_size = int(5 + smoothness * 40)
        kernel_size += 1 - (kernel_size % 2)  # make odd
        kernel = np.ones(kernel_size) / kernel_size
        signal = np.convolve(signal, kernel, mode="same")

    # Baseline drift: slow wobble
    x = np.linspace(0, duration_sec, signal.size)
    drift = 0.02 * np.sin(2 * np.pi * x / (duration_sec * 0.7))
    signal += drift

    # Color mapping based on valence & theme
    # valence in [0,1]: low = sad/cold, high = happy/warm
    if color_theme == "auto":
        # Interpolate between a cool blue and a warm pink/orange
        cold = np.array([74 / 255, 144 / 255, 226 / 255])  # blue
        warm = np.array([255 / 255, 99 / 255, 132 / 255])  # pink-ish
        c = (1 - valence_influence * valence) * cold + (valence_influence * valence) * warm
        line_color = tuple(c.tolist())
    elif color_theme == "warm":
        line_color = (0.98, 0.4, 0.3)
    elif color_theme == "cool":
        line_color = (0.1, 0.5, 0.9)
    elif color_theme == "neon":
        line_color = (0.0, 1.0, 0.8)
    else:  # mono
        line_color = (0.1, 0.1, 0.1)

    # Background color
    if background_style == "clean":
        bg_color = (1.0, 1.0, 1.0)
        grid_color = (0.92, 0.92, 0.96)
    elif background_style == "soft":
        bg_color = (0.97, 0.98, 1.0)
        grid_color = (0.9, 0.92, 0.96)
    elif background_style == "noise":
        bg_color = (0.99, 0.99, 0.99)
        grid_color = (0.9, 0.9, 0.9)
    else:
        bg_color = (1.0, 1.0, 1.0)
        grid_color = (0.9, 0.9, 0.95)

    fig = plt.figure(figsize=(10, 3), dpi=dpi)
    ax = fig.add_subplot(111)
    fig.patch.set_facecolor(bg_color)
    ax.set_facecolor(bg_color)

    # Optional subtle grid
    ax.grid(True, which="both", axis="both", color=grid_color, linewidth=0.6, alpha=0.8)

    # Plot main line
    ax.plot(x, signal, color=line_color, linewidth=line_width, solid_joinstyle="round", solid_capstyle="round")

    # Neon glow effect: multiple, wide, translucent strokes
    if glow_strength > 0:
        for i in range(1, 4):
            alpha = glow_strength * (0.25 / i)
            lw = line_width + 3 * i
            ax.plot(
                x,
                signal,
                color=line_color,
                linewidth=lw,
                alpha=alpha,
            )

    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)

    plt.tight_layout(pad=0.3)

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight", pad_inches=0.1)
    buf.seek(0)
    png_bytes = buf.getvalue()
    buf.close()
    return fig, png_bytes
