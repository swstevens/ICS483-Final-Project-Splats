"""Frame extraction from casual phone captures.

Uses the ffmpeg CLI: fps filter (uniform temporal sampling) and scale filter
(-2 keeps aspect ratio with an even dimension). Docs: https://ffmpeg.org/ffmpeg-filters.html#fps
and https://ffmpeg.org/ffmpeg-filters.html#scale
"""

import subprocess
from pathlib import Path


def extract_frames(video: Path, out_dir: Path, fps: float = 2.0, max_side: int = 0) -> list[Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("frame_*.jpg"):      # re-extracting must not mix in old frames
        old.unlink()
    vf = f"fps={fps}"
    if max_side:
        vf += f",scale='if(gt(iw,ih),{max_side},-2)':'if(gt(iw,ih),-2,{max_side})'"
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(video),
           "-vf", vf, "-q:v", "2", str(out_dir / "frame_%05d.jpg")]
    subprocess.run(cmd, check=True)
    return sorted(out_dir.glob("frame_*.jpg"))
