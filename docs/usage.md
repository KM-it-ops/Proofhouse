# Using Proofhouse

Every way to make, run and deliver things. For a short tour, see the [README](../README.md); for the evidence trail, see [the evidence trail](evidence-trail.md). `<model>` stands for a model id from your provider.

## First run: what do I have, and what is missing?

```bash
proofhouse setup                 # finds your agents, local model servers, keys (set / not set), ffmpeg, a browser, a hosting tool
proofhouse setup --json
proofhouse setup add grok-imagine --name "Grok Imagine" --how web --url https://grok.com/imagine --makes image,video --step "Open the page" --step "Paste the brief" --step "Download the clip"
proofhouse setup add my-gen --name "My generator" --how cli --command my-gen --makes image
proofhouse setup remove grok-imagine
```

It only looks: it never starts a program, never shows a key's value, and talks only to ports on your own machine. For each missing piece it says what that piece would unlock and how to get it, and ends with a "You can do now / Not yet" list. A tool it cannot find, such as a website-only app, is saved as data in `PROOFHOUSE_HOME/tools.json`; a website tool is listed as used by hand, with your steps, and the file it makes comes back through `record` or `render video`. For a hosting tool it cannot tell whether you are signed in.

To see the whole thing before setting anything up:

```bash
proofhouse                       # a short start screen: try the demo, check setup, make your first thing
proofhouse demo make             # replays a whole make from a recording: questions, say-back, writing, judging, revision
```

`demo make` needs no key and calls no model. Plain `proofhouse demo` still runs the offline reference workflow.

## Inside the AI app you already use (no terminal)

```bash
proofhouse connect               # hooks Proofhouse into Claude Code, Cursor and Codex, whichever are installed
proofhouse connect --undo        # removes exactly what connect added, and nothing else
```

`connect` does three things for each app it finds: it registers the Proofhouse tools (`proofhouse mcp`, a Model
Context Protocol server the app starts by itself), it installs the Proofhouse skill where the app has a skills folder,
and it declares each logged-in command-line agent (`claude`, `codex`, `grok`) as a provider, so the app's own model
does the writing with no key to paste. With two agents installed, the second one judges. It prints what it did and
keeps a record of it for `--undo`.

Then open a new chat in the app and say "Proofhouse, make me a skill that ...". The app asks the interview's
questions in the chat, reads back what Proofhouse understood, and the making starts only when you say it is right.
It is the same make as on the command line: the same questions, the same record folder, the same spending limit
(a paid provider needs `max_cost_usd`). The tools are `make_start`, `make_answer`, `make_confirm`, `make_status`
and `make_list`; none of them can skip the questions or the say-back.

Not in the chat tools yet: images, video, voice and music. Use `proofhouse make --kind video` (and the rest) on the
command line for those.

## On a local page, with no AI app

```bash
proofhouse ui              # opens a page on this machine
proofhouse ui --demo       # no key and no model; the say-back follows your answers
```

The page asks the same questions as the chat tools and does not make anything until you say the read-back is right. It listens only on this machine. If no model is set up, the page says so. Leave the terminal open while you use it. The demo writes the recorded release-notes skill.

## Host mode (no API key)

If you already work in Cursor, Codex, Gemini CLI, Grok CLI or Claude Code, **host mode** lets that agent write and judge with its own model while Proofhouse only checks, records and assembles—no API key, and Proofhouse itself makes no network calls on these commands. (With `--allow-commands`, Proofhouse runs the code the model wrote, and that code may use the network.)

```bash
proofhouse check site ./my-site --allow-commands    # opens the site in your browser
proofhouse check mcp ./server --allow-commands    # starts model-written servers only when you opt in
proofhouse record site ./my-site --out ./out --request "bakery landing" --agent cursor --score 8
proofhouse render video ./my-video --formats 16x9,9x16,1x1
```

