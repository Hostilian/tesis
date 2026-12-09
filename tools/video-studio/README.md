# Ventura Video Studio (local prototype)

Source-controlled, editable local video production; does not change the static website runtime. Media, models, renders and transcripts are ignored by Git.

## Install / Windows
Use Python 3.12, Node.js, FFmpeg and ffprobe on PATH. From this directory:
```powershell
npm.cmd install
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
npm.cmd run studio
```

## Workflow
1. Use your own footage or material with explicit permission. For authorized URLs only, the local environment offers `python -m yt_dlp URL`; never bypass restrictions or publish downloaded material without rights.
2. Run `.\.venv\Scripts\python.exe prepare.py path/to/clip.mp4 --title "YOUR TITLE" --matte` (omit matte for faster processing). First transcription downloads the selected Whisper model; CPU int8 is the default. Alpha PNG sequences can use substantial disk space. Existing local project files are protected unless --overwrite is explicitly selected. Back up the project and source files before replacing them.
3. Review `project.json`: transcript, word timestamps and shot notes. Review the extractive summary in storyboard.md first, choose hook and shot sequence; edit titles, captions, zoom, screenshot, and wall entries (paths relative to public/; put actual media under ignored public/media/). Available shot types: talk, slider, timeline, wall. The timeline is labeled a mockup unless a real screenshot is provided. The summary is extractive, not a fully AI-written editorial summary.
4. Preview in Studio, or render with `npm.cmd run render`. For a prop-aware preview: `npx.cmd remotion studio src/index.jsx --props=project.json`. Demo: `npm.cmd run demo`. Square and landscape compositions are available; reframe footage for those layouts before export. The source remains editable, not a fully featured drag-and-drop NLE.
5. Check lip sync, captions, masks, shot timing, crop and color grade. Remotion licensing may apply depending on usage; check its current terms before commercial rollout.

Sources: [Remotion](https://www.remotion.dev/docs), [faster-whisper](https://github.com/SYSTRAN/faster-whisper), [MediaPipe](https://developers.google.com/edge/mediapipe/solutions/vision/image_segmenter), [FFmpeg filters](https://ffmpeg.org/ffmpeg-filters.html), [yt-dlp](https://github.com/yt-dlp/yt-dlp).
