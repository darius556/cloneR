"""Placeholder stage implementations.

These stand in for real voice and face models so the pipeline can run
anywhere without GPUs or model downloads. They show the contract each
stage must meet, not how the production system meets it.
"""

from __future__ import annotations

import hashlib

from .interfaces import (
    DISCLOSURE_LABEL,
    AudioClip,
    ConsentError,
    EnrolmentCapture,
    Frame,
    TwinProfile,
    is_disclosed,
)


def _embed(*chunks: bytes, size: int = 8) -> tuple[float, ...]:
    h = hashlib.sha256()
    for chunk in chunks:
        h.update(chunk)
    digest = h.digest()
    return tuple(b / 255 for b in digest[:size])


class BasicConsentGate:
    """Rejects enrolment unless the person consented and enrolled themselves."""

    def approve(self, capture: EnrolmentCapture) -> TwinProfile:
        if not capture.consent_given:
            raise ConsentError("Explicit consent is required to create a twin.")
        if capture.enrolled_by != capture.person_id:
            raise ConsentError("A twin can only be created by the person it represents.")
        if not capture.face_frames or not capture.voice_sample:
            raise ConsentError("Enrolment needs both a face scan and a voice sample.")
        return TwinProfile(
            person_id=capture.person_id,
            face_embedding=_embed(*capture.face_frames),
            voice_embedding=_embed(capture.voice_sample),
        )


class PlaceholderVoice:
    """Pretends to synthesise speech: about 150 words per minute of silence."""

    sample_rate = 16_000

    def speak(self, text: str, profile: TwinProfile) -> AudioClip:
        duration = max(0.5, len(text.split()) / 2.5)
        # No real audio is generated; only the duration matters downstream.
        return AudioClip(samples=b"", sample_rate=self.sample_rate, duration_s=duration)


class PlaceholderFace:
    """Pretends to animate a face: one blank frame per video frame of audio."""

    fps = 25

    def animate(self, audio: AudioClip, profile: TwinProfile) -> list[Frame]:
        count = max(1, round(audio.duration_s * self.fps))
        return [Frame(index=i, pixels=b"") for i in range(count)]


class LabelOverlay:
    """Stamps the disclosure label on every frame. There is no off switch."""

    def apply(self, frames: list[Frame]) -> list[Frame]:
        for frame in frames:
            if DISCLOSURE_LABEL not in frame.labels:
                frame.labels.append(DISCLOSURE_LABEL)
        return frames


class ConsoleSink:
    """Prints a summary instead of writing to a virtual camera and microphone."""

    def __init__(self) -> None:
        self.sent: list[tuple[int, float]] = []

    def send(self, frames: list[Frame], audio: AudioClip) -> None:
        self.sent.append((len(frames), audio.duration_s))
        print(
            f"  -> sink: {len(frames)} frames, {audio.duration_s:.1f}s audio, "
            f"disclosure on every frame: {is_disclosed(frames)}"
        )


class EchoBrain:
    """A trivial stand-in for an optional conversational model."""

    def reply(self, heard: str) -> str:
        return f"Thanks, I heard: {heard}"
