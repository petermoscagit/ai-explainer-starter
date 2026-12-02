# AI explainer video starter kit

Make a short explainer video on a Mac with Claude Code. The kit covers the whole job: a script, an AI voice that reads it, pictures, and a video built in code, with typed screens timed to the voice, captions and music.

You decide where AI helps. Write the script yourself or with AI, and make the pictures with AI or bring your own. Claude Code runs the steps and checks the work; you make the calls that need your judgment.

I built this for my own talk at a medical conference in November 2026. Here's the video I created with it: [A program director's day with a digital chief of staff](https://youtu.be/kBukN4alUGs) (4 minutes).

## What you get

- **A process** (`EXPLAINER-PLAYBOOK.md`): script, voice, timing, pictures, build, checks, finish, with the traps I hit along the way.
- **Picture rules** (`EXPLAINER-VISUALS.md`) and a way to make slides and video from one source (`SLIDES-AND-VIDEO.md`).
- **A Claude Code skill** (`SKILL.md`) that walks through the process with you, one step at a time.
- **Tools** (`tools/vv.py`): voice a script, check a take for skipped or added words, time captions, add music, check pacing and the finished cut.
- **Templates**: a Remotion video project with a small sample (`templates/explainer-remotion/`) and an HTML slide deck (`templates/slides-html/`).
- **Checks**: briefs for having a second AI review the script and the cut (`templates/review-briefs.md`).

## What it costs

Prices checked on each company's own pages, Dec 2, 2026.

- **Claude Code** needs a paid Claude plan: Pro is $20 a month ($17 on annual billing); Max and Ultra cost more. Free doesn't include it.
- **Google charges** for a whole five-minute video come to roughly $1 to $2: the voice (about 5 cents per take, about 11 cents from Jan 1, 2027), still pictures (about 3 cents each), a music track (8 cents) and a few AI reviews of the cut (about 15 to 20 cents each). A safe way to start: prepay $5 in Google AI Studio, turn auto-reload off, and set a $10 budget alert. Turn billing on: pictures, music and reviews need it, and on Google's free tier what you send may be used to improve Google's products.
- **AI video clips** are optional and cost more, about $1.30 for one short clip with a retry (Oct 2026).
- **Remotion**, the video framework, is free for individuals and companies of up to 3 people. Larger companies need a license, from $25 a month per seat.
- **Kokoro**, the free voice, costs nothing to run.

## Choosing a voice

Today the kit runs two voices: **Google** (paid, pennies per video) and **Kokoro** (free, on your Mac). Ming-3.0 and ElevenLabs are planned.

| Voice | Cost for a 4-minute video | Ranking | Can it clone your voice? |
|---|---|---|---|
| **Google Gemini Flash TTS** (in the kit) | about 5 cents per take, about 11 cents from Jan 1, 2027 | 1,285 on the main board (7th) | Yes, with a recorded consent statement; needs a paid Tier 1 account; Google doesn't list a separate cloning price |
| **Kokoro** (in the kit; free, runs on your Mac) | $0 | 1,060 on the open-weights board | No |
| **Ming-3.0** (planned; free, runs on your Mac) | $0 | 1,179 on the open-weights board | Yes, from a short clip |
| **ElevenLabs** (planned) | API: 28 cents (v4) or 14 cents (v4 Turbo) per take. Or the $6-a-month Starter plan, which includes about 21 videos' worth of v4 and lets you clone. | 1,340 (v4, 3rd) and 1,345 (v4 Turbo, 2nd) on the main board | Yes, from the Starter plan |

Rankings are from Artificial Analysis's blind-listening leaderboards ([main board](https://artificialanalysis.ai/text-to-speech/leaderboard), [open-weights board](https://artificialanalysis.ai/text-to-speech/leaderboard/open-weights)), checked Dec 1, 2026. The free models are ranked on a separate board, and scores close together are close to a tie. Prices are from each company's own pricing page on the same date ([Google](https://aistudio.google.com/docs/pricing), [ElevenLabs](https://elevenlabs.io/pricing/api)), for a script of about 3,500 characters and 4 minutes of audio.

**My experience:** I made my talk video with Google's voice. Kokoro is acceptable, but noticeably, if slightly, lower quality than Google. I haven't tried ElevenLabs.

**Using what you make:** Google's terms say it won't claim ownership of what its models generate for you, and that you're responsible for how you use it. ElevenLabs' paid plans allow commercial use; its free tier doesn't. Kokoro (Apache-2.0) and Ming-3.0 (MIT) are open licenses. Clone only your own voice, or one you have permission to use, and label synthetic speech where it could be mistaken for a real recording. (Terms read Dec 2, 2026; this isn't legal advice.)

## Getting started

Full steps for a fresh Mac are in `SETUP.md`. In short:

1. Install [Claude Code](https://claude.com/claude-code). It needs a paid Claude plan.
2. Get this kit: click **Code**, then **Download ZIP** on this page and unzip it, or clone it with git.
3. In Terminal, in the kit's folder, run `bash setup.sh`. It checks for Homebrew, ffmpeg, Python and Node, asks before installing anything, and adds the kit to Claude Code as a skill. Node is needed for the main route, videos built in code.
4. Get a Google AI Studio key, copy it, and run `python3 tools/vv.py set-key`. The key goes into your Mac's Keychain, never a file. Pictures, music and the AI reviews need billing turned on. Google's voice also runs on its free tier, but there what you send may be used to improve Google's products. With no key at all, you can still use the free Kokoro voice.
5. Restart Claude Code and say: "New explainer video about [your topic], for [your audience]. Use the explainer video skill."

Claude proposes the steps and stops whenever it's your turn: approving the script, listening to the voice, watching a cut. If you have Codex installed, the kit uses it as an extra reviewer.

## Two ways to make a video

- **Built in code** (the default, `EXPLAINER-PLAYBOOK.md`): typed screens, diagrams and pictures timed to the voice. This is how the talk video was made.
- **From slides** (`SLIDES-AND-VIDEO.md`): one HTML deck you can present live and also turn into a narrated video.

`NOTES.md` holds the maker's dated lab notes: the traps hit along the way and the tools tried and not adopted.

## What it won't do for you

It won't decide what your video should say, and it won't judge how it sounds or looks. Those calls are yours, and the kit is built to stop and ask you at each one.

## Credits

Built with Claude Code, Remotion, ffmpeg, Google's Gemini models and Kokoro. Lessons on pacing and pictures credit their sources where they appear in the playbook.

## License

MIT. See `LICENSE`.
