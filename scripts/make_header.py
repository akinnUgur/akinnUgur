"""One-off: hide "hello, I'm ugur" in the spectrum of a sound, then draw its spectrogram.

Run once by hand; writes assets/hello.wav and assets/header.png (both committed).
Each column of the rendered text becomes a short frame of sound, each lit row a sine partial,
so the name appears when you look at the frequencies instead of listening to them.
"""

from __future__ import annotations

import wave
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

TEXT = "hello, I'm ugur ♪"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SR = 22050
FRAME = 0.016                 # seconds of sound per pixel column
F_LO, F_HI = 2500.0, 3700.0   # frequency band the text occupies
ROWS = 40
ROOT = Path(__file__).resolve().parent.parent
COLORS = ["#0d1117", "#3b2a63", "#a371f7", "#f778ba", "#39d0d8", "#e6fbff"]


def text_bitmap() -> np.ndarray:
    font = ImageFont.truetype(FONT, 60)
    l, t, r, b = font.getbbox(TEXT)
    img = Image.new("L", (r - l + 24, b - t + 16), 0)
    ImageDraw.Draw(img).text((12 - l, 8 - t), TEXT, font=font, fill=255)
    img = img.resize((int(img.width * ROWS / img.height), ROWS), Image.LANCZOS)
    return np.asarray(img, dtype=float) / 255.0   # rows x cols, row 0 = top


def synthesize(bitmap: np.ndarray) -> np.ndarray:
    rows, cols = bitmap.shape
    n = int(cols * FRAME * SR)
    t = np.arange(n) / SR
    col_pos = np.linspace(0, cols - 1, n)
    freqs = np.linspace(F_HI, F_LO, rows)          # top row = highest frequency
    rng = np.random.default_rng(1201)
    out = np.zeros(n)
    for r in range(rows):
        if bitmap[r].max() < 0.05:
            continue
        env = np.interp(col_pos, np.arange(cols), bitmap[r])
        out += env * np.sin(2 * np.pi * freqs[r] * t + rng.uniform(0, 2 * np.pi))
    pad = np.zeros(int(1.1 * SR))
    out = np.concatenate([pad, out, pad])
    out = out / np.abs(out).max() + 0.0012 * rng.standard_normal(len(out))   # faint noise floor
    fade = int(0.02 * SR)
    out[:fade] *= np.linspace(0, 1, fade)
    out[-fade:] *= np.linspace(1, 0, fade)
    return 0.85 * out / np.abs(out).max()


def write_wav(x: np.ndarray, path: Path) -> None:
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def plot_spectrogram(x: np.ndarray, path: Path) -> None:
    cmap = LinearSegmentedColormap.from_list("vv", COLORS)
    muted = "#8b949e"
    fig = plt.figure(figsize=(12, 3.2), dpi=100, facecolor=COLORS[0])
    ax = fig.add_axes([0.055, 0.13, 0.93, 0.8])
    ax.specgram(x, NFFT=512, Fs=SR, noverlap=480, cmap=cmap, vmin=-118, vmax=-8)
    ax.set_ylim(300, 6200)
    ax.set_facecolor(COLORS[0])
    for side in ax.spines.values():
        side.set_color("#30363d")
    ax.tick_params(colors=muted, labelsize=9, length=3)
    ax.set_yticks([1000, 2000, 3000, 4000, 5000], ["1k", "2k", "3k", "4k", "5k"], family="monospace")
    ax.set_xticks(range(0, int(len(x) / SR) + 1), [f"{s}s" for s in range(0, int(len(x) / SR) + 1)],
                  family="monospace")
    ax.set_ylabel("Hz", color=muted, fontsize=9, family="monospace")
    fig.text(0.985, 0.955, "spectrogram of hello.wav", color=muted, fontsize=9, ha="right",
             family="monospace")
    fig.savefig(path, facecolor=COLORS[0])
    plt.close(fig)


def main() -> None:
    assets = ROOT / "assets"
    assets.mkdir(exist_ok=True)
    x = synthesize(text_bitmap())
    write_wav(x, assets / "hello.wav")
    plot_spectrogram(x, assets / "header.png")
    print(f"{len(x) / SR:.1f} s of sound")


if __name__ == "__main__":
    main()
