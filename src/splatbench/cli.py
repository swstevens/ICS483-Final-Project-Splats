"""Command-line entry point: ``uv run splatbench --help``."""

import typer

app = typer.Typer(no_args_is_help=True, help="SfM front end comparison for Gaussian Splatting.")


def _run_inputs(scene: str, frontend: str, fraction: float):
    """Paths shared by sfm/train for one (scene, front end, fraction) run."""
    from splatbench.config import load_config
    from splatbench.paths import ROOT, SPLITS, run_dir

    scene_cfg = load_config(f"scenes/{scene}")
    image_dir = ROOT / scene_cfg["source"]
    train_file = SPLITS / scene / f"train_{round(fraction * 100):03d}.txt"
    test_file = SPLITS / scene / "test.txt"
    return scene_cfg, image_dir, train_file, test_file, run_dir(scene, frontend, fraction)


@app.command()
def extract(scene: str) -> None:
    """Extract frames from a raw capture into the scene's `source` folder."""
    from splatbench.config import load_config
    from splatbench.data.frames import extract_frames
    from splatbench.paths import ROOT

    scene_cfg = load_config(f"scenes/{scene}")
    ex = scene_cfg.get("extract", {})
    frames = extract_frames(ROOT / scene_cfg["video"], ROOT / scene_cfg["source"],
                            fps=ex.get("fps", 2.0), max_side=ex.get("max_side", 0))
    print(f"{len(frames)} frames -> {scene_cfg['source']}")


@app.command()
def split(scene: str) -> None:
    """Write the held-out test list and the 100/50/10% training subsets."""
    from splatbench.config import load_config
    from splatbench.data.splits import write_splits
    from splatbench.paths import ROOT, SPLITS

    scene_cfg = load_config(f"scenes/{scene}")
    ablation = load_config("ablation")
    write_splits(ROOT / scene_cfg["source"], SPLITS / scene,
                 ablation["test_every"], ablation["fractions"])

@app.command()
def sfm(scene: str, frontend: str = "sift", fraction: float = 1.0) -> None:
    """Run an SfM front end (sift | superpoint_lightglue) on a training subset."""
    import json
    from dataclasses import asdict

    from splatbench.config import load_config
    from splatbench.eval.test_poses import add_test_poses
    from splatbench.paths import ROOT
    from splatbench.sfm.registry import get_frontend


    scene_cfg, image_dir, train_file, test_file, out = _run_inputs(scene, frontend, fraction)
    fe = get_frontend(frontend, load_config(f"frontends/{frontend}"))
    res = fe.run(image_dir, train_file.read_text().split(), out / "sfm")

    ref_dir = ROOT / scene_cfg["reference"]          # garden: the dataset's own model
    align = add_test_poses(res.sparse_dir, ref_dir, test_file.read_text().split(),
                           out / "gsplat_data" / "sparse" / "0")

    stats = {**asdict(res), **align}
    (out / "sfm" / "sfm_result.json").write_text(json.dumps(stats, indent=2, default=str))
    print(stats)
    


@app.command()
def train(
    scene: str, frontend: str = "sift", fraction: float = 1.0, trainer: str = "gsplat",
    iterations: int = 0,
) -> None:
    """Train a Gaussian splat (gsplat | splatfacto) from an SfM reconstruction."""
    from splatbench.config import load_config
    from splatbench.splat.gsplat_trainer import train_gsplat

    if trainer != "gsplat":
        raise NotImplementedError(f"trainer {trainer!r} not set up")
    _, image_dir, train_file, test_file, out = _run_inputs(scene, frontend, fraction)
    cfg = load_config("splat")
    if iterations:
        cfg["iterations"] = iterations
    print(train_gsplat(image_dir=image_dir, out_dir=out, cfg=cfg,
                       train_file=train_file, test_file=test_file))


@app.command()
def evaluate(scene: str, frontend: str = "sift", fraction: float = 1.0) -> None:
    """Collect SfM stats and gsplat's test-view metrics into eval/metrics.json."""
    import json

    _, _, _, _, out = _run_inputs(scene, frontend, fraction)

    sfm_stats = json.loads((out / "sfm" / "sfm_result.json").read_text())

    val_files = sorted((out / "splat" / "stats").glob("val_step*.json"))
    if not val_files:
        raise FileNotFoundError(f"no val_step*.json in {out / 'splat' / 'stats'}; run train first")
    final = val_files[-1]                      # highest step: names are zero-padded, so sort works
    img_stats = json.loads(final.read_text())

    metrics = {
        "scene": scene,
        "frontend": frontend,
        "fraction": fraction,
        "eval_step": int(final.stem.removeprefix("val_step")) + 1,   # val_step0999 → 1000
        **sfm_stats,
        **img_stats,
        "registered_frac": sfm_stats["num_registered"] / sfm_stats["num_input_images"],
    }

    eval_dir = out / "eval"
    eval_dir.mkdir(parents=True, exist_ok=True)
    (eval_dir / "metrics.json").write_text(json.dumps(metrics, indent=2, default=str))
    print(metrics)


@app.command()
def reference(scene: str, max_err_frac: float = 0.05) -> None:
    """Pose reference for a capture: SfM on ALL frames with both front ends, then check agreement."""
    import json

    import numpy as np
    import pycolmap

    from splatbench.config import load_config
    from splatbench.paths import OUTPUTS, ROOT, SPLITS
    from splatbench.sfm.registry import get_frontend

    image_dir = ROOT / load_config(f"scenes/{scene}")["source"]
    names = sorted(set((SPLITS / scene / "train_100.txt").read_text().split())
                   | set((SPLITS / scene / "test.txt").read_text().split()))
    ref_root = OUTPUTS / scene / "reference"

    recs = {}
    for fe in ("sift", "superpoint_lightglue"):
        res = get_frontend(fe, load_config(f"frontends/{fe}")).run(image_dir, names, ref_root / fe)
        recs[fe] = pycolmap.Reconstruction(res.sparse_dir)

    a, b = recs["superpoint_lightglue"], recs["sift"]           # align learned → SIFT
    centers = np.array([im.projection_center() for im in b.images.values()])
    extent = float(np.median(np.linalg.norm(centers - centers.mean(0), axis=1)))
    sim = pycolmap.align_reconstructions_via_proj_centers(a, b, max_proj_center_error=max_err_frac * extent)
    if sim is None:
        raise RuntimeError("the two reference models could not be aligned")
    a.transform(sim)
    b_by_name = {im.name: im for im in b.images.values()}
    err = np.array([np.linalg.norm(im.projection_center() - b_by_name[im.name].projection_center())
                    for im in a.images.values() if im.name in b_by_name]) / extent

    stats = {"num_frames": len(names),
             "sift_registered": b.num_reg_images(), "learned_registered": a.num_reg_images(),
             "agree_median": float(np.median(err)), "agree_max": float(err.max()),
             "agree_frac_within_5pct": float((err < 0.05).mean())}
    (ref_root / "agreement.json").write_text(json.dumps(stats, indent=2))
    print(stats)

if __name__ == "__main__":
    app()
