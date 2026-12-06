#!/usr/bin/env python3
"""Join the animated clips with their read-aloud audio into one preview video.

Each clip (a page, or a part like 07a) is trimmed to its audio length from audio/pages.json, so
cuts land on the page breaks. Stops at the first page or part that has no clip yet.

    python build_preview.py              # every page that has clips -> preview/pages-01-NN.mp4
    python build_preview.py --last 05    # only up to page 05
"""
import argparse
import json
import subprocess
from pathlib import Path

import imageio_ffmpeg

BOOK = Path(__file__).parent


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--last", help="last page to include (e.g. 07)")
    args = ap.parse_args()

    segments = []                               # (clip, audio, seconds, page)
    for page in json.loads((BOOK / "audio" / "pages.json").read_text())["pages"]:
        if args.last and page["page"] > args.last.zfill(2):
            break
        entries = page.get("parts") or [{**page, "id": page["page"]}]
        clips = [BOOK / "clips" / f"page-{e['id']}.mp4" for e in entries]
        if not all(c.exists() for c in clips):
            break
        segments += [(c, BOOK / e["audio"], e["audio_seconds"], page["page"])
                     for c, e in zip(clips, entries)]
    if not segments:
        raise SystemExit("No clips yet.")

    inputs, filters, concat = [], "", ""
    for i, (clip, audio, seconds, _) in enumerate(segments):
        inputs += ["-i", str(clip), "-i", str(audio)]
        # tpad holds the last frame if a clip is a touch shorter than its audio
        filters += (f"[{2 * i}:v]tpad=stop_mode=clone:stop_duration=1,trim=0:{seconds},"
                    f"setpts=PTS-STARTPTS[v{i}];")
        concat += f"[v{i}][{2 * i + 1}:a]"
    filters += f"{concat}concat=n={len(segments)}:v=1:a=1[v][a]"

    out = BOOK / "preview" / f"pages-01-{segments[-1][3]}.mp4"
    out.parent.mkdir(exist_ok=True)
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", *inputs,
                    "-filter_complex", filters, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", str(out)], check=True)
    total = sum(seg[2] for seg in segments)
    print(f"{out.relative_to(BOOK)}  ({len(segments)} clips, {total:.1f}s)")


if __name__ == "__main__":
    main()
