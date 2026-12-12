"""Train 3DGS with the gsplat library (primary trainer).

Likely approach: adapt gsplat's examples/simple_trainer.py, pointing it at our COLMAP
sparse model and train list, and rendering the held-out test poses for evaluation.
"""

import subprocess
import sys
from pathlib import Path

EXAMPLES = Path(__file__).parent / "gsplat_examples"

def train_gsplat(
    image_dir: Path, out_dir: Path, cfg: dict, train_file: Path, test_file: Path
) -> Path:
    """Train and return the path to the saved splat (.ply / checkpoint)."""

    # TODO 1: data_dir = out_dir / "gsplat_data"; put the combined model at data_dir/sparse/0
    #         (copy or symlink sparse_dir)
    out_dir = Path(out_dir)
    result_dir = out_dir / "splat"
    data_dir = out_dir / "gsplat_data"
    data_dir.mkdir(parents=True, exist_ok=True)
    assert (data_dir / "sparse" / "0").exists(), "run add_test_poses into data_dir/sparse/0 first"
    # TODO 2: symlink data_dir/images and data_dir/images_4 to the scene's raw folders
    #         (image_dir and its sibling), and data_dir/images_4_png to a shared per-scene
    #         folder that you create first
    # One cache per scene, named after the frame folder: garden → garden/images_4_png (unchanged),
    # phone_easy → data/frames/phone_easy_4_png. A shared name would mix scenes, since gsplat
    # skips PNGs that already exist by filename and every phone scene has frame_00001.jpg, ...
    shared_png = image_dir.parent / f"{image_dir.name}_{cfg['data_factor']}_png"
    shared_png.mkdir(exist_ok=True)

    links = {
        "images": image_dir,
        f"images_{cfg['data_factor']}": image_dir,
        f"images_{cfg['data_factor']}_png": shared_png,
    }
    for name, target in links.items():
        link = data_dir / name
        if not link.is_symlink():                      # rerun-safe
            link.symlink_to(target.resolve(), target_is_directory=True)
    # TODO 3: build the command list, following basic.sh
    #         ([sys.executable, "simple_trainer.py", "default", ...])
    #         with absolute paths, max_steps from cfg["iterations"], --disable_viewer
    cmd = [
        sys.executable, "simple_trainer.py", "default",
        "--disable-viewer",
        "--data-dir", str(data_dir.resolve()),
        "--data-factor", str(cfg["data_factor"]),
        "--result-dir", str(result_dir.resolve()),
        "--train-list", str(train_file.resolve()),
        "--test-list", str(test_file.resolve()),
        "--max-steps", str(cfg["iterations"]),
        "--eval-steps", str(cfg["iterations"]),
        "--save-steps", str(cfg["iterations"]),   # final checkpoint only (disk space)
        "--lpips-net", str(cfg["eval"]["lpips_net"]),
    ]
    # TODO 4: subprocess.run(..., cwd=EXAMPLES, check=True)
    subprocess.run(cmd, cwd=EXAMPLES, check=True)

    # TODO 5: return the final checkpoint path under out_dir / "ckpts"
    ckpt = result_dir / "ckpts" / f"ckpt_{cfg['iterations'] - 1}_rank0.pt"
    assert ckpt.exists(), f"training finished but no checkpoint at {ckpt}"
    return ckpt