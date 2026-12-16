#!/bin/sh
# Motion Studio: get any of the 9 tools ready in a Linux workspace (cloud session or WSL).
#   sh setup.sh shotcraft pixelfx opuscar librosa manim blender blenderskills earshot r3f ffmpeg7   (any subset, or: all)
# Libraries are cloned into $MOTION_HOME (default ~/motion-studio-libs). Prints KEY=path lines at the end.
# Safe to run again: it updates clones and skips what is already installed.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
SKILL=$(dirname "$HERE")
MOTION_HOME=${MOTION_HOME:-$HOME/motion-studio-libs}
BIN=$HOME/.local/motion-bin
mkdir -p "$MOTION_HOME" "$BIN"
SUDO=""; [ "$(id -u)" != 0 ] && command -v sudo >/dev/null && SUDO="sudo -n"
PIP="python3 -m pip install -q"
python3 -m pip install --help 2>/dev/null | grep -q break-system-packages && PIP="$PIP --break-system-packages"
OUT=""

clone() { # repo dir
  if [ -d "$2/.git" ]; then git -C "$2" pull -q --ff-only 2>/dev/null || echo "! could not update $2, using local copy"
  else git clone -q --depth 1 "https://github.com/$1.git" "$2"; fi
}
apt_get() { command -v apt-get >/dev/null && $SUDO apt-get install -y -q --no-install-recommends "$@" >/dev/null 2>&1; }

ffmpeg7() {
  v=$(ffmpeg -version 2>/dev/null | sed -n '1s/^ffmpeg version n\{0,1\}\([0-9][0-9]*\)\..*/\1/p')
  if [ -n "$v" ] && [ "$v" -ge 7 ]; then echo "ffmpeg $v ok"; return; fi
  # static ffmpeg 7 ships inside the imageio-ffmpeg wheel; works where GitHub release downloads are blocked
  $PIP imageio-ffmpeg >/dev/null 2>&1
  b=$(python3 -c "import imageio_ffmpeg,os,glob;print((glob.glob(os.path.join(os.path.dirname(imageio_ffmpeg.__file__),'binaries','ffmpeg-*'))+[''])[0])")
  [ -n "$b" ] && ln -sf "$b" "$BIN/ffmpeg" && echo "ffmpeg 7 -> $BIN/ffmpeg (put $BIN first on PATH for Lemo-Opuscar)"
  OUT="$OUT\nFFMPEG7=$BIN/ffmpeg"
}

for t in "$@"; do
  [ "$t" = all ] && set -- shotcraft pixelfx opuscar librosa manim blender blenderskills earshot r3f ffmpeg7 && break
done

for t in "$@"; do case "$t" in
  shotcraft)
    clone Vincentwei1021/video-shotcraft "$MOTION_HOME/video-shotcraft"
    (cd "$MOTION_HOME/video-shotcraft/template" && npm install --no-audit --no-fund --silent)
    OUT="$OUT\nSHOTCRAFT=$MOTION_HOME/video-shotcraft" ;;
  pixelfx)
    clone patch-gg/pixelfx "$MOTION_HOME/pixelfx"      # no install step: plain Node
    OUT="$OUT\nPIXELFX=$MOTION_HOME/pixelfx" ;;
  opuscar)
    ffmpeg7
    PATH="$BIN:$PATH" LEMO_OPUSCAR_HOME="$MOTION_HOME/lemo-opuscar" sh "$HERE/opuscar_setup.sh"
    PATH="$BIN:$PATH" LEMO_OPUSCAR_HOME="$MOTION_HOME/lemo-opuscar" sh "$HERE/opuscar_setup.sh" deps | tail -2
    OUT="$OUT\nOPUSCAR=$MOTION_HOME/lemo-opuscar" ;;
  librosa)
    python3 -c "import librosa" 2>/dev/null || $PIP librosa soundfile
    OUT="$OUT\nLIBROSA=ok" ;;
  manim)
    if ! python3 -c "import manim" 2>/dev/null; then
      apt_get libpango1.0-dev libcairo2-dev pkg-config || true
      $PIP manim
    fi
    fc-list :lang=ar | grep -qi "noto sans arabic" || apt_get fonts-noto-core || true   # Arabic text
    OUT="$OUT\nMANIM=ok" ;;
  blender)
    command -v blender >/dev/null || apt_get blender || echo "! install Blender yourself (blender.org); headless needs the blender binary"
    OUT="$OUT\nBLENDER=$(command -v blender || echo missing)" ;;
  blenderskills)
    clone arjun988/blender-skills "$MOTION_HOME/blender-skills"   # 94 skills; they run through Blender MCP
    OUT="$OUT\nBLENDER_SKILLS=$MOTION_HOME/blender-skills/.claude/skills" ;;
  earshot)
    # base install only: makes sounds, no models (the listen extra adds ~2 GB of models)
    V="$MOTION_HOME/earshot-venv"
    if [ ! -x "$V/bin/earshot" ]; then
      python3 -m venv "$V" 2>/dev/null || { apt_get python3-venv; python3 -m venv "$V"; }
      "$V/bin/python" -m pip install -q "earshot[mcp] @ git+https://github.com/Leonxlnx/earshot"
    fi
    ln -sf "$V/bin/earshot" "$BIN/earshot"
    OUT="$OUT\nEARSHOT=$BIN/earshot (put $BIN on PATH)" ;;
  r3f)
    python3 -c "import playwright" 2>/dev/null || $PIP playwright
    command -v google-chrome >/dev/null || command -v chromium >/dev/null || python3 -m playwright install chromium >/dev/null
    OUT="$OUT\nR3F_TEMPLATE=$SKILL/assets/r3f-rapier" ;;
  ffmpeg7) ffmpeg7 ;;
  *) echo "unknown tool: $t (shotcraft pixelfx opuscar librosa manim blender blenderskills earshot r3f ffmpeg7 all)"; exit 1 ;;
esac; done
printf "$OUT\n" | sed '/^$/d'
