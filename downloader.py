"""YouTube Playlist Downloader using yt-dlp.

Supports both interactive prompts and CLI arguments.
Works with or without ffmpeg (merges best video+audio when ffmpeg is available).
"""

import argparse
import shutil
import sys
from pathlib import Path

try:
    import yt_dlp
except ImportError:
    print("Error: 'yt-dlp' is not installed. Run: pip install -r requirements.txt")
    sys.exit(1)


def has_ffmpeg() -> bool:
    return shutil.which("ffmpeg") is not None


def build_ydl_opts(
    output_dir: Path,
    audio_only: bool = False,
    quality: str = "best",
    use_archive: bool = True,
) -> dict:
    ffmpeg_available = has_ffmpeg()

    outtmpl = str(output_dir / "%(playlist_index)03d - %(title)s.%(ext)s")

    opts: dict = {
        "outtmpl": outtmpl,
        "ignoreerrors": True,  # Skip deleted/private videos and continue
        "noplaylist": False,
        "windowsfilenames": True,
        "retries": 3,
        "fragment_retries": 3,
        "concurrent_fragment_downloads": 4,
    }

    if use_archive:
        opts["download_archive"] = str(output_dir / ".download_archive.txt")

    if audio_only:
        if ffmpeg_available:
            opts["format"] = "bestaudio/best"
            opts["postprocessors"] = [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }
            ]
        else:
            print("Note: ffmpeg not found. Downloading best available audio format (no MP3 conversion).")
            opts["format"] = "bestaudio[ext=m4a]/bestaudio/best"
    else:
        if ffmpeg_available:
            if quality == "best":
                opts["format"] = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo+bestaudio/best"
            else:
                height = quality.rstrip("p")
                opts["format"] = (
                    f"bestvideo[height<={height}][ext=mp4]+bestaudio[ext=m4a]/"
                    f"bestvideo[height<={height}]+bestaudio/"
                    f"best[height<={height}]/best"
                )
            opts["merge_output_format"] = "mp4"
        else:
            print("Note: ffmpeg not found. Downloading single-file MP4 (usually up to 720p).")
            if quality == "best":
                opts["format"] = "best[ext=mp4]/best"
            else:
                height = quality.rstrip("p")
                opts["format"] = f"best[height<={height}][ext=mp4]/best[ext=mp4]/best"

    return opts


def download_playlist(
    url: str,
    output_dir: Path,
    audio_only: bool = False,
    quality: str = "best",
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    opts = build_ydl_opts(output_dir, audio_only=audio_only, quality=quality)

    print(f"\nSaving to: {output_dir.resolve()}")
    print(f"Mode: {'Audio only' if audio_only else f'Video ({quality})'}")
    print("Starting download...\n")

    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([url])

    print(f"\nDone! Files saved to: {output_dir.resolve()}")


def prompt_interactive() -> tuple[str, Path, bool, str]:
    print("=== YouTube Playlist Downloader ===\n")
    url = input("Paste the public YouTube playlist URL: ").strip()
    while not url:
        url = input("URL cannot be empty. Paste the playlist URL: ").strip()

    default_dir = Path.cwd() / "downloads"
    folder_input = input(f"Destination folder (press Enter for '{default_dir}'): ").strip().strip('"')
    output_dir = Path(folder_input).expanduser() if folder_input else default_dir

    mode_input = input("Download mode - [1] Video (default), [2] Audio only: ").strip()
    audio_only = mode_input == "2"

    quality = "best"
    if not audio_only:
        q_input = input("Max video quality (e.g. 1080p, 720p, or Enter for best): ").strip().lower()
        if q_input in {"360p", "480p", "720p", "1080p", "1440p", "2160p"}:
            quality = q_input

    return url, output_dir, audio_only, quality


def main() -> None:
    parser = argparse.ArgumentParser(description="Download all videos from a public YouTube playlist.")
    parser.add_argument("--url", help="Public YouTube playlist URL")
    parser.add_argument("--output", "-o", help="Destination folder path")
    parser.add_argument("--audio", action="store_true", help="Download audio only")
    parser.add_argument(
        "--quality",
        default="best",
        choices=["best", "2160p", "1440p", "1080p", "720p", "480p", "360p"],
        help="Max video quality (ignored with --audio)",
    )
    args = parser.parse_args()

    if args.url:
        output_dir = Path(args.output).expanduser() if args.output else Path.cwd() / "downloads"
        download_playlist(args.url, output_dir, audio_only=args.audio, quality=args.quality)
    else:
        url, output_dir, audio_only, quality = prompt_interactive()
        download_playlist(url, output_dir, audio_only=audio_only, quality=quality)


if __name__ == "__main__":
    main()
