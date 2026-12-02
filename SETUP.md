# Setting up the kit on a Mac

This page takes a Mac with nothing installed to a working kit. Most of the time is waiting for downloads. You type a few commands into Terminal; each one is shown here to copy.

You need:

- A Mac running a recent macOS. The kit was built and tested on Apple Silicon Macs (M1 and later). Intel Macs: see "Intel Macs" near the end.
- [Claude Code](https://claude.com/claude-code), installed and signed in. It needs a paid Claude plan.
- Several GB of free disk space (the two speech-to-text models alone are about 1.75 GB).
- For the Google voice, pictures, music and the AI video reviews: a Google AI Studio API key with billing turned on (step 6). You can start without it and use the free voice.

## 1. Get the kit

Pick one way.

**Download the ZIP (simplest).** On the kit's GitHub page, click the green **Code** button, then **Download ZIP** ([GitHub's help page](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives)). Unzip it if your Mac didn't do it for you. Then move the folder somewhere it will stay, such as your Documents folder. Claude Code links to the folder where it is, so if you move it later, run `bash setup.sh` again (step 4).

**Or clone it with git.** On the kit's GitHub page, click **Code** and copy the HTTPS address. In Terminal (step 2), type this, paste the address in place of the placeholder, and press Return:

```sh
cd ~/Documents && git clone <the address you copied>
```

On a fresh Mac, typing `git` may first bring up a message offering to install Apple's command line developer tools. Say yes, wait for it to finish (it can take several minutes), then run the command again.

## 2. Open Terminal in the kit's folder

Terminal is in Applications, in the Utilities folder. To open it already pointed at the kit, Apple's [Terminal guide](https://support.apple.com/guide/terminal/open-new-terminal-windows-and-tabs-trmlb20c7888/mac) gives this way:

1. Open the kit's folder in Finder.
2. If you don't see the path bar at the bottom of the window, choose View > Show Path Bar.
3. Control-click the kit's folder in the path bar and choose **Open in Terminal**.

To check you're in the right place, type `ls` and press Return. You should see `setup.sh`, `SKILL.md` and `tools` in the list.

## 3. Install Homebrew

Homebrew installs the free tools the kit uses (ffmpeg for audio and video, whisper for speech to text, Node). If you already have it, skip this step.

Go to [brew.sh](https://brew.sh), copy the install command shown on that page, paste it into Terminal and press Return. It asks for your Mac password (nothing shows as you type; that's normal). At the end it prints a few lines to run so Terminal can find Homebrew. Run those lines exactly as shown. Homebrew's own [installation notes](https://docs.brew.sh/Installation) say it won't work if you skip them.

Close Terminal and open it again in the kit's folder (step 2) before going on.

## 4. Run the setup script

```sh
bash setup.sh
```

It checks what's installed and asks before installing anything. Say yes to each part unless you know you don't need it. It sets up:

- **Python 3, ffmpeg and whisper-cpp**, which every video needs.
- **Two speech-to-text models**, about 150 MB and 1.6 GB, downloaded once. The first checks every voice take; the second gives the exact word timings that code-built videos are cut to.
- **Node**, which runs Remotion, the tool that builds the video in code. The main way of making a video in this kit needs it. Skip it only if you'll make slides and no video.
- **Kokoro** (optional), a free voice that runs on your Mac. See step 5.
- **The skill link**, so Claude Code knows about the kit.

At the end it prints a summary. "NOT READY" lists anything the kit can't run without; fix those first (each line says how) and run `bash setup.sh` again. It's safe to run as often as you like.

If you'd rather not answer each question, `bash setup.sh --yes` installs everything the main route needs and still asks about Kokoro.

If Node won't install or won't run, install it from [nodejs.org](https://nodejs.org) instead, then run `bash setup.sh` again.

## 5. Optional: Kokoro, the free voice

Kokoro is an open voice model that runs on your Mac, so it costs nothing and nothing you write leaves the Mac. The Google voice sounds a little better. `setup.sh` offers to install Kokoro; it adds espeak-ng and uv from Homebrew and about 1 GB of Python packages in a folder called `.kokoro` in your home folder. If you skipped it, run `bash setup.sh` again and say yes.

## 6. The Google AI Studio key

The Google key pays for the Google voice, the AI pictures and clips, music, the AI video reviews and the picking of stock clips. Prices are small (the voice is about 5 cents for a 4-minute take; see the cost list in `EXPLAINER-PLAYBOOK.md`), but most of these need billing turned on.

**What needs billing.** Google's [pricing page](https://aistudio.google.com/docs/pricing) (read Dec 2, 2026) lists the Flash voice models as free on its free tier, with usage limits, and notes that on the free tier what you send may be used to improve Google's products. The image models, the video clip models, the music models and the review model are "Not available" on the free tier. So for anything beyond the voice, you need the paid tier.

**Get the key and turn on billing.** Follow Google's current steps; the screens change, so this page doesn't repeat them:

- Sign in at [Google AI Studio](https://aistudio.google.com) with a Google account.
- Create a key on the [API keys page](https://aistudio.google.com/api-keys) ([Google's guide to API keys](https://aistudio.google.com/docs/api-key)).
- Turn on billing for that key's project: [Google's billing guide](https://aistudio.google.com/docs/billing). As of Dec 2026 it describes linking a Cloud Billing account, adding a payment method and prepaying a small amount.

**Store the key.** Copy the key, then in Terminal, in the kit's folder:

```sh
python3 tools/vv.py set-key
```

It moves the key from your clipboard into your Mac's Keychain (as an item named `gemini-api-key`), never into a file, and clears the clipboard. A new Mac needs this once. To remove the key later: `security delete-generic-password -s gemini-api-key`.

Two other keys are optional, and only for extra footage: a free [Pixabay](https://pixabay.com/api/docs/) key for stock video (`python3 tools/vv.py set-key --pixabay`), and a Runway key for the backup clip models (`--runway`).

## 7. Restart Claude Code

Quit Claude Code completely and open it again, so it loads the new `explainer-video` skill. In the terminal version, type `/exit` and then run `claude` again; in the desktop app, quit it with Command-Q and reopen it.

Then say something like: "New explainer video about [your topic], for [your audience]. Use the explainer video skill." Claude runs `vv.py setup-check` first and tells you if anything is still missing.

## What works without the Google key

With Kokoro and no Google key you can make a complete video built in code: the free voice, typed screens, built charts and diagrams, your own screenshots and footage, captions, the take and pace checks, the empty-screen check and the Claude reviewers. You can't make AI pictures or clips, music beds or stock-clip picks, and you don't get the Gemini review, which is the only reviewer that watches and listens to the finished cut.

## Optional: Codex as a second reviewer

If you have OpenAI's Codex command-line tool installed and signed in, Claude uses it as an extra, independent reviewer of your script. A reviewer from a different company catches things the Claude reviewers miss. To install it, follow [OpenAI's Codex CLI page](https://learn.chatgpt.com/docs/codex/cli). Codex sends what it reviews to OpenAI, so Claude asks before sending anything confidential.

## Intel Macs

`setup.sh` and the Kokoro script find Homebrew wherever it is (`/opt/homebrew` on Apple Silicon, `/usr/local` on Intel), so the steps above are the same. The kit hasn't been tested on an Intel Mac. Expect speech to text and video rendering to be slower, and the free Kokoro voice may not install there; if it fails, use the Google voice.

## If something goes wrong

- Run `python3 tools/vv.py setup-check` in the kit's folder. It lists each tool as ok or MISSING.
- Run `bash setup.sh` again. It skips what's already in place.
- Ask Claude Code. Paste the error and say which step of this page you were on.
