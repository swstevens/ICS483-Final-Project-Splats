"""Command-line entry point: ``uv run splatbench --help``."""

import typer

app = typer.Typer(no_args_is_help=True, help="SfM front end comparison for Gaussian Splatting.")


@app.command()
def extract(scene: str, fps: float = 2.0, max_side: int = 1600) -> None:
    """Extract frames from a raw capture into data/frames/<scene>."""
    raise NotImplementedError


@app.command()
def split(scene: str, test_every: int = 8) -> None:
    """Write the held-out test list and the 100/50/10% training subsets."""
    raise NotImplementedError


@app.command()
def sfm(scene: str, frontend: str = "sift", fraction: float = 1.0) -> None:
    """Run an SfM front end (sift | superpoint_lightglue) on a training subset."""
    raise NotImplementedError


@app.command()
def train(
    scene: str, frontend: str = "sift", fraction: float = 1.0, trainer: str = "gsplat"
) -> None:
    """Train a Gaussian splat (gsplat | splatfacto) from an SfM reconstruction."""
    raise NotImplementedError


@app.command()
def evaluate(scene: str, frontend: str = "sift", fraction: float = 1.0) -> None:
    """Compute SfM metrics and PSNR/SSIM/LPIPS on held-out views."""
    raise NotImplementedError


if __name__ == "__main__":
    app()
