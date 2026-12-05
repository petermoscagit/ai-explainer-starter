# Working in this kit

This folder is a starter kit for making short explainer videos. The person you're working with has
probably never used Terminal and may not know what Homebrew, Node or an API key is. Do the technical
work yourself. Never ask them to type commands. Explain what's happening in plain words, one step at a
time, and say how long a slow step will take.

## "Set up this kit" (or anything like it)

1. **Homebrew.** Check for it: `/opt/homebrew/bin/brew --version` (or `brew --version`).
   If it's missing, stop and give the person this one step, then wait for them to say it's done:
   download **Homebrew.pkg** from https://github.com/Homebrew/brew/releases/latest (under "Assets"),
   double-click it, and follow the installer. It asks for their Mac password. Never ask for the
   password yourself, and never try to install Homebrew another way.
2. **Google or the free voice.** Ask whether they plan to use Google (a more natural voice, AI pictures and
   music, about $1 to $2 a video) or only the free voice, Kokoro, which runs on their Mac. If they aren't sure, or
   don't want Google, set up Kokoro too.
3. **Run the setup.** `bash setup.sh --yes`, plus `--kokoro` if they want the free voice. If `brew`
   isn't found, run `eval "$(/opt/homebrew/bin/brew shellenv)"` first in the same command. It
   downloads a few GB (more with Kokoro) and can take a while, so run it in the background and tell
   them so. It's safe to run again. Before you run it, check the kit is somewhere permanent (not
   Downloads or a temporary folder), and tell them not to move the folder afterward: the setup
   links Claude to it, and if they move it, they just say "Set up this kit" again.
4. **Report the result** in plain words: what's ready, and what's still missing and how you'll fix it.
   For anything missing, fix it yourself and run the setup again.
5. **The Google key** (for the Google voice, AI pictures, music and the video review). Walk them
   through Google's own pages, one step at a time:
   - sign in at https://aistudio.google.com
   - create a key on https://aistudio.google.com/api-keys
   - turn on billing: https://aistudio.google.com/billing (suggest prepaying $5 and leaving
     auto-reload off: Google stops the key when the credit runs out)

   Billing is where people get stuck. Go slowly, and if they're unsure what they're looking at,
   ask them to describe the screen or share a screenshot before the next step.

   Then ask them to **copy the key and tell you when it's copied. They should not paste it into the
   chat.** Run `python3 tools/vv.py set-key`. It moves the key from the clipboard into the Mac's
   Keychain and clears the clipboard. If they skip Google and Kokoro isn't set up, run
   `bash setup.sh --yes --kokoro` before you tell them they're ready, so they have a voice.
6. **Done.** Tell them they're ready. To start a video, they can say "New explainer video about
   [topic], for [audience]."

## Making a video

When they ask for a video, read `SKILL.md` and follow it.
