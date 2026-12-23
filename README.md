# YouTube Playlist Downloader

Downloads all videos (or audio) from a public YouTube playlist into a folder you choose, using `yt-dlp`.

## Setup

```powershell
pip install -r requirements.txt
```

*(Optional)* Install `ffmpeg` (e.g., `winget install Gyan.FFmpeg`) if you want:
- Video merged at 1080p/4K MP4
- Audio converted to `.mp3`

Without `ffmpeg`, the tool still works and downloads the best single-file MP4 (usually up to 720p) or `.m4a` audio.

## Usage

### Interactive Mode
Double-click `run.bat` or run:

```powershell
python downloader.py
```

Follow the prompts for the playlist URL, destination folder, and mode/quality.

### Command-Line Mode

```powershell
# Download video (best quality)
python downloader.py --url "https://www.youtube.com/playlist?list=..." --output "C:\Users\You\Videos\MyPlaylist"

# Download video capped at 720p
python downloader.py --url "https://www.youtube.com/playlist?list=..." -o "D:\Playlists" --quality 720p

# Download audio only
python downloader.py --url "https://www.youtube.com/playlist?list=..." -o "D:\Music" --audio
```

## Features
- Automatically skips unavailable/private videos and continues downloading the rest.
- Tracks downloaded videos in `.download_archive.txt` inside the destination folder, so re-running skips videos you already have.
- Uses Windows-safe filenames numbered by playlist index (`001 - Title.mp4`).
