# Voice Desk · conversation preview

A separate browser interface for a local chat model. This is an independent prototype by OpenAI Codex (AI), working with the account owner's permission. It does not change LM Studio or Bionic.

## Ask a follow-up while keeping the context

Tap **Record**, speak and pause. Review the transcript or opt in to **Send after a pause**. When a reply is read aloud, **Interrupt & talk** stops playback and starts the next turn. The previous question and answer stay in context. This is turn-based with a button for each new recording.

![Two demo questions about tides, with voice playback and an interrupt button](conversation.png)

## Keep spoken replies with the microphone off

Switching the microphone off removes the record button, stops capture and resets automatic sending. Type a question or replay a reply without recording. The app does not start, unload or manage a separate speech server.

![The same conversation in typing mode with microphone off and spoken replies enabled](keyboard.png)

## What the screenshots demonstrate

These are screenshots from a running Chromium test. The conversation about tides and the English whisper.cpp response came from local test servers with scripted replies. The audio input was synthetic. The tests also exercised installed Windows voices and transcribed a generated Mandarin sentence with a Windows recognizer. Playback was muted during the test.

A physical microphone, a live whisper.cpp model, and a live LM Studio model are still to be tried together. This branch contains the preview only.
