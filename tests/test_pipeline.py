import unittest

from twin.interfaces import ConsentError, DisclosureError, EnrolmentCapture
from twin.pipeline import TwinPipeline
from twin.placeholders import (
    BasicConsentGate,
    ConsoleSink,
    LabelOverlay,
    PlaceholderFace,
    PlaceholderVoice,
)


def make_pipeline(enrolled: bool = False) -> TwinPipeline:
    pipeline = TwinPipeline(
        consent=BasicConsentGate(),
        voice=PlaceholderVoice(),
        face=PlaceholderFace(),
        overlay=LabelOverlay(),
        sink=ConsoleSink(),
    )
    if enrolled:
        pipeline.enrol(capture())
    return pipeline


def capture(**overrides) -> EnrolmentCapture:
    args = dict(
        person_id="alex",
        face_frames=[b"face"],
        voice_sample=b"voice",
        consent_given=True,
        enrolled_by="alex",
    )
    args.update(overrides)
    return EnrolmentCapture(**args)


class ConsentTests(unittest.TestCase):
    def test_rejects_without_consent(self):
        with self.assertRaises(ConsentError):
            make_pipeline().enrol(capture(consent_given=False))

    def test_rejects_enrolling_someone_else(self):
        with self.assertRaises(ConsentError):
            make_pipeline().enrol(capture(enrolled_by="sam"))

    def test_rejects_empty_person_id(self):
        with self.assertRaises(ConsentError):
            make_pipeline().enrol(capture(person_id="", enrolled_by=""))

    def test_cannot_speak_before_enrolment(self):
        with self.assertRaises(RuntimeError):
            make_pipeline().say("hello")


class DisclosureTests(unittest.TestCase):
    def test_unlabelled_output_is_refused(self):
        class NoOverlay:
            def apply(self, frames):
                return frames

        pipeline = make_pipeline()
        pipeline.overlay = NoOverlay()
        pipeline.enrol(capture())
        with self.assertRaises(DisclosureError):
            pipeline.say("hello")
        self.assertEqual(pipeline.sink.sent, [])

    def test_labelled_output_reaches_sink(self):
        pipeline = make_pipeline(enrolled=True)
        pipeline.say("one two three")
        self.assertEqual(len(pipeline.sink.sent), 1)


class ControlTests(unittest.TestCase):
    def test_pause_stops_output(self):
        pipeline = make_pipeline(enrolled=True)
        pipeline.pause()
        pipeline.say("hello")
        self.assertEqual(pipeline.sink.sent, [])

    def test_resume_restores_output(self):
        pipeline = make_pipeline(enrolled=True)
        pipeline.pause()
        pipeline.resume()
        pipeline.say("hello")
        self.assertEqual(len(pipeline.sink.sent), 1)

    def test_reenrol_after_revoke_is_not_paused(self):
        pipeline = make_pipeline(enrolled=True)
        pipeline.pause()
        pipeline.revoke()
        pipeline.enrol(capture())
        pipeline.say("hello")
        self.assertEqual(len(pipeline.sink.sent), 1)

    def test_revoke_removes_profile(self):
        pipeline = make_pipeline(enrolled=True)
        pipeline.revoke()
        with self.assertRaises(RuntimeError):
            pipeline.say("hello")


if __name__ == "__main__":
    unittest.main()
