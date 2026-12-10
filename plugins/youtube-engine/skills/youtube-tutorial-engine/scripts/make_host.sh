#!/bin/zsh
# H3 takes → 30 fps with a light camera texture (assets/host/cam_<id>.mp4) → person matte → cutout with alpha (assets/host/cut_<id>.webm),
# so graphics can sit BEHIND the host. Also saves the first frame of the first take (still_<id>.png) for the trailer dissolve.
# usage: make_host.sh <project dir> [beat ids…]        default ids: every host/h3_*.mp4
# macOS only for the matte (Apple Vision). About 8 minutes per 10 s take. Without the cutout the build still works: graphics then sit beside the host only.
set -e
H="${0:A:h}"; P="${1:A}"; shift || true
[[ -f "$P/episode.json" ]] || { echo "usage: make_host.sh <project dir> [beat ids…]"; exit 1; }
OUT="$P/assets/host"; SCRATCH="${TMPDIR:-/tmp}/yt-engine-matte/${P:t}"; mkdir -p "$OUT" "$SCRATCH"
ids=("$@")
if [[ ${#ids} -eq 0 ]]; then for f in "$P"/host/h3_*.mp4(N); do n="${f:t:r}"; ids+=("${n#h3_}"); done; fi
[[ ${#ids} -eq 0 ]] && { echo "no takes in $P/host (save them as host/h3_<beat id>.mp4)"; exit 1; }
cd "$OUT"
for b in $ids; do
  if [[ ! -f cam_$b.mp4 ]]; then
    nice -n 10 ffmpeg -v error -y -i "$P/host/h3_$b.mp4" -an -vf "fps=30,scale=1920:1080:flags=lanczos" -c:v libx264 -crf 10 -preset fast "$SCRATCH/f30_$b.mp4"
    zsh "$H/tools/texture.sh" "$SCRATCH/f30_$b.mp4" cam_$b.mp4
  fi
  [[ -f still_$b.png ]] || ffmpeg -v error -y -i cam_$b.mp4 -frames:v 1 still_$b.png
  [[ -f cut_$b.webm ]] && { echo "$b: already done"; continue; }
  if ! command -v swift >/dev/null; then echo "$b: swift not found, skipping the cutout (graphics will not go behind the host)"; continue; fi
  d="$SCRATCH/matte_$b"
  if [[ ! -f $d/m_1.png ]]; then rm -rf $d; mkdir -p $d
    len=$(ffprobe -v error -show_entries format=duration -of csv=p=0 cam_$b.mp4)
    nice -n 10 swift "$H/tools/personmatte.swift" cam_$b.mp4 0 $len $d 1920 1080 30 0.22
  fi
  [[ -f $d/m_0.png ]] || cp $d/m_1.png $d/m_0.png
  nice -n 10 ffmpeg -v error -y -i cam_$b.mp4 -start_number 0 -framerate 30 -i $d/m_%d.png -filter_complex "[1:v]alphaextract,format=gray[m];[0:v][m]alphamerge,format=yuva420p[o]" -map "[o]" -an -shortest -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 24 -row-mt 1 -auto-alt-ref 0 cut_$b.webm
  echo "$b: done ($(ls $d | wc -l | tr -d ' ') matte frames)"
done
echo "The matte frames in $SCRATCH can be deleted once the cutouts look right."
