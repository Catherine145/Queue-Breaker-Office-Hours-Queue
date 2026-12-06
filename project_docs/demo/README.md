# Demo video

This folder contains the silent English demo for the Office Hours Queue project.

- `Office_Hours_Queue_Demo.mp4` — 1:43, 1280 × 720, H.264, no audio, English on-screen captions.
- `demo-captions.md` — the full caption script and the approximate timings.

## Why it is silent

The brief asked for an English demo without voiceover. The video therefore uses on-screen
captions that explain each step. It can be played in a presentation, uploaded to a course
page, or opened on a phone without needing a narrator or a separate subtitle file.

## What to show

The video follows one realistic journey:

1. A student finds an open room.
2. An instructor signs in and opens a new room.
3. The student joins with an ID, topic, and category.
4. The instructor calls the next student.
5. The student sees “It is your turn.”
6. The instructor marks the visit done and saves an answer.
7. The answer appears in Past Q&As; the closed room appears in history.
8. The calendar and the live app link close the demo.

## Live app

<https://office-hours-queue-vert.vercel.app>

The live deployment is a free Vercel demo. It keeps interactive edits in a signed cookie,
so it is ideal for a demonstration but not for shared production data. Use the Render +
Neon path in `project_docs/technical_and_demo/deploy.md` for persistent data.

## Regenerating the video (optional)

The video was recorded from a clean local database:

```powershell
python seed.py --reset
flask --app web_app.app run
```

The recording and encoding scripts are not part of the submission; the final MP4 is the
deliverable. The screenshots used in the presentation and report are in
`project_docs/screenshots/`.
