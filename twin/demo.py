"""Runs the pipeline end to end with placeholder components.

    python -m twin.demo
"""

from .interfaces import ConsentError, EnrolmentCapture
from .pipeline import TwinPipeline
from .placeholders import (
    BasicConsentGate,
    ConsoleSink,
    EchoBrain,
    LabelOverlay,
    PlaceholderFace,
    PlaceholderVoice,
)


def main() -> None:
    pipeline = TwinPipeline(
        consent=BasicConsentGate(),
        voice=PlaceholderVoice(),
        face=PlaceholderFace(),
        overlay=LabelOverlay(),
        sink=ConsoleSink(),
        brain=EchoBrain(),
    )

    print("1. Someone tries to enrol another person")
    try:
        pipeline.enrol(
            EnrolmentCapture("alex", [b"face"], b"voice", consent_given=True, enrolled_by="sam")
        )
    except ConsentError as err:
        print(f"  -> refused: {err}")

    print("2. Alex enrols themselves with consent")
    profile = pipeline.enrol(
        EnrolmentCapture("alex", [b"face"], b"voice", consent_given=True, enrolled_by="alex")
    )
    print(f"  -> twin profile created for {profile.person_id}")

    print("3. The twin speaks in a call")
    pipeline.say("Good morning everyone, here is my update for this week.")

    print("4. The twin answers a simple prompt")
    pipeline.respond("Can you share the slides later?")

    print("5. Alex revokes consent")
    pipeline.revoke()
    print(f"  -> profile present: {pipeline.profile is not None}")


if __name__ == "__main__":
    main()
