"""Getting camera poses for held-out test views.

Test images are not in the training reconstruction, so their poses must come from
somewhere: e.g. register them into the trained model afterwards (localization), or
reconstruct with all frames and drop test images only from splat training.
TODO: pick one and document it in the report; it affects comparability with Meza et al.
"""
