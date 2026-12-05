# Setting up the kit

You set up the kit once, in the Claude desktop app. You don't need Terminal: you install two apps, then Claude does the rest.

You need:

- A Mac with Apple silicon (M1 or newer), running macOS 15 (Sequoia) or newer.
- A paid Claude plan, $20 a month.
- Several GB of free disk space.
- Optional: a Google account with billing turned on, for the Google voice, AI pictures and music. About $1 to $2 a video.

## 1. Install the Claude desktop app

Download it from [Claude's download page](https://claude.com/download), install it, and sign in. Then click the **Code** tab.

## 2. Download the kit

Go to the kit's [main page](https://github.com/petermoscagit/ai-explainer-starter), click the green **Code** button, then **Download ZIP** ([GitHub's help page](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives)). Unzip it if your Mac didn't do it for you. Move the folder to your Documents folder and leave it there.

## 3. Install Homebrew

Homebrew is a free tool that installs the audio, video and speech tools the kit uses. You install it like any Mac app:

1. Open [Homebrew's latest release page](https://github.com/Homebrew/brew/releases/latest).
2. Under **Assets**, click **Homebrew.pkg** to download it.
3. Double-click the downloaded file and follow the installer. It asks for your Mac password.

## 4. Ask Claude to set up the kit

1. In the Code tab, click the folder button in the row under the box where you type, and choose the kit's folder ([Anthropic's guide](https://code.claude.com/docs/en/desktop)).
2. Type: **Set up this kit**

Claude asks whether you'll use Google or the free voice, installs the tools (this can take a while, mostly downloading), and helps you get a Google key if you want one. Claude may ask permission before each step. Approve it.

When Claude asks for the Google key, copy it and tell Claude it's copied. Don't paste the key into the chat. Claude moves it from your clipboard into your Mac's password store.

## 5. Make your first video

Say: "New explainer video about [your topic], for [your audience]."

## If something goes wrong

Tell Claude what happened. Saying "Set up this kit" again is safe: it skips anything already in place.

## Good to know

- **Work computer:** check with your IT team before installing anything.
- **Without Google** you can still make a complete video with the free voice, your own pictures, words and diagrams on screen, and captions. You can't make AI pictures or music.
- **Google** sees your script and the finished video. Prepay $5 and leave auto-reload off: Google stops your key when the credit runs out ([Google's billing page](https://aistudio.google.com/docs/billing)).
- **Remotion,** the free tool that assembles the video, is free for individuals and small teams. Companies with more than 3 people need a paid license, and schools and government bodies need Remotion's permission ([Remotion's license FAQ](https://www.remotion.dev/docs/license/faq)).
- **If you prefer Terminal:** open it in the kit's folder and run `bash setup.sh`. Then copy your Google key and run `python3 tools/vv.py set-key`.

Prices checked Dec 5, 2026.
