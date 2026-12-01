"""PSNR / SSIM / LPIPS between rendered and held-out ground-truth views."""

import numpy as np


def psnr(pred: np.ndarray, gt: np.ndarray) -> float:
    raise NotImplementedError


def ssim(pred: np.ndarray, gt: np.ndarray) -> float:
    raise NotImplementedError


def lpips(pred: np.ndarray, gt: np.ndarray, net: str = "vgg") -> float:
    """Note: papers differ on alex vs. vgg; match Meza et al. when comparing numbers."""
    raise NotImplementedError