Install the teaching skill with `proofhouse install-skill --skill proofhouse-host` (or copy `skills/proofhouse-host/` into your agent's skills folder). Scores on `record` are the agent's own advice; a second agent as judge is better when you have one.

### Authenticated local agent bridge

`proofhouse agent-server codex` (also `claude` or `grok`) asks every request for a private token.
You do not have to make one. Start the server and add the provider once:

```powershell
proofhouse agent-server codex
proofhouse providers add agent-codex --base-url http://127.0.0.1:11802/v1 --key-env PROOFHOUSE_AGENT_TOKEN
```

When `PROOFHOUSE_AGENT_TOKEN` is not set, the server makes a token, saves it to a file only you can
read in your Proofhouse settings folder, and prints the file's path with the one line that loads it
into the shell that will call the bridge (PowerShell and bash forms). The token itself is never
printed. To use your own token, set `PROOFHOUSE_AGENT_TOKEN` in both shells before starting; never
put its value in a command argument, repository, or provider file. A model name sent to the bridge may
hold letters, digits and `. _ : / @ + -` only; anything else is refused before an agent is started.

The server refuses missing or incorrect bearer tokens and browser-origin requests. It accepts
JSON bodies up to 1 MB. Binding to localhost alone does not authenticate the caller. The
bridge consumes the agent account's allowance; a zero dollar estimate does not measure that allowance.

The bridge runs at most 4 requests at once, since each one is a whole coding agent on your plan; one more is
answered with 429 and "try again when one has finished". A caller that stops sending part way is let go after
30 seconds (408). An agent that does not answer in time is stopped together with everything it started.

### Delivery and loop file limits

For generated sites, apps, rules, MCP servers and hooks, a failed deterministic check prevents
that version from being delivered, even when the judge gives it a high score. Failed versions
and their checks remain in the version folders for diagnosis. A check that did not run is
still unmeasured; delivery does not turn it into a pass.

Loop file actions refuse common credential files (`.env`, `.env.*`, private key formats, `auth.json`,
`credentials`, `credentials.json`) and repository metadata or credential folders.
This is a guard against common accidental disclosure and persistent hooks, not filesystem isolation.
An allowed shell command still runs with your rights. Arbitrarily named secrets need separate protection.
The files your check reads can be changed by the agent unless you name them with `--protect` (see
"Let an agent run on its own"); without it, do not treat a loop's own editable tests as an independent oracle.

Model and media transports refuse automatic redirects. A media service that returns a redirect must
be configured with its direct endpoint; Proofhouse does not replay a paid request or forward keys
to the redirected destination. Redirects while polling or fetching a media asset are also refused.

A check that did not run (no `--allow-commands`, no browser, a browser that got stuck) shows as `NOT MEASURED` and never counts as passed. `check` and `record` exit 0 when every check ran and passed, 1 when something failed, and 3 when nothing failed but something was not measured; `record` saves that version as "not measured" and delivers it only while no version has passed.

### What the quality checks catch

Host mode still checks that files exist, links work and manifests run; these extra rows catch thin or repetitive writing and weak static sites.

| Check | Applies to | Passes when |
| --- | --- | --- |
| **length** | copy, prompt, skill/agent body, site text (from HTML) | copy has at least 25 words; prompt at least 40; skill or agent body at least 60 |
| **filler** | same text targets | fewer than two distinct vague phrases from the built-in list; one hit is a warning in `detail` |
| **specifics** | copy and site text | at least one digit, money amount, or capitalised name not at the start of a sentence |
| **parts differ** | launch only | no pair of text parts (15+ words each) shares 3-word shingles with Jaccard overlap 50% or higher |
| **contrast** | site and app | body or `:root` text/background hex pair has WCAG contrast ratio at least 4.5, or no plain pair is found |
| **text size** | site and app | body `font-size` in px or rem is at least 16px (1rem = 16px), or no size is set |
| **headings** | site and app | exactly one `h1` in `index.html` |
| **image alt** | site and app | every `img` has non-empty `alt` |
| **title** | site and app | non-empty `<title>` between 10 and 70 characters |

### A second agent as judge

When the same agent writes and scores, the score is only its own advice. If you have another coding agent installed (Codex, Gemini CLI, Grok CLI, Claude Code, or another), use it as an independent judge:

1. Save each candidate version without agent names in the paths (blind judging).
2. Ask the second agent to read the rubric and the files and reply with one number from 0 to 10, for example:
   - `codex exec --skip-git-repo-check -s read-only -C <tmpdir> --output-last-message score.txt "<rubric + list of files>"`
   - `grok -p "<rubric + list of files>" --output-format plain`
3. Record the writer's round with `--score` (optional) and the judge's result with `--judge <name> --judge-score <0-10>` and optionally `--judge-note "one sentence"`. The judge name must differ from `--agent` (labels like `cursor` and `cursor:composer` count as the same agent).

For comparing saved files, add `--judge <name>` to `proofhouse compare` with `--entry` so the side-by-side page says who gave the scores.

## Ways in

| Entry | Use it when | Status | Network |
|---|---|---|---|
| **Command line**: `proofhouse case` | You want the evidence trail above: constraints, recorded outputs, checks, compare, report | supported | none |
| **Any provider, any model**: `proofhouse run --provider P --model M --prompt "..."` | You want a prompt run on OpenAI, Anthropic, Google, Mistral, Groq, Together, Fireworks, OpenRouter, DeepSeek, xAI, a model on your own machine (Ollama, LM Studio, vLLM, llama.cpp), or any other provider you add with one command | new | only that call, through your spending limit |
| **Cursor or Claude Code skill**: `proofhouse install-skill` asks which agent (Cursor, Claude Code, or another one you name with its skills folder); `--host cursor` or `--host claude` skips the question. Then say "Proofhouse" in a new chat or session | You want the same clarify → compile → self-heal loop as a conversation | supported entry point | the host agent's tools |

One command, `proofhouse`, makes the thing and can keep the evidence trail. The PromptOps skill (v1.3) is the conversation entry: say "Proofhouse" after `install-skill`. The headless compiler's maturity is listed under [Experimental and prototype parts](development.md#experimental-and-prototype-parts).

Both entries use the same framework ([`proofhouse-framework.json`](../proofhouse-framework.json)) and the same model notes. The framework also covers Efficient / Balanced / Thorough token presets, loops for recurring agents (trigger, body, exit, escalation), prompt audits with missing-context labels, and agent design (permission maps, tool boundaries, stop conditions). The skill is installed to `~/.cursor/skills/proofhouse` (or `~/.claude/skills/proofhouse` with `--host claude`) and the installer checks it (the bundle ships inside the package); without the console script, `python -m zipfile -e skills/proofhouse/proofhouse.skill ~/.cursor/skills` (or `~/.claude/skills`) does the same. The skill can research an unfamiliar model with the host agent's tools; the command line goes online only when you ask it to run a model (`proofhouse run`, `execute-openai`), and otherwise uses your own notes (`models remember`) or a generic profile labeled `fallback`.

### Run on any provider

```bash
proofhouse providers list                     # shipped providers, and whether each key is set
proofhouse run --provider llamacpp --model local --prompt "Say hi"        # on your machine: free, no key
export MISTRAL_API_KEY=...                                                 # your key stays in your environment
proofhouse providers price mistral mistral-large --input 2 --output 6      # USD per million tokens, if none ships
proofhouse run --provider mistral --model mistral-large --prompt "Say hi" --max-cost-usd 0.05
proofhouse providers add myhost --base-url https://api.myhost.ai/v1 --key-env MYHOST_KEY   # any other provider
proofhouse providers add ollama --base-url http://localhost:11434/v1 --also-send reasoning_effort=none  # thinking off
```

On a plain PC, llama.cpp (`llama-server`) is the quickest engine on your machine: `proofhouse setup` shows the command that starts it with room for a film script and thinking off (`--reasoning-budget 0`). It answers whatever `--model` you name with the model it loaded.

`--judge PROVIDER/MODEL` lets another model judge each version while `--model` does the rest. For a film or a picture, use a model that sees pictures, so the judge looks at the shots instead of reading about them: for example a second `llama-server` on port 8081 started with `--mmproj`, added once with `proofhouse providers add llamacpp-eyes --base-url http://localhost:8081/v1`, then `--judge llamacpp-eyes/local`. A paid judge needs `--max-cost-usd`, even when the maker is on your machine.

`--also-send FIELD=VALUE` adds a field to every request to that provider. On a slow machine, switching a thinking model's thinking off (`reasoning_effort=none` on Ollama) can turn a three-minute answer into a few seconds. These extra fields go only to a provider on your machine, where nothing is charged. For a paid provider the spend gate refuses them, because it cannot tell what they would add to the bill.

### Same job, many models

```bash
proofhouse compare "Summarise this contract in five bullet points." --input-file contract.txt \
  --on anthropic:<model> --on openai:<model> --on groq:<model> --on ollama:llama3 \
  --judge anthropic:<model> --max-cost-usd 1.00
```

Every model runs the same job at the same time. You get a table (score, cost, time, why) and a side-by-side page, `side-by-side.html`, with every output in full. With `--judge`, one more model scores the outputs without seeing which model wrote which, and the best is named; that score is advice, not proof. One spending limit covers every call, the judge's included. Each call gets an equal share of it, so the total never passes it.

If your coding agent already ran the job and saved each answer to a file, you can compare without calling any model:

```bash
proofhouse compare "Summarise this contract in five bullet points." \
  --entry cursor:composer-2.5=outputs/cursor.md --entry codex=outputs/codex.md \
  --score cursor:composer-2.5=8 --score codex=9 --note codex="shorter and clearer"
```

Give at least two `--entry LABEL=path` pairs (label is free text, for example an agent name or `provider:model`). Optional `--score` and `--note` use the same label; optional `--judge NAME` marks scores as coming from a different agent than the writers. Proofhouse copies the files, writes `side-by-side.html` and `compare.json`, and prints a small table. Scores are advice, not proof, and Proofhouse spends nothing on this path.

### Make it

```bash
proofhouse make "a prompt that answers refund emails warmly" --provider llamacpp --model local
proofhouse make "a skill that reviews pull requests for security issues" --kind skill \
  --provider anthropic --model <model> --max-cost-usd 1.00
```

`make` writes version 1 with your model and tries it (a prompt runs on a test input, yours or one it writes). A judge model scores it against what you asked for, and `make` revises until the score reaches `--target` (default 9), the rounds run out (`--rounds`, default 3), or the next call would cross your spending limit, which covers the whole command. A limit of `--max-cost-usd 0` still runs models on your machine, which are free, and refuses every paid call. Every version, test output, score and cost is kept in one folder. The best version is `final.md`, or for a skill an installable folder (`proofhouse install-skill --bundle <folder>`). The judge is a model, so its score is advice, not proof.

`--kind rule` makes a Markdown instruction and checks installation and clean removal in every rule-capable host using throwaway settings. `--kind mcp` makes a stdio server and checks its `initialize` and `tools/list` replies; the best folder includes an exact install line. `--kind hook` makes a command hook, runs it on a sample event, and includes a Claude Code settings snippet. Each version keeps `checks.json`; generated commands run with a limited environment and a timeout.

#### The questions first

Every `make` starts with a short interview before anything is written: which tool or model it is for, a few questions so it comes out right, then what it understood, for you to accept or correct. In a terminal it asks you there. With no terminal (an agent, a script, CI) it writes `questions.md` and `answers.json` in the output folder, prints the command to run next, and exits with code 9 (waiting for your answers, not a failure). Fill in `answers.json` and run that command:

```json
{"for": "Claude Code", "answers": {"must": "check the order number"}, "confirmed": true}
```

`--for` answers the first question ahead of time, and `--answers <file>` answers the rest, so a make can run in one go. `--preset` sets how deep the questions go. For images, video, voice and music the first question is which service makes it (`service` or `service/model`); for a video, the service flags (such as `--voice-provider`) answer it, unless the answers file has its own `"for"`. The interview never asks what the command already set, such as the length or the shapes. The record (`record.json`) keeps the interview, the preset and where each answer came from (`interview_from`, such as `answers file; the tool from --for`).

The questions are ranked. The ones Proofhouse must know come first and are marked, in the terminal and in
`questions.md`; the rest would help. An answer you leave blank is left to Proofhouse: the brief lists it, and the
say-back states what it chose so you can correct it. In an answers file, `"decide_for_me": true` leaves every
question to Proofhouse; a file with nothing filled in and no `decide_for_me` waits and says why. The say-back is
never confirmed without you seeing it, however many times you correct it.

Once you confirm, the brief becomes a short numbered list of what was asked for. The judge marks each item met or
not met with a reason, on every version, and the next version is written against every unmet item. The closing
lines say what was made and for which tool, which version won and why, which items it met and which it did not,
where the file is, and the next command. They also say that the score is advice, when the tool's writing guide
could not be found, and when the same model wrote and judged it. `record.json` keeps the list and the exact brief.

`--max-output-tokens N` sets the most each reply may be (in a launch it applies to the text parts). A reply cut
off at the limit is said once, so raise it when a long skill comes back short.

Writing guides ship for the kinds each tool's own documentation covers: Claude Code (skill, agent, rule, prompt),
Cursor (rule, skill, agent) and Codex (rule, skill, prompt), each citing the page it was written from. A kind
with no guide is researched, never refused.

Put it online when you say so, with the hosting service's own tool (signed in your usual way):

```bash
proofhouse deploy make-landing-page-* --to netlify --dry-run    # shows the exact command first
proofhouse deploy make-landing-page-* --to netlify               # or vercel, cloudflare, surge, or any target you add
```

### Launch something: every part from one goal

```bash
proofhouse make "launch Brew, a one-tap coffee ordering app, to busy commuters" --kind launch \
  --provider anthropic --model <model> --max-cost-usd 15 \
  --visual-provider fal --visual-model <image-model> --voice-provider elevenlabs --voice-model eleven_multilingual_v2 --voice <voice-id>
```

A model plans the launch: which parts it needs (site, video, support agent, skill, prompt, announcement copy) and a full brief for each, with the same names, facts and tone throughout. Then each part is made by its own engine, the same one its own command uses, and judged and improved the same way. `--parts site,copy,video` picks the parts yourself. One spending limit covers the plan and every part; a part that would not fit is skipped and says so. Each part gets its own numbered folder, and `README.md` and `launch.json` sum it all up. The video part needs the video options above and FFmpeg.

`--kind copy` makes announcement copy on its own: headline, body, call to action and ready-to-post versions.

In **host mode**, you can also check and record a launch your agent wrote into one folder (no API key): put `launch.json` plus each part at the paths it names, run `proofhouse check launch ./LAUNCH`, then `proofhouse record launch ./LAUNCH --out ./out --request "..." --agent cursor --score 8`. Proofhouse checks every part the same way as that kind on its own, checks shared names and facts across parts, and on record delivers each part under `--out/<part-id>/`, copies `launch.json`, and writes `README.md` with a parts table and which part carried each fact.

`--kind app` makes a shared web app and a separate package for every selected platform. Use repeatable `--platform` (for example `--platform pwa --platform android`); without it, every target in `app_platforms.json` is selected. The catalog ships PWA, Windows, macOS, Linux, iOS and Android targets and can be extended or overridden in `PROOFHOUSE_HOME/app_platforms.json`. Each version keeps static and build results in `checks.json`; platform builds run only with `--allow-commands`, after their setup steps (such as `npm install` and `npx cap add android`). The delivered `README.md` lists files, where the build output is, and how to build by hand. The native builds are proven on all six platforms with a fixed sample app and no model; a build of a model-written app that has not been run is marked "to check" with what is left to confirm. Signed store builds are not covered.

### Make a website

```bash
proofhouse make "a landing page for my bakery, with menu and opening hours" --kind site \
  --provider anthropic --model <model> --max-cost-usd 2.00
```

The model writes the whole site (HTML, CSS, JavaScript, as many pages as it needs). Proofhouse writes it to disk and checks it the way a visitor would: every page has a title, a language and a phone viewport, every image has alt text, and every link and file inside the site exists. With Chrome or Chromium on your machine (or `PROOFHOUSE_BROWSER` pointing at one), the home page is opened headless, screenshots are taken at desktop and phone width, and JavaScript errors are reported. The judge scores the pages and those results, and `make` revises until it is good enough or the limit is reached. The best version is in `site/`; open `site/index.html`.

### Images, video, voice and music

```bash
proofhouse media list                                   # OpenAI images and speech, ElevenLabs, Replicate, fal.ai, and yours
proofhouse media price fal "*" --usd 0.40               # your price per request, image, second or 1k characters
proofhouse generate image --provider openai-images --model gpt-image-1 --prompt "a red fox, studio light" --max-cost-usd 0.10
proofhouse generate video --provider fal --model <video-model> --prompt "drone shot over a neon city" --seconds 5 --max-cost-usd 1
proofhouse media add --from my-service.json             # any other service (or a local GPU server) as a template
```

### Make a video

```bash
proofhouse make "a 30-second hype video for my app" --kind video \
  --provider anthropic --model <text-model> \
  --visual-provider fal --visual-model <image-or-video-model> --visual-kind video \
  --facts product-facts.json --allow-commands \
  --voice-provider elevenlabs --voice-model eleven_multilingual_v2 --voice <voice-id> \
  --music-provider replicate --music-model <music-model> \
  --seconds 30 --max-cost-usd 10
```

A text model writes the script and shot list. Each shot is generated by any image or video service (stills and captures get a slow camera move and an animated title; any stretch that would still hold still gets the key words of the voice-over landing one by one; and a check fails the render if the picture ever holds still for 3 seconds or more), or captured from real command output and pages when you pass `--facts` (command captures need `--allow-commands`). A speech service reads the voice-over, and a music service makes the bed (or bring your own with `--music-file`). FFmpeg then cuts and frames every shot, mixes voice over music, burns in captions, and renders landscape 16:9, vertical 9:16 and square 1:1.

Each render is checked for length, frame size and sound, and the captions must match the script word for word. When the voice runs longer than the shots, the shots are lengthened a second at a time (the busiest shot first) so no words are cut off, and the record says by how much. One spending limit covers the whole video. Everything is kept in one folder (`script.json`, `shots/`, audio, renders, `studio.json`). Needs FFmpeg installed.

### Build a film beat by beat

For full control, write the film yourself as beats and let `proofhouse render video ./my-film --formats 16x9` put it together. A beat is one moment: a picture underneath (a generated clip or image, a moving background, a solid colour, or a real recording of your product), what the voice says over it, and moving graphics on top. Each beat lasts as long as its words, or its `hold` in seconds, whichever is longer.

```json
{
  "music_file": "music.mp3",
  "voice": {"provider": "kokoro", "model": "kokoro-v1.0", "params": {"voice": "af_heart"}},
  "beats": [
    {"base": {"kind": "video", "file": "clip1.mp4"}, "say": "You say what you want.",
     "layers": [{"kind": "title", "text": "Say what you want.", "enter": "type", "at": "start + 0.2"}]},
    {"base": {"kind": "living"}, "phrases": ["Pick any model.", "From any provider."],
     "layers": [{"kind": "chips", "items": ["OpenAI", "Anthropic", "Ollama"], "at": "phrase 2"}],
     "sounds": [{"at": "phrase 2", "kind": "tick"}]},
    {"base": {"kind": "recording", "file": "app/recording.mp4", "frame": "phone", "speed": 1.5},
     "say": "And it really does the math."}
  ]
}
```

- **Pictures** (`base.kind`): `video`, `image`, `living` (a slowly moving background), `color`, and the two kinds of real footage, `capture` (a still of real output) and `recording` (a screen recording). Real footage sits in a `window`, `phone` or `plain` frame over a background, with `start` and `speed` to trim it.
- **Graphics** (`layers`): titles (typed, word by word, or sliding in), labels, chips, cards, panels, counters, a callout that spotlights one part of a recording (on footage that holds still, its `box` is in the footage's own pixels and is placed on the picture by itself; set `"map": "frame"` to give it in screen pixels instead, or `"map": "footage"` to insist, which stops with an error when the footage moves or is cropped), a pointer, a lower third, a terminal that types a command and prints its real output, pictures in pictures, wipes and connecting lines.
- **Timing**: a layer's `at` and `until` are seconds, or `start`, `end`, `phrase 2`, `phrase 2 end`, each with an optional `+ 0.5` or `- 0.5`. The voice is spoken one phrase at a time, so graphics land on the words.
- **Sound**: `whoosh`, `tick`, `click`, `pop`, `hit`, `riser` and `chime` are made on your machine. The music dips under the voice.
- **Extras**: a beat you left empty (no `layers`, still picture) gets the key words of its lines on screen so it never stands still. A beat you laid out yourself, and any recording or clip, gets nothing added. Set `"extras": "off"` on the film or on one beat to add nothing anywhere, or `"fill"` to also fill quiet stretches between your own graphics.
- **Cuts** between beats are picked for you (a wipe into real footage, a zoom out of it, quick whips when `energy` is `high`), or set `cut` to `cut`, `dissolve`, `whip`, `zoom`, `wipe` or `flash`.

The voice comes from any speech service that runs on your own machine, so a render spends nothing. A program on your machine is one entry in `PROOFHOUSE_HOME/media_providers.json` (add it with `proofhouse media add --from kokoro.json`): a `run` block with the command as a list of words, never one shell string, `{prompt}`, `{voice}` and `{out}` filled in for each phrase, plus the file type it writes:

```json
{"id": "kokoro", "name": "Kokoro (on this machine)", "kinds": ["speech"], "unit": "request",
 "run": {"command": ["uv", "run", "python", "speak.py", "{voice}", "{out}"], "stdin": "{prompt}", "ext": "wav"}}
```

The program runs without a shell. A bare name such as `uv` is looked up in the folders on PATH only, never in the folder you run from; otherwise give the program's full path. A filled-in word that starts with `-` is refused, because the program would read it as a switch, so send free text on `stdin`.

Every render is checked for length, frame size and sound, the captions must match the words, the film must never go 3 seconds with nothing happening, something must happen in most of its seconds, real recordings may fill at most a third of it, and the last spoken word must end before the film does. The command names each check that failed and exits 1; the record of every check is in `studio.json`. A render that failed a check is kept as `video-<shape>.failed.mp4`, never under the finished name, and is never delivered.

In vertical 9:16 the layout is spread down the taller frame: titles, labels, chips and counters are half again as large, boxes (cards, panels, terminals, pictures in pictures) grow to fill the width, cards wrap to two columns, and footage fills more of the width.

To make a recording of a web page or app, `proofhouse.recording.record_app(url, steps, out_folder)` drives a browser through steps (`click`, `hover`, `type`, `press`, `scroll`, `wait`) and saves `recording.mp4` with a `recording.json` that tells the film where the pointer clicked and what was typed. It needs the `record` extra (`uv sync --extra record`). Press `Tab` before a `scroll` step when a number box has focus, or the scroll wheel changes its value.

### Let an agent run on its own

```bash
proofhouse loop "make the tests pass" --in ./my-app --check "pytest -q" --allow-commands \
  --provider anthropic --model <model> --rounds 30 --max-cost-usd 5
proofhouse loop "when the build breaks, find out why and write it up in BUILD-NOTES.md" --in . \
  --watch "gh run list --limit 1" --every 10m --for 8h --allow-commands --provider ollama --model llama3
```

Each round, the agent sees the goal, the files in its folder, what happened in recent rounds, and the output of your check and watch commands. It reads files, writes files, and (only with `--allow-commands`) runs commands in that folder. It cannot touch anything outside the folder.

The loop stops when your `--check` command passes (with or without `--watch`), or when the agent says it is done (and the check, if any, passes). It also stops when `--rounds` or `--for` runs out, when the next call would cross the one spending limit, or when you press Ctrl-C. With `--watch` and `--every`, a look that finds nothing changed sends nothing and costs nothing. Every round is kept in `rounds.jsonl`, with `loop.json` for the totals. Key values and any secret-named environment value (anything with KEY, TOKEN, SECRET, PASSWORD, CREDENTIAL, AUTH, ... in the name) are blanked out of command output before it goes anywhere, and the agent's own `--allow-commands` runs get a minimal environment with no secret variables in it. Your own `--check` and `--watch` commands run without your keys too, because the agent can write a file the check runs and read a key back through it. If the check needs one variable, keep it by name with `--keep-env GH_TOKEN` (repeatable); its value is still blanked out of what the agent sees. The loop names the variables it held back. An address with a login in it (such as a database URL) counts as a secret whatever its name. One limit: a command the agent is allowed to run can still read files in your home folder.

`--protect PATTERN` (repeat it for more) names files the agent cannot change, such as the tests your check runs:

```bash
proofhouse loop "make the tests pass" --in ./my-app --check "pytest -q" --allow-commands --protect "tests/*" ...
```

A write to a protected file is refused. If a command the agent runs changes one anyway, the loop stops at once
without a pass, because the check can no longer be trusted. A bare folder name covers everything in it, and letter
case is ignored. With `--check` and no `--protect`, the loop says once that the agent could pass the check by
changing the files it reads. A command that runs past its time limit is stopped with everything it started.

### Your agent runs the loop; Proofhouse referees

When Cursor, Codex or another tool already writes and runs the work, Proofhouse does not call a model. It runs your check after each round, keeps the record, and tells you whether to stop.

```bash
proofhouse referee start "make the tests pass" --check "pytest -q" --folder ./my-app --out ./referee-run --allow-commands
proofhouse referee round ./referee-run --summary "fixed the failing test" --allow-commands
proofhouse referee status ./referee-run
```

`referee round` exits `0` when the check passes, `10` when you should keep going, and `11` when the round or time limit is up without a pass. The check needs `--allow-commands` on `start` and every `round`. The record folder must be new or empty and separate from the work folder. The check sees only a short list of basic system variables (such as PATH, TEMP and HOME), never one whose name looks like a key, token, secret or password, and its whole process tree is stopped on timeout. The record is a plain-file log, not tamper-proof: it refuses a changed check command, but the agent being refereed can still edit the folder, so treat it as a record to read, not a signed proof.

### Train a model on your data

```bash
proofhouse train data examples.jsonl --out brew-data --system "You are Brew's support agent."   # or a .csv of input,output
proofhouse train price openai <base-model> --usd-per-million <price>      # your price per million training tokens
proofhouse train start --service openai --model <base-model> --data brew-data --epochs 3 --suffix brew --max-cost-usd 20
proofhouse train start --service mlx-lm --model <hf-model> --data brew-data                      # LoRA on your own Mac, free
proofhouse train services                                                 # OpenAI, Together, MLX, and any you add
```

`train data` cleans your examples into `train.jsonl` and a held-out `valid.jsonl` (chat format; duplicates dropped; it warns under 10 examples). `train start` uploads them, starts the job and waits for it (`--no-wait` returns at once; `train status` checks later). It then prints the exact `proofhouse run` line for your trained model.

Before anything is uploaded, the most the job could bill is worked out: every byte of the data times the epochs, as training tokens, at the price you declared. If that is over `--max-cost-usd`, or there is no price, nothing is uploaded or started. Training on your own machine runs your command (MLX LoRA ships) and costs nothing. Any other service, online or local, is one template: `proofhouse train add --from service.json`.

### Add-ons

```bash
proofhouse addons install ./acme-pack        # a folder with addon.json: providers, media and training services, tools, make kinds
proofhouse addons list                       # every add-on, what it adds, and any that failed to load
proofhouse make "a launch thread for Brew" --kind tweet-thread --provider ollama --model llama3   # a kind the pack added
```

Other people's providers, media services, training services, tools to install into, and new `make` kinds plug in without changing Proofhouse. A pack is data only (`addon.json`, schema `proofhouse.addon/v1`), and nothing in it runs. A Python package can also provide an add-on through the `proofhouse.addons` entry point. Its function returns the same contents, and it is code you chose to install, running as you. Shipped entries load first, then add-ons, then your own, so your entry with the same id always wins. Every request an add-on adds still goes through the spending limit. A broken add-on is skipped and reported, never fatal.

### Put it where you work

```bash
proofhouse make "an agent that reviews pull requests for security issues" --kind agent --provider ollama --model llama3
proofhouse install agent make-*/review-bot.md --into claude                     # ~/.claude/agents/
proofhouse install rule house-style.md --into cursor --project .               # .cursor/rules/house-style.mdc
proofhouse install mcp files --into cursor --command npx --arg=-y --arg server-files   # ~/.cursor/mcp.json
proofhouse uninstall mcp files --from cursor                                     # removes only what Proofhouse wrote
proofhouse hosts list                                                            # Claude Code, Cursor, Codex, and any tool you add
```

Agents, rules and MCP servers go into Claude Code, Cursor and Codex. Any other tool is one entry in `PROOFHOUSE_HOME/hosts.json`. Proofhouse writes marked blocks into shared files (`CLAUDE.md`, `AGENTS.md`, `config.toml`) and single entries into `mcp.json`, and keeps a record and a copy of every file it changes. Installing twice changes nothing; uninstalling removes only what it wrote, and refuses if you edited it since unless you pass `--force`.

Every provider that speaks the OpenAI chat format works, known or not, cloud or local. Each run goes through the spending limit: it is refused before sending if its worst-case estimate is over `--max-cost-usd`, or if the model has no price (shipped, or declared by you). A model on your own machine costs nothing. Dollar figures are estimates, not your bill. See [providers](providers.md)(providers.md).
