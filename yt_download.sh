#!/bin/bash
 
# =============================================
#  YouTube Best Quality MP4 Downloader
#  Usage: ./yt_download.sh <URL> [output path]
# =============================================
 
URL="$1"
OUTPUT_DIR="${2:-.}"  # Default to current directory if not specified
 
# ── Argument Check ─────────────────────────
if [ -z "$URL" ]; then
  echo "Usage: $0 <YouTube URL> [output path]"
  echo "Example: $0 https://www.youtube.com/watch?v=XXXXX ~/Downloads"
  exit 1
fi
 
# ── Dependency Check ───────────────────────
for cmd in yt-dlp ffmpeg; do
  if ! command -v "$cmd" &>/dev/null; then
    echo "❌ '$cmd' is not installed."
    echo "   brew install $cmd"
    exit 1
  fi
done
 
# ── List Available Formats ─────────────────
echo ""
echo "📋 Available formats:"
echo "────────────────────────────────────────"
yt-dlp -F "$URL"
echo "────────────────────────────────────────"
 
# ── Show Best Available Format ─────────────
echo ""
echo "🔍 Detecting best quality format..."
 
BEST_INFO=$(yt-dlp -f "bestvideo[ext=mp4]+bestaudio[ext=m4a]" \
  --print "%(format_id)s | %(width)sx%(height)s | %(vcodec)s" \
  "$URL" 2>/dev/null | head -1)
 
echo "   Best format : $BEST_INFO"
 
# ── Download ───────────────────────────────
echo ""
echo "⬇️  Starting download..."
echo ""
 
yt-dlp \
  -f "bestvideo[ext=mp4]+bestaudio[ext=m4a]" \
  --merge-output-format mp4 \
  --no-playlist \
  --output "${OUTPUT_DIR}/%(title)s.%(ext)s" \
  --progress \
  "$URL"
 
# ── Result ─────────────────────────────────
if [ $? -eq 0 ]; then
  echo ""
  echo "✅ Download complete! → ${OUTPUT_DIR}"
else
  echo ""
  echo "❌ Download failed. Please check the URL or format."
  exit 1
fi