"""Wires the stages into a single pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field

from .interfaces import (
    Brain,
    ConsentGate,
    DisclosureError,
    DisclosureOverlay,
    EnrolmentCapture,
    FaceAnimator,
    OutputSink,
    TwinProfile,
    VoiceSynth,
    is_disclosed,
)


@dataclass
class TwinPipeline:
    consent: ConsentGate
    voice: VoiceSynth
    face: FaceAnimator
    overlay: DisclosureOverlay
    sink: OutputSink
    brain: Brain | None = None
    # Not constructor arguments: a profile may only come from the consent gate.
    profile: TwinProfile | None = field(default=None, init=False)
    paused: bool = field(default=False, init=False)

    def enrol(self, capture: EnrolmentCapture) -> TwinProfile:
        self.profile = self.consent.approve(capture)
        self.paused = False  # every new profile starts active
        return self.profile

    def _active_profile(self) -> TwinProfile | None:
        """The profile to speak as, or None while paused."""
        if self.profile is None:
            raise RuntimeError("No approved twin profile. Run enrol() first.")
        return None if self.paused else self.profile

    def say(self, text: str) -> None:
        profile = self._active_profile()
        if profile is None:
            return
        audio = self.voice.speak(text, profile)
        frames = self.face.animate(audio, profile)
        frames = self.overlay.apply(frames)
        if not is_disclosed(frames):
            raise DisclosureError("Every frame must carry the disclosure label.")
        self.sink.send(frames, audio)

    def respond(self, heard: str) -> None:
        if self.brain is None:
            raise RuntimeError("No brain configured.")
        if self._active_profile() is None:
            return
        self.say(self.brain.reply(heard))

    def pause(self) -> None:
        self.paused = True

    def resume(self) -> None:
        self.paused = False

    def revoke(self) -> None:
        """Owner revokes consent: the profile is discarded."""
        self.profile = None
