# CloneR

**A consent-first digital twin: your face and voice, recreated as a live, clearly labelled AI avatar that can join a video call on your behalf.**

> ### About this repository
> This repository is an **early concept and proof of concept**, shared to illustrate the vision, the overall system design and our approach to responsible use.
>
> Development has continued well beyond what is shown here. The current version of the product is maintained privately while the team defines its business direction, and proprietary components, models, data and implementation details are intentionally not included.
>
> We are happy to show a live demo of the current version to hackathon organisers, judges and prospective partners on request. A non-disclosure agreement may apply. See [Contact](#contact).

---

## The vision

People spend hours in meetings where their presence matters more than their full attention. CloneR lets a person create a faithful digital version of themselves in a few minutes:

1. **Scan** their face with a webcam.
2. **Read** a few short lines into a microphone.
3. **Approve** the twin through an explicit consent step.

The twin can then appear in a standard video call (Zoom, Google Meet, Microsoft Teams) through a virtual camera and microphone. It speaks in the person's voice, moves with natural facial expressions, and is always marked as an AI avatar.

## How it works (high level)

The system is a real-time pipeline of independent stages. Each stage sits behind a simple interface, so components can be swapped as the technology improves.

```mermaid
flowchart LR
    subgraph Enrolment["1. Enrolment (one time)"]
        A[Face scan] --> C[Consent and identity check]
        B[Voice sample] --> C
        C --> D[(Personal twin profile)]
    end

    subgraph Live["2. Live session"]
        E[Text or speech input] --> F[Voice synthesis]
        F --> G[Face animation and lip sync]
        D --> F
        D --> G
        G --> H[AI avatar disclosure overlay]
    end

    subgraph Output["3. Delivery"]
        H --> I[Virtual camera]
        F --> J[Virtual microphone]
        I --> K[Zoom / Meet / Teams]
        J --> K
    end
```

| Stage | Purpose |
|---|---|
| Enrolment | Captures a short face scan and voice sample, verifies the person is enrolling themselves, and records consent. |
| Voice synthesis | Produces speech in the enrolled person's voice. |
| Face animation | Animates the enrolled face in sync with the generated speech. |
| Disclosure | Adds a persistent, visible "AI avatar" label to every frame. |
| Delivery | Exposes the result as a virtual camera and microphone that any call app can use. |
| Conversation (optional) | Lets the twin respond to simple prompts under the owner's control. |

The proof of concept in this repository was built on publicly available open-source research models for voice cloning and face animation, with a virtual camera and virtual audio device for delivery. The production system's model choices, optimisations and integrations are not part of this repository.

## Use cases

- **Accessibility.** Help people with speech or mobility impairments present themselves in their own voice and likeness.
- **Async presence.** Deliver recorded updates, briefings and stand-ups as the person, without a live camera session.
- **Language reach.** Let a speaker present in languages they do not speak, in their own voice.
- **Content creation.** Produce training videos, course material and announcements quickly and consistently.
- **Fatigue reduction.** Reduce "always on camera" pressure for routine, low-stakes calls.

## Responsible use

A tool that recreates a person can be misused. Safety is a core product requirement, not an afterthought. See [ETHICS.md](ETHICS.md) for the full statement. In short:

- **Only you can create your twin.** Enrolment requires a live check that the person enrolling is the person being cloned.
- **Always disclosed.** Every frame carries a visible AI avatar label. It is not optional.
- **Owner in control.** The owner can pause, revoke or delete their twin and its data at any time.
- **No impersonation of others.** Creating a twin of another person is prohibited and actively prevented.
- **Respect for meeting rules.** Users are expected to follow the policies of the platforms and organisations they join.

## Roadmap (high level)

- [x] Concept and system design
- [x] Proof of concept: offline voice cloning and face animation
- [x] Delivery into a video call through a virtual camera and microphone
- [x] Disclosure overlay and consent flow
- [ ] Real-time performance on consumer hardware
- [ ] Private beta
- [ ] Enterprise controls and compliance features

## Repository contents

```
.
├── README.md        This file
├── ETHICS.md        Consent and responsible-use statement
├── LICENSE          All rights reserved
├── docs/
│   └── architecture.md   Stage interfaces in more detail
├── twin/            Minimal pipeline skeleton with placeholder components
└── tests/           Tests for the skeleton
```

### Running the skeleton

The skeleton shows how the stages fit together. It uses placeholder components only, so it runs anywhere with Python 3.10 or newer and no extra packages.

```bash
python -m twin.demo
python -m unittest discover tests
```

## Team

_Add team members, roles and links here._

## Contact

For a live demo, partnership or press enquiries, please contact _[your name]_ at _[your email]_.

## License

Copyright (c) 2026 CloneR. All rights reserved. This repository is published for viewing and evaluation only. See [LICENSE](LICENSE).
