"""Stage interfaces for the CloneR pipeline.

Each stage is a small protocol so that components can be swapped freely.
Only placeholder implementations are included in this repository.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

DISCLOSURE_LABEL = "AI AVATAR"


def is_disclosed(frames: list[Frame]) -> bool:
    """True when there is output and every frame carries the disclosure label."""
    return bool(frames) and all(DISCLOSURE_LABEL in f.labels for f in frames)


@dataclass(frozen=True)
class EnrolmentCapture:
    """Raw material captured during enrolment."""

    person_id: str
    face_frames: list[bytes]
    voice_sample: bytes
    consent_given: bool
    enrolled_by: str  # who completed the enrolment

    def __post_init__(self) -> None:
        if not self.person_id.strip():
            raise ConsentError("Enrolment needs a person identifier.")


@dataclass(frozen=True)
class TwinProfile:
    """An approved digital twin. Only a ConsentGate can create one."""

    person_id: str
    face_embedding: tuple[float, ...]
    voice_embedding: tuple[float, ...]


@dataclass
class Frame:
    """A single video frame plus any overlay labels drawn on it."""

    index: int
    pixels: bytes
    labels: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class AudioClip:
    samples: bytes
    sample_rate: int
    duration_s: float


class ConsentError(Exception):
    """Raised when enrolment does not meet the consent requirements."""


class DisclosureError(Exception):
    """Raised when output would leave the pipeline without the disclosure label."""


class ConsentGate(Protocol):
    def approve(self, capture: EnrolmentCapture) -> TwinProfile: ...


class VoiceSynth(Protocol):
    def speak(self, text: str, profile: TwinProfile) -> AudioClip: ...


class FaceAnimator(Protocol):
    def animate(self, audio: AudioClip, profile: TwinProfile) -> list[Frame]: ...


class DisclosureOverlay(Protocol):
    def apply(self, frames: list[Frame]) -> list[Frame]: ...


class OutputSink(Protocol):
    def send(self, frames: list[Frame], audio: AudioClip) -> None: ...


class Brain(Protocol):
    def reply(self, heard: str) -> str: ...
