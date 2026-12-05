from __future__ import annotations
from abc import ABC, abstractmethod
import math
import numpy as np
from .types import PoseFrameResult, PoseLandmark, PoseModelMetadata

REQUIRED_ANATOMICAL_LANDMARKS = frozenset(
    {"left_shoulder", "right_shoulder", "left_hip", "right_hip"}
)


def usable_landmarks(
    landmarks: dict[str, PoseLandmark], minimum_count: int = 8
) -> bool:
    """Accept only finite, normalized poses with a bilateral torso anchor."""
    if len(landmarks) < minimum_count or not REQUIRED_ANATOMICAL_LANDMARKS.issubset(landmarks):
        return False
    return all(
        math.isfinite(point.x)
        and math.isfinite(point.y)
        and math.isfinite(point.z)
        and 0.0 <= point.x <= 1.0
        and 0.0 <= point.y <= 1.0
        and point.confidence >= 0.0
        for point in landmarks.values()
    )


class PoseEstimator(ABC):
    @property
    @abstractmethod
    def metadata(self) -> PoseModelMetadata: ...

    @abstractmethod
    def estimate(
        self, frame_bgr: np.ndarray, frame_index: int, timestamp_s: float
    ) -> list[PoseFrameResult]: ...
