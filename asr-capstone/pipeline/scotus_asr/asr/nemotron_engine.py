"""NVIDIA Nemotron 3.5 Transcribe (34B, October 2026), as the pipeline sees it.

The model is far too big for the laptop (67.5 GB of weights at full precision), so
it runs on a rented RunPod card, driven by `scotus_asr.remote`. That writes the same
`asr/<docket>.<engine>.json` files every engine writes. This class exists so the
rest of the pipeline - the score stage, `config_used.yaml`, the engine list - can
name the engine like any other. It never transcribes.

    python -m scotus_asr.remote run --run <run folder>      transcribe (RunPod)
    python -m scotus_asr.cli score --config config/nemotron.yaml ...   score (laptop)

The name is the settings file's `model`, and must match what `remote.runner.
engine_name` writes: precision and prompt are part of it (`...-FP8`, `...-clean`),
because each is a different experiment.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from ..config import AsrSettings
from .base import AsrResult, ProgressCallback


class NemotronEngine:
    """Names Nemotron's transcript files. Transcribing happens on RunPod."""

    def __init__(self, settings: AsrSettings, partial_path: Path | None = None) -> None:
        self.settings = settings

    @property
    def name(self) -> str:
        return self.settings.model or "Nemotron-3.5-Transcribe-30B-A4B"

    def settings_used(self) -> dict[str, Any]:
        """The full settings are on each result; see remote-settings.json in the run.

        No piece length here. This used to say 280 s with 8 s shared, whatever the run
        really used, and the 3,300 s runs were read as 280 s runs by the skip search until
        11 November 2026 (tools/piece_map.py). The true lengths are in each result's own
        settings and, for a fallback run, in its fallback.csv.
        """
        return {"model": "nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B",
                "runs_on": "RunPod, via scotus_asr.remote",
                "piece_length": "see each result's settings and the run's fallback.csv"}

    def transcribe(self, audio_path: Path, docket: str,
                   on_progress: ProgressCallback | None = None,
                   partial_path: Path | None = None) -> AsrResult:
        raise RuntimeError(
            "Nemotron runs on a rented RunPod card, not here: "
            "python -m scotus_asr.remote run --run <run folder>. "
            "The score stage only needs the files that writes.")
