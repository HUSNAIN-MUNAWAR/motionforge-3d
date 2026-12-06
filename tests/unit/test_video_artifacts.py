from pathlib import Path

import cv2
import pytest

from packages.pose_core import ColorMarkerPoseEstimator, PoseEstimator, process_video
from packages.pose_core.types import PoseFrameResult, PoseLandmark, PoseModelMetadata


class IncompletePoseEstimator(PoseEstimator):
    @property
    def metadata(self):
        return PoseModelMetadata("incomplete-test", "1", "test", (1, 1))

    def estimate(self, frame_bgr, frame_index, timestamp_s):
        landmarks = {
            name: PoseLandmark(name, 0.2 + index * 0.05, 0.2, confidence=0.9, visibility=0.9)
            for index, name in enumerate(
                (
                    "left_shoulder",
                    "right_shoulder",
                    "left_elbow",
                    "right_elbow",
                    "left_wrist",
                    "right_wrist",
                )
            )
        }
        return [PoseFrameResult(frame_index, timestamp_s, 1, landmarks, (0.1, 0.1, 0.6, 0.5), 0.9)]


def test_process_video_writes_real_annotated_video_and_trace(tmp_path: Path):
    result = process_video(
        Path("tests/fixtures/controlled_squat.mp4"),
        ColorMarkerPoseEstimator(),
        session_id="artifact-test",
        artifact_dir=tmp_path / "artifacts",
        sample_fps=8.0,
        annotated_output=tmp_path / "annotated.mp4",
        trace_output=tmp_path / "trace.csv",
    )

    annotated = tmp_path / "annotated.mp4"
    trace = tmp_path / "trace.csv"
    assert annotated.exists() and annotated.stat().st_size > 0
    assert trace.exists() and trace.read_text(encoding="utf-8").count("\n") > 1
    assert result["annotated_path"] == str(annotated)
    assert len(result["trace_rows"]) == result["quality"]["valid_pose_frames"]

    cap = cv2.VideoCapture(str(annotated))
    try:
        assert cap.isOpened()
        assert int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) == 96
    finally:
        cap.release()


def test_process_video_rejects_incomplete_anatomical_pose(tmp_path: Path):
    with pytest.raises(RuntimeError, match="No pose detected"):
        process_video(
            Path("tests/fixtures/controlled_squat.mp4"),
            IncompletePoseEstimator(),
            session_id="incomplete-test",
            artifact_dir=tmp_path / "artifacts",
            sample_fps=8.0,
        )
