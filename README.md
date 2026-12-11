# AI explainer video starter kit

Make a short explainer video on your Mac by chatting with Claude. Claude does the heavy lifting, and you direct. You don't need any coding experience.

Here's a 1-minute sample of explainers I made with this kit, two from my day job and one for a medical conference talk:

https://github.com/user-attachments/assets/c77d9aa3-e7e6-42c2-a78f-169053cdd357

The full 4-minute explainer from that talk is [on YouTube](https://youtu.be/kBukN4alUGs).

## How it works

1. You tell Claude what the video is about and who it's for.
2. You write the script and choose the pictures. AI can help with both.
3. An AI voice reads the script, and Claude syncs the words to what's happening on the screen.
4. Claude adds captions and optional music, and checks for mistakes.
5. You watch each draft and say what to change. Claude waits for your OK before going on.

## What you need

- A Mac with an M1 chip or newer, running macOS 15 or later
- The Claude desktop app, with a paid Claude plan ($20 a month)
- Optional: Google's AI service, for a more natural voice, AI pictures and music (pay as you go, about $1 to $2 a video)

Skip Google to save costs - it's helpful, but optional.

## Getting started

Set it up once in the Claude app. Optionally use a terminal if you prefer.

1. [Download the Claude desktop app](https://claude.com/download), sign in, and open its **Code** tab.
2. Download this kit: click the green **Code** button on this page, then **Download ZIP**. Unzip it and move the folder to your Documents folder.
3. Download **Homebrew.pkg** from [Homebrew's release page](https://github.com/Homebrew/brew/releases/latest) (under **Assets**) and double-click it. Homebrew is a free installer the kit needs. It asks for your Mac password.
4. In the Claude app, choose the kit's folder with the folder button under the box where you type, and say "Set up this kit." Claude installs the rest and helps you connect Google if you want it. Claude may ask permission before each step. Approve it.
5. Say "New explainer video about [your topic], for [your audience]."

Stuck? Tell Claude what happened. Every step in detail is in [SETUP.md](SETUP.md).

## Good to know

- **Work computer:** check with your IT team before installing anything.
- **Google:** sees your script and the finished video. During setup, Claude suggests prepaying $5 with auto-reload off, so spending stops there.
- **Remotion:** the free tool that assembles the video. Claude runs it for you. It's free for individuals and small teams, and some organizations need a license. See [Remotion's license FAQ](https://www.remotion.dev/docs/license/faq).
- **The full process,** with the traps I hit along the way, is in [EXPLAINER-PLAYBOOK.md](EXPLAINER-PLAYBOOK.md).

## Credits

Built with Claude Code, Remotion, ffmpeg, Google's Gemini models and Kokoro.

## License

MIT. See [LICENSE](LICENSE).
