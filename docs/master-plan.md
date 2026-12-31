# Proofhouse master plan

This is the one plan. If another document disagrees with it, this one wins. Keep it current: when the
owner changes direction, change this file in the same session.

## What the finished product does

You say what you want and pick any model from any provider. Proofhouse makes it, runs it, improves it
and delivers it where you work. It keeps every version and every result.

It makes:

- **Text and code:** prompts, agents, skills, rules, MCP servers (tool servers an AI app can call), and
  hooks (small programs an AI coding tool runs on events).
- **Media:** images, video, voice, music, and finished edited pieces.
- **Sites and apps:** websites, and apps for every platform: an installable web app (PWA), Windows,
  macOS and Linux desktop apps, iOS and Android apps, and any other platform added as data.
- **Loops** that run on their own within limits you set.
- **Fine-tuned and trained models.**
- **Multi-part launches** from one goal.

How it behaves everywhere:

- **Any provider, any model, any modality:** known or unknown, commercial or open source, cloud or local.
  Providers, media services, training services, deploy targets, coding-tool hosts and app platforms are
  data. Adding one is a line or an add-on, not a code change.
- **Nothing new is refused for being new.** A kind of thing Proofhouse has never made is researched by
  the chosen model and learned as an add-on kind. A model or AI workspace released after this list was
  written is found by `proofhouse models update`, which asks each provider for its models and reads the
  official release pages, then records what it found.
- **One front door:** the `proofhouse` command. The terminal is one way through it, not the only one:
  `proofhouse connect` puts the same door inside the AI app you already use (Claude Code, Cursor, Codex), so
  "Proofhouse, make me ..." in a chat runs the same interview and the same make (owner's point, 2026-11-12).
- **Every paid call goes through the spending limit** (`spend.send_within_ceiling`).
- **Make starts by working out what you mean (owner's correction, 2026-11-01).** The core of Proofhouse
  is writing prompts and other instructions for you, well. So for a prompt, skill, agent, rule or any other
  text kind, `make` first asks the questions it needs answered (the interview), then says back in plain
  words what it understood so you can correct it (the reverse prompt), then asks which AI tool or model the
  result is for. It writes for that tool: its file format and where the file lives (a rule is `CLAUDE.md`
  for Claude Code, `.cursor/rules/*.mdc` for Cursor, `AGENTS.md` for Codex; a skill is that tool's skill
  format) and that tool's own prompting habits. A tool or model it does not know is researched and
  learned, never refused. Scripts and AI apps answer from a file (`--answers`, `--for`) instead.
- **Every make runs the same loop:** (for text kinds, interview first), write, try it for real, judge,
  revise, keep every version.
- **Checks and comparing versions are one feature of the record,** not the product.

## Where it stands

| Area | State |
|------|-------|
| Run any prompt on any provider; compare many models on one job | works |
| Make prompts, skills, agents, copy | works (host mode: examples for prompt, copy, app, rule, agent, skill, hook, site, mcp) |
| Interview first for text kinds: asks its questions, says back what it understood, asks which AI tool or model it is for, then makes it in that tool's format and tries it there when it can | works (terminal or an answers file; an unknown tool is researched, not refused) |
| Interview first for sites, apps and launches: where it will be published or which platforms, a few questions, a say-back, then build and check against the answers | works (terminal or an answers file; a launch asks shared questions once, then per part) |
| Every run asks: with no terminal and no `--for`, a make or launch stops with its questions (which tool, model or place first) and exit code 9, then goes on from `--answers`; the record says who answered (terminal, answers file, launch, or none when called from code) | works |
| Media through the same front door: `make --kind video\|image\|voice\|music` (and add-on media kinds) asks first, picks the service and model from the media list (local programs included; an unknown one is learned), then plans, renders, checks, judges and re-plans, keeps every version and delivers the best one in the shapes asked for; video goes through the beat-film engine | works (the judge reads the plan and the file checks; it does not see or hear the result itself) |
| Make rules, MCP servers, hooks (each one tried for real before delivery) | works |
| Make websites and put them online (Netlify, Vercel, Cloudflare, Surge, or any target added) | works |
| Make apps for every platform | works; native builds proven on all six platforms ([run](https://github.com/KM-it-ops/Proofhouse/actions/runs/39161715167)) |
| Images, video, voice, music; full video engine (generated clips, images, voice, music, editing, render) | works |
| Multi-part launch from one goal | works |
| Install agents, rules and MCP servers into Claude Code, Cursor, Codex, or any tool added | works |
| Loops that run on their own within limits | works |
| Train and fine-tune models (online services or on your own machine) | works |
| Add-ons that add providers, services, tools and make kinds | works |
| Learn a kind it does not know instead of refusing it | works |
| Learn an app platform, coding-tool host, deploy target, media or training service it does not know | works; each is saved unapproved and does nothing until `proofhouse addons approve learned <id>` |
| Keep the model and AI-workspace list current (`proofhouse models update`) | works; list checked against official pages 2026-10-18 |
| Project scan | works |
| Evidence record: sealed benchmarks, type-strict rubric scoring, strict JSON inputs, required requirement coverage | works (four old defects fixed 2026-10-16) |
| Proofhouse inside the AI app you already use: `proofhouse connect` hooks it into Claude Code, Cursor and Codex, and a chat runs the whole make with no terminal (`proofhouse mcp`) | works offline (tested over the protocol with recorded answers; `connect` has not been run for real on the owner's machine yet; images, video, voice and music are not in the chat tools yet) |
| First minute: a start screen for a bare `proofhouse`, and `proofhouse demo make` replaying a whole make with no key | works |

### Consolidation 108 (2026-11-13)

Three AI models each drafted a hardening pull request against the same commit of main (#105 Mistral Vibe,
#106 Codex, #107 Gemini). Branch `consolidate-108` keeps the best of each and adds what all three left out.
It is local only: not pushed, no pull request, and #105 to #107 are still open, until the owner says so.

- **Kept from the drafts:** one shared module for secrets (`scrub.py`), the loop's cleaned environment for the
  agent's own commands, the bridge token (the two designs merged: always needed, never printed, never on the
  command line), no redirects when sending, safe file names in the site check, an unreadable add-ons folder
  reported and not a crash, a start limit for the capture browser.
- **Repaired:** a failed built-in check now blocks the early stop but not the delivery (106 delivered nothing
  after one failed check); the no-redirect sender sits behind one named function (106's version sent two tests
  to the real network); link tests skip only off CI (107 skipped them everywhere).
- **Dropped:** 107's reading an unreadable settings file as an empty one, and its PowerShell voice probe.
  The browser's `--no-sandbox` was on main already; 108 turns the sandbox back on unless
  `PROOFHOUSE_BROWSER_NO_SANDBOX=1`.
- **Final review:** one independent security pass at the end. Fixed: a loop's check and watch run without your
  keys unless kept by name (`--keep-env`), addresses with a login count as secrets, model names are checked
  before the bridge starts an agent, the token file is private on Windows, the chat tools refuse folders they
  did not make and never confirm an unseen say-back.
- **A better core:** ranked questions, blank answers turned into stated choices, a say-back that is never
  confirmed unseen, a judge that marks each asked-for item met or not met, closing lines that say what was met,
  `--max-output-tokens`, and writing guides for Cursor (skill, agent), Codex (skill, prompt) and Claude Code
  (prompt), each from the tool's own documentation. A Codex agent and a Cursor prompt have no official page, so
  they stay on the research path.
- **Winning users:** the start screen, `demo make`, a missing-key message for each shell, the chat tools and
  `connect`, and a README that leads with the interview.
- **Money and commands:** `loop --protect`, a paid reply with zero tokens charged the worst case, the bridge's
  limit of 4 at once, and publishing that runs the tests and refuses a commit not on main.

### Apps in detail

`proofhouse make --kind app` makes one shared web app, then wraps it for each platform listed in
`app_platforms.json` (shipped list plus your own in `~/.proofhouse/app_platforms.json`). Each platform
says what the model writes, what is checked, and how it is built.

| Platform | Made with | Checked offline | Built (with `--allow-commands`) |
|----------|-----------|-----------------|--------------------------------|
| Installable web app (PWA) | manifest, icon, service worker | manifest linked, icon exists, worker exists and registered, page opens in a browser | nothing to build |
| Windows, macOS, Linux | Tauri v2 around the web app in `www/` | required files, JSON keys | setup (`npm install`, `tauri icon`), then `tauri build` on a matching machine; the output path comes from the app's own `mainBinaryName` and `productName`, and the build fails if that file is missing or unchanged |
| iOS, Android | Capacitor around the web app in `www/`; native projects made by `cap add`, not by the model | required files, JSON keys | setup (`npm install`, `cap add`), then an unsigned simulator `xcodebuild` (iOS) or `gradlew assembleDebug` (Android); no signing needed, and the build fails if the app file is missing |

A fixed sample app (`samples/native_build/`) builds on every platform with no model and no keys:
`scripts/native_build_sample.py <platform>` locally, or the `native-builds` workflow on GitHub's machines
([first green run](https://github.com/KM-it-ops/Proofhouse/actions/runs/39157949115)). Signed release builds for the app stores are not covered.

### How far each part has been proved (updated 2026-10-29)

"Works" above means the offline tests pass. Three levels are kept apart, because they are not the same:
tested offline (recorded answers, no network), run live once (a real model on the owner's machine, files
opened and checked), and shown to a stranger (not done yet; it waits on the owner's tester).

| Part | Offline tests | Run live once (2026-10-29, logged-in coding agent, paid spend $0) | Shown to a stranger |
|------|---------------|-------------------------------------------------------------------|---------------------|
| Prompt, skill, agent, rule | yes | prompt 8/10; skill 10/10; agent 10/10; rule 10/10 with 3 of 3 checks | no |
| MCP server | yes | 9/10 after two rounds, but 0 of 1 checks passed; one still to fix | no |
| Hook | yes | first runs failed the event-name check three times; fixed test-first (the writer is now told every allowed event); re-run 7/10 with 1 of 1 checks | no |
| Website | yes | 6/10, 7 of 7 checks, opened and shot on desktop and phone; a real Vercel deploy answered HTTP 200 | no |
| App | yes | 4/10, 46 of 52 checks passed | no |
| Launch (site, copy, prompt from one goal) | yes | site 8/10, copy 8/10, prompt 10/10 | no |
| Site and app asking first (step 7a) | yes | run live 2026-11-02 through the agent bridge, answered from files: site for Netlify 9/10, 7 of 7 checks; app for PWA only 8/10, 22 of 23 checks (the one left is "nothing to build"); the answers show up in both | no |
| Every run asks (step 7b) | yes | run live 2026-11-02 through the agent bridge with no terminal: paused three times with exit 9 (which tool, then 14 questions, then the say-back), then made a Claude Code skill from the answers file, 6/10, $0 over 12 calls; the record says "answers file" | no |
| Media through the front door (step 7c) | yes | run live 2026-11-02 through the agent bridge with local programs only (a card painter standing in for an image service, Windows speech for voice), paid spend $0: a voice piece paused with 14 questions, then made 3 versions, best 8/10, delivered as wav and mp3 (8.8 s of real speech); a 12-second video paused with 15 questions, then made 3 versions re-planned from the judge, best 6/10 with 8 of 8 checks, delivered as a 1920x1080 mp4 of 12.3 s with sound | no |
| Loop | yes | broken code fixed in 2 rounds, 4 of 4 tests pass, run again by hand | no |
| Video engine | yes | two finished films with voice, music and burned-in captions, in three shapes (60 s and 45 s) | no |
| Another provider (the Claude and Grok agent bridges, Ollama) | yes | not run live | no |
| Paid image, voice, music and video services; training start; learning an unknown kind; model-list update | yes | not run live (spend limit 0, no keys) | no |

Notes from that run: the film's music is a locally built bed, because the Gemini music attempt failed twice.
Since then (`feat/video-finishing`, now on main through #100): the engine itself now dissolves between shots, fades the film in and out,
cleans the voice, dips the music under it and levels the mix to -16 LUFS. That polish used to exist only in the example scripts.
Tested on a short local film (no model calls, $0). Still not done in the video engine: the voice and music still come only from a
service or a file you give (nothing is made locally when you have neither), and shots are not timed to the spoken words.
Since then (`feat/video-motion`, now on main through #100): films can be written beat by beat, each beat timed to its spoken words, with
moving graphics, sound effects, picked cuts and real screen recordings (at most a third of the film); the voice can come from a
program on your own machine (Kokoro), so a film costs $0. Still not done: recordings have no `proofhouse` command yet
(only `proofhouse.recording`). Music and the 9:16 layout were done later, in step 8.
The agent bridge (`proofhouse agent-server`) was added in this run; its API entry is in the OpenAPI fixture.

## Build order

1. Rules, MCP servers and hooks as make kinds. Done.
2. Apps for every platform as one make kind. Done, including native builds on all six platforms.
3. Next, as units (approved 2026-10-17). Each unit runs in its own session and branch. Claude writes
   the failing test first and judges the result; Cursor, Codex or agy runs the edit-test loop, and a
   tool from a different company checks each diff.
   - **U0, tidy-up.** Land the answer key below, stop add-ons from claiming the built-in kind names
     rule, mcp and hook (the way `app` already is), and delete stale branches. Done (PRs 65, 66),
     except deciding the `join/evidence-workflow` branch.
   - **U1, run compiled artifacts on every provider,** not only OpenAI-compatible ones (completion
     criterion 1, [audit](assurance/2026-10-16-completion-criteria.md)). A requirement a provider
     cannot carry stops the run before sending. Codex loop, agy check, one Opus security pass. Done (PR 68).
   - **U2, `proofhouse "<goal>"` picks the right kind of thing to make.** Done (PR 69). A model, when one is set up, is
     the main picker; better built-in rules pick otherwise. The built-in rules now pick correctly on all 32
     goals of the approved answer key, [overseer-test-set.md](overseer-test-set.md), but they were fitted to
     those 32: on a separate set of 30 goals they never saw they pick correctly on 15. So the test asks for
     at least 24 of 32. Cursor loop, Codex check.
   - **U3, native app builds on real machines.** Done (PR 70). A fixed sample app builds on Windows here
     and on Linux, macOS, iOS and Android in a GitHub Actions job. The iOS build gets an output path
     to check, and coarse file timestamps stop causing false failures. One Opus security pass.
   - **U4, the dashboard works by keyboard, at phone width and with reduced motion** (completion
     criterion 9). The tests must fail on three copies broken on purpose. Cursor loop, Codex check.
     Done (PR 67).
   - **U5, final gate.** Review and fixes done (2026-10-18): a fresh full review of main at f939f95 found
     two wrong behaviours and four safeguards no test checked; all six are fixed or tested. New
     statement: [assurance/2026-10-18-completion-criteria.md](assurance/2026-10-18-completion-criteria.md).
     Still open: a try by a fresh user (criterion 6). The v0.9.0 tag and the GitHub releases for
     0.8.0 and 0.9.0 were made on 2026-10-25, and 0.9.1 (the first release with the PyPI README) was
     tagged, released and published to PyPI the same day: `pip install proofhouse`.
   - **0.9.0 prepared (2026-10-23).** Version set, CHANGELOG closed, package built and checked, not
     published. Tagged `v0.9.0` and released on GitHub 2026-10-25. Statement:
     [assurance/2026-10-23-completion-criteria.md](assurance/2026-10-23-completion-criteria.md).
4. Owner's corrections (2026-10-18). Done: a kind Proofhouse does not know is researched and learned, not
   refused; the model list keeps itself current (`proofhouse models update`) and now has GPT-6.1, GPT-6,
   Claude Opus/Sonnet/Haiku 5.5, Gemini 4 Argon, Grok 4.7 and Grok Bot; the send address is checked
   against the provider's host last; one run reads the providers file once.
   - **U8, learn the other lists too.** Done (2026-10-23). An app platform, coding-tool host, deploy
     target, media service or training service Proofhouse does not know is researched by the chosen
     model and learned, from the command line as well as the Python API. A learned entry is saved
     unapproved: until the owner runs `proofhouse addons approve learned <id>`, it sends, runs and
     writes nothing, and shows exactly what it would do. Learned addresses must be https on a public
     host, and the key never leaves that host; learned file paths stay inside the home folder.
     `proofhouse generate image|video|speech|music` now reaches media from the command line. Cursor
     and Codex built and fixed it; agy, Codex, Cursor and two Opus security passes checked each round.

5. **Host mode (owner's correction, 2026-10-25): works for anyone, with no API key.** `make` today needs a
   provider key, so a person who only has an AI app or a monthly plan (Cursor, Codex, Gemini CLI, Grok CLI,
   Claude Code) cannot use it. In host mode the AI app they already use is the writer and the judge, using its
   own model, and Proofhouse is the referee, the assembler and the recorder. No key, no setup beyond
   installing the package and one skill. Version 0.10.3 is published (see the CHANGELOG).
   - `proofhouse check <kind> <folder>` runs the same real-world checks `make` runs (site opened like a
     visitor; MCP server answers `initialize` and `tools/list`; hook run on a sample event; rule installed and
     removed on every tool; skill and agent files accepted by the installers) and prints pass or fail.
   - `proofhouse record` saves each version the agent writes, with its checks and the agent's own score, and
     delivers the best one in exactly the layout `make` uses (`v1/`, `v2/`, `record.json`, `site/`, `mcp/`...).
   - `proofhouse render video` assembles a finished video from a script and the shots, voice and music the
     agent supplies (FFmpeg, 16:9, 9:16, 1:1, captions, length and sound checks), with no paid call.
   - A skill (`skills/proofhouse-host`) teaches the agent the loop: write, check, revise, record.
   - Second-agent judge: `record --judge NAME --judge-score N` keeps another agent's score (the judge must
     differ from the writer) and ranks judged rounds above self-scored ones. Still advice, not proof. Any
     paid media service still goes through the spending limit.
   - Quality checks in `check`: word counts, filler and vague-claim scan, a concrete detail, launch parts that
     repeat each other, and site readability (contrast, text size, one heading, image alt, page title).
   - `render video` can take a local voice file and a generated music file. Both Tidewatch videos (the
     3-format promo and the 30 s film) are built from recorded screen footage of an app prototype, two
     Gemini-generated clips (free allowance), a local Kokoro voice and numpy-made music. Limits: only two
     10 s clips at 720p shared by both videos, the app is an HTML prototype, nobody has listened to the
     audio yet, and the scores are the writer's own.
   - `proofhouse compare "job" --entry LABEL=file ...` puts saved answers from any agents side by side
     (`side-by-side.html` plus `compare.json`), with optional scores and notes, no model call.
   - `proofhouse referee start|round|status` lets the agent run its own improve loop while Proofhouse runs
     the agent's check after each round, enforces the round and time limits, and keeps `loop.json` and
     `rounds.jsonl`. The check runs with secret-named variables removed. The record is a plain log, not
     tamper-proof, and two rounds at once are not locked.
   - `proofhouse check|record launch` covers a multi-part launch from one goal: each part is checked as its
     own kind (video parts structurally only), shared names must appear in every text part, every fact in at
     least one, and avoid-words nowhere; record delivers every part plus a generated README.
   - Examples built by Cursor, Codex and Grok with no key: `examples/host-mode/` has one per kind, plus
     `compare`, `loop` (a 40-test markdown converter) and `launch` with their records. `install`, `deploy`
     and `train` each have a proof script and its saved output: install and uninstall on a throwaway folder,
     deploy as a dry run with the network switched off, and training data prepared and checked with no
     model trained or paid for. The compare scores
     (Claude as judge) and the launch score (Codex, blind: 5/10, weakest part the video script) come from
     an agent that did not write the work; the rest are the writers' own advice.
   - Stage 2 status (updated 2026-10-26; PR #85 is merged, see below). Eleven one-goal sessions
     ran; their work sat on separate branches (the fix branches are now merged, see below):
     - Proved by hand: install, deploy and train examples pass 4 of 5 claims; the README now says what each
       check does not prove (`caababc`). The example site, the call-MCP server and both videos work
       for real (videos play to the end, sound is present).
     - Fixes on their own branches: record keeps each version's agent (`8953149`); the example MCP server
       answers garbage input with -32700 (`0ace81b`); a test for `caption_style` (`cd56c24`); a fix for
       absolute paths in record output (`992ccfe` test, `1d98d93` fix; full suite 2385 passed, 51 skipped; the install
       help now uses a `<this-folder>` placeholder plus a new `INSTALL-HOOK.txt`; committed examples not regenerated).
     - Other-agent repeat: Codex redid the `prompt` example, check and record pass (`5a20791`).
     - Independent Codex score: promo 6/10, film 6/10 (the film's own score was 8). Codex saw frames and
       text only, so voice, music and motion are still unjudged. A person must listen.
     - `_pick_best` fix approved and built: judged ties go to the later version (`a7d8d40` on
       `claude/stage2-pick-best-tie`; 79 passed, 4 skipped, all 14 records unchanged).
     - `tests/test_native_build_sample.py` failed only under bare `pytest`; fixed by `pythonpath = ["src", "."]`
       in `pyproject.toml`.
     - Full suite on c6163dc (before any fix branch): 2385 passed, 50 skipped (all Windows limits), 0 failed,
       0 errors; `tests/test_native_build_sample.py` left out (needs the one-line `pyproject.toml` fix).
     - Film replaced (2026-10-26, `e494cfc`, local, not pushed): `video/final-premium.mp4` is a 48.8 s,
       1920x1080 film with a new script and a new local voice (no paid calls); the old 30 s `final.mp4` is kept.
       `video-record` and the Codex 6/10 score still describe the old 30 s film. Boss watched and listened to the
       new film and accepted it as is (voice, pacing, music, visuals frozen). The 24 s launch promo is on hold.
     - Merged locally into `feat/host-mode` (2026-10-26, nothing pushed, no conflicts): `a7d8d40`, `cd56c24`,
       `0ace81b`, `8953149`, `992ccfe` + `1d98d93`, plus `db942a4` (`pythonpath = ["src", "."]`, so
       `tests/test_native_build_sample.py` collects under bare `pytest`; its 5 tests pass). Not merged: the two
       Codex branches (`5a20791` repeat, `1d1f922` scores).
     - Full suite on c58b62f (bare `uv run pytest -q -p no:cacheprovider`, native test included): 2416 passed,
       50 skipped, 1 deselected, 0 failed, 0 errors.
     - "Not measured" counted as passed: fixed in the browser check (`f92bb83`, `sitecheck.py`) and the site
       total (`c58b62f`, `make.py`). A sweep of `src/proofhouse` found no other place. Still by design: a site
       checked without `--allow-commands` is saved as `"passed": true` and the count of checks that did not run
       is printed with `--json` only (`host.py` `_check_rows_pass_exit`). This was settled later: such checks are now saved as "not measured" (`7fce0a9`, below).
     - Limits audit (read only): the spend gate, most `--allow-commands` refusals and the install/deploy
       refusals have tests that fail if the limit is removed. No such test for: the referee's per-check time
       stop and its round/time settings; most secret-looking names (only `TOKEN` is proved removed, and the
       build list in `app_platforms.py` lacks `DATABASE_URL` and `CONNECTION_STRING`); render video failing on
       length, sound or frame size; `check hook` refusing without the flag; train's 1-50 epochs and same-host
       address rule. Boss chose all of them; they are done (`02f74b3`, below).
     - Checked by the new coordinator (2026-10-26, read-only): both Codex score files judge the old 30 s
       `film/final.mp4` (version 3) and the rebuilt 24 s promo, from 12 frames each, so they say nothing about the
       48.8 s film; the record-paths test diff (`992ccfe`) asserts the `<this-folder>` placeholder and that no
       machine path appears. Not re-checked: the 2409-passed suite figure, the earlier site/MCP/video proof reports.
     - Final examples table written (`examples/host-mode/README.md`, 16 rows, from the records and READMEs; the
       launch record's `site` part shows `failed` only because its browser check was not measured; the label
       is fixed in `host_launch.py` (now "not measured"), and the committed README was corrected by hand, not re-recorded; a later `check launch examples/host-mode/launch --allow-commands` passed all 36 checks, browser included, and is not saved in the record).
     - Final independent review (Opus, 2026-10-26, code diff vs main, read only): 7 findings, 4 proved by
       failing tests. High: `record launch` deletes and overwrites folders outside `--out` through an
       unchecked part `id` ("../x", absolute path, drive name; `host_launch.py` `_deliver_part`). Medium: a
       drive name such as "C:" in a record's `delivered` list wipes the saved versions (`host.py`
       `_clear_delivery`); the referee's cleaned environment is a deny list, so names like `GH_PAT` and
       `POSTGRES_URL` reach the check and are not redacted (builds use an allow list); the browser
       "no JavaScript errors" check passes when the browser never loaded the page (`sitecheck.py`); `record`
       prints nothing and returns 0 when the recorded version failed. Low: empty `facts` and empty shared
       names count as passed in launch checks; `compare` labels "a:b" and "a/b" save to the same file.
       The four proved findings are fixed, each with its failing test (`c0e5ec7` launch part ids, `394318c`
       referee allow list, `1efb23f` browser that exits with an error is "not measured", `e8535a7` only
       direct children of `--out` are cleared). Full suite after the fixes: 2421 passed, 50 skipped,
       1 deselected. The other three are fixed too, each with its failing test (`c8c907e` `record` says so and
       exits 1 when the version failed its checks, `0e09c4e` empty facts, avoid words and text-less shared
       names are not a pass, `bd8ba27` compare labels that clean to one name get their own file). Full suite
       after all seven: 2425 passed, 50 skipped, 1 deselected.
     - PR #85 merged into `main` (`a99773a`). The rest of Stage 2 is on `feat/finish-master-plan`
       (local, not pushed):
       - Checks that did not run are saved as "not measured", never as passed; `check` and `record` exit 3
         when nothing failed but something was not measured (`7fce0a9`).
       - The Codex repeat of the `prompt` example is merged (`e4ead31`); the branch with its scores
         (`1d1f922`) is left unmerged on purpose.
       - Limit tests, all of them (`02f74b3`): referee rounds, time and per-check timeout; build secret
         names; render video finished-file checks; hooks and MCP servers not started without
         `--allow-commands`; train epochs and model names that try to leave the service's host. Each
         limit was removed once by a script and a test caught every removal. Three real bugs found and
         fixed: `render video` returned 0 when the finished file had the wrong length, size or sound; the
         referee accepted `--for 0`; the build's secret-name list missed `DATABASE_URL` and
         `CONNECTION_STRING`.
       - Re-recorded with a score from an agent that did not write them (`62d13fc`): `mcp-record` version 3
         is the current server (Codex ran it: 7/10; it accepts a wrong JSON-RPC version and the install
         steps are unclear); `video-record` version 4 is the 48.8 s film, unchanged (Codex 7/10 from 16
         frames, the script and loudness; it cannot hear sound).
       - Housekeeping: merged worktrees removed (one locked folder, `.claude/worktrees/ok-none-sweep-266dd5`,
         could not be deleted while in use). The zod alert is closed: an npm override forces zod 4.6.6
         under Remotion, and the film re-renders with it (`2ce7084`).
     - Known issues, closed 2026-10-27: the desktop browser timeout no longer reproduces and reports
       "not measured" if it does; a screenshot at the wrong width (the Edge issue) is now "not measured",
       not passed (`61d1056`); the delegate run-ID collision is in the delegate tool, not Proofhouse.
   - **Stage 3, hard cases.** Two creative, hard cases for every one of the 39 `proofhouse` commands: the
     unusual but realistic use most likely to break each one (odd paths and names, empty, huge or wrong
     files, conflicting flags, bad numbers, repeat runs, half-finished earlier runs). The runner itself
     refuses absolute or parent paths, so folder-escape attempts are not among the 78. Each case states what should happen before it runs. They run offline with no keys and no
     money, each in its own throwaway folder (`scripts/stage3_hard_cases.py`). The results, with what
     broke, what held and what each cost, are in [stage3/hard-cases.md](stage3/hard-cases.md). Every real
     break is fixed with its failing test first.
     - Status: DONE. 82 cases across all 41 commands: 82 held, 0 broke, $0 spent. The first run broke 18; 9 were real defects, now fixed test-first (4e04676, d338472, d530ff4), 9 were wrong expectations. Findings in [stage3/findings.md](stage3/findings.md). Independent end review (Codex) done; its fixes are in the same findings file.

6. **Interview first (owner's correction, 2026-11-01).** Since `make` became the front door (PR #57) it wrote
   from one sentence, asked nothing and wrote for no tool in particular. That dropped the core of the
   product. `make` for text kinds (prompt, skill, agent, rule, copy, MCP server, hook, and add-on or learned
   kinds) now starts with the existing question engine (the framework's `generateQuestions`, used by
   `proofhouse case`), not a second one:
   - **Interview:** the questions for this request, asked one at a time on a terminal (pick a number, type
     an answer, or press Enter to let the model decide); follow-up questions appear only when an earlier
     answer calls for them.
   - **Say-back:** a short plain summary of what it understood; you accept it or correct it, and the
     correction is folded in.
   - **Target tool:** which AI tool or model the result is for (`--for`, or asked). Known tools come from the
     coding-tool host list (`hosts.json`), which now also carries how each tool wants a rule, skill, agent
     or prompt written; known models come from the model list. Anything else is researched by the writing
     model and saved like other learned entries. The writer, the judge and the reviser all see the answers,
     the agreed summary and the target's format and habits.
   - **Delivery for the target:** the rule, skill or agent comes out in that tool's format and the install
     line names that tool. When the target can be reached as a provider (for example the free agent bridge
     `agent-claude`), each version is also tried on it (`--try-on`); otherwise the record says it was not.
   - **Scripts and AI apps:** with no terminal and `--for` given, `make` writes the questions and an answers template into the
     folder and stops; running it again with `--answers` continues. Everything asked and answered is kept in
     `record.json`.
7. **Every make, every kind, the same way (owner's direction, 2026-11-02).** Step 6 covered text kinds only.
   Three gaps are left, each fixed in its own branch and pull request:
   - **7a. Sites, apps and launches ask first.** Today they go straight to building (`make.py`
     `interviewing` leaves out site and app; the CLI never builds an interviewer for them; `launch` has none).
     They get the same interview, say-back and target question. Here the target is where it will live and
     run: a deploy target for a site, the platforms for an app, and for a launch each part's target. The
     answers and agreed summary feed the writer, the existing build-and-check loop and the judge, and the
     result is scored against them. For a launch, one interview covers the goal and only the questions
     specific to a part are asked per part.
     **Done (branch `feat/make-interview-site-app`).** A site is asked where it will be published (the
     deploy list), an app which platforms (`app_platforms.json`; `--platform` answers it), and a launch
     asks the shared questions once and then each part only its own. An unknown place is learned, not
     refused; a learned platform still needs `proofhouse addons approve learned <id>` before anything is
     built for it, because platforms carry build commands. Pause and resume work through `--answers`.
   - **7b. Every run asks.** A run with no terminal and no `--for` now pauses like any other: it writes the
     questions, including which tool or model it is for, into the folder with an answers template and
     stops. It no longer prints a tip and makes the thing blind. `--answers` resumes and `--preset` fills
     answers ahead. Nothing goes round the interview without saying so in the record.
     **Done (branch `feat/make-always-asks`).** Every paused make or launch exits 9, so a script can tell
     "waiting for answers" from "made". `record.json` has `interview_from`.
   - **7c. Media through the same front door.** `make --kind video|image|voice|music` (and any media kind
     learned or added as data) runs the full loop: interview (purpose, audience, length, look, voice, music,
     where it will be shown), say-back, target (which service and model, any provider in
     `media_providers.json`, local programs included; an unknown one is learned, not refused), make, check,
     judge, improve, keep every version, deliver in the shapes asked for. Video builds on the beat-film
     engine in PR #96 (`feat/video-motion`) rather than beside it. `generate` stays as the one-shot
     command. Every paid call goes through the spending limit.
     **Done (branch `feat/make-media`, on top of PR #96 and 7b).** Each version's plan is kept in
     `v<n>/plan.json` and only the best version that passed every check is delivered into `delivered/`.
     The record says what the judge was sent (`judging`, and `judged_on` per version). image, voice and music are now
     reserved kinds, so a learned kit or add-on cannot take them over. A paused run prints a command to
     run again that keeps the length, shapes and other choices given. A film missing a shape it was asked
     for fails its checks; a studio stopped by the spending limit stops the whole make; a shape that could
     not be delivered is named (`undelivered`) and the run exits 7. A launch's video part is now
     interviewed and made through this same loop. Still open: a kind nobody taught
     (such as "podcast") is not learned as a media kind yet.
8. **The full video engine behind `make --kind video`** (branch `feat/video-engine`). One goal: a film
   with pictures, voice, music, sound and editing comes out of the front door on any machine, at $0 with
   local programs and at full quality with any paid service, and the judge looks at it before scoring.
   - **8a. $0 makers ship as data.** A music bed maker (`local-music`, made from scratch in Python: chords,
     bass, pads and drums picked from the mood words) and a local voice (`local-voice`: the speech engine
     this machine already has, such as Windows speech, macOS `say`, espeak-ng, Piper or Kokoro) ship as
     entries in the media list. A run entry may start the Python that runs Proofhouse (`@python`).
   - **8b. Gaps filled, never failed.** A film with words and no voice service named gets the local voice; a
     film with no music service gets the local bed; a film with no picture service gets pictures made on this
     machine (`local-images`). The record names what stood in.
   - **8c. The judge looks and listens.** Each version's judge gets frames from the film (a contact sheet),
     the picture itself for an image, and measured sound facts (loudness, how much of the film has voice,
     music and silence). The spending limit counts each picture at a fixed worst case. A model that cannot
     take pictures is asked again with words only, and the record says exactly what the judge saw and heard.
     **Done.** The judge is sent a smaller copy of an image, or a 4 x 3 contact sheet of twelve moments
     from a film, as an inline picture through the spend gate (each counted as 32,768 tokens, at most 1024 px
     a side). For sound it reads measured loudness, peak, length and the share that is silent; telling
     voice from music is not measured yet. Each version's `judged_on` keeps the picture sent, the sound
     facts, why it judged from words alone when it did, and what the model said it saw (its own claim).
   - **8d. Finishing.** The voice must fit the film (no words cut off), a film that fails a check is not
     left behind as if it were finished, beat films lay out properly in 9:16, and a callout over a
     recording finds its place by itself.
     **Done.** When the voice runs long, the shots are lengthened a second at a time (the busiest first)
     and the record says so; a beat film checks that its last word ends before the film does. A render
     with a failed check is renamed `video-<shape>.failed.mp4` and never delivered. In 9:16 the words are
     half again as large, boxes widen, cards wrap to two columns and the layout spreads down the frame.
     A callout or pointer on footage that holds still is given in the footage's own pixels and placed by
     itself. The lower-third plate, the callout's label and the words inside cards, panels and terminals
     are enlarged in 9:16 too (`text_scale`).
   - **8e. Front door details.** The interview record names `--for` and presets correctly, and
     `docs/usage.md` covers the media interview and exit 9.
     **Done.** `interview_from` names the answers file, the terminal, a launch or the caller, and the flag
     that named the tool (`--for`, `--platform` or the service flags); the record keeps `interview_preset`.
     A media part made inside a launch now records "launch", as text parts already did.
   - **8f. A free film made end to end.** A whole film made at a $0 limit with a free local model and the
     local picture program, with every weakness the run showed fixed rather than worked around.
     **Done.** A $0 limit runs free local models, and the model is asked for JSON only. A film fits the
     length asked for, and beats with no layers still move. The picture service is never the film's subject:
     the plan and script writers and the judge are told only what each tool makes, never its name.
     The interview asks each question once, gives each one its own id, and never asks what the command
     already set (length, shapes, the services the flags name, even when an answers file is given); a
     question about a length or shape the command set is dropped even when the model asks it anyway.
     A layer time or beat pace (energy, cut) the script writer never fixes plays at its default instead of
     losing the film.
     When the script has several problems, the writer is told all of them at once.
     Stray text in a script's beats is named to the writer, and left out if it stays. A script that is still
     too long after its fixes keeps its opening and close and cuts middle beats to fit, and the record names
     each cut. The plan and the judge are asked for JSON; a plan with no prompt is asked for once more, and
     its reply is kept if it still has none. A model that refuses a picture is not sent one again.
     A number the writer gives as text ("500") is read as that number, and a model on this machine is
     waited for up to 600 seconds (120 elsewhere), since a CPU model is slow but never billed. A shape
     question in plain words ("wide, tall or square?") is dropped like "16:9?" when the command set the shapes.
     Runs on 2026-11-04: llama3.2 plus the local picture program made the 10-second film at $0 each time.
     After the last fixes, all three versions were made with none lost (9 calls); llama3.2 cannot see
     pictures, so it judged on the words alone, and the record says so.
     Fixes after the run from main (2026-11-04): a picture laid over a beat can be asked for by prompt and is
     made like the beat's own picture, and an overlay the engine still cannot draw after the writer's fixes
     is left out (and named) instead of losing the version. Free pictures ship as data (`local-images`):
     a real image model run on this machine when the `local-images` extra is installed (Stable Diffusion
     Turbo by default, any diffusers model by id), and otherwise generated art from the prompt's colour and
     mood words, with no words drawn. A film with no picture service gets it as a stand-in, and the record
     says so.
   - **8g. Quick local films.** No step of a film waits minutes on a model on this machine.
     **Started.** llama.cpp (`llama-server`) is the first local engine `proofhouse setup` suggests, started with
     room for a film script (`-c 16384`) and thinking off (`--reasoning-budget 0`); Ollama, LM Studio and vLLM
     still work. Run on 2026-11-07 with LFM2.5-8B-A1B on the Vulkan build: every model step took under 80 s and
     the judge gave 9/10, at $0. `--judge PROVIDER/MODEL` now lets a model that sees pictures judge while the
     quick text model writes; Qwen3-VL-4B on this PC reads 140 and writes 10 tokens a second. Still to do: a
     whole film judged by it, and making the pictures and the final render, which still take the whole run past
     5 minutes.
     **Measured 2026-11-07, one model for everything** (Qwen3-VL-4B Q4_K_M, plain `-c 8192 --jinja`; the
     quantised-cache flags hang on this build). The film was written, judged and rendered on this PC at $0,
     and the judge looked at the pictures: it gave 0/10 because the pictures showed factory scenes, not the
     terminal the brief asked for. That is a fair verdict, so the plan is still not met. Steps over 5 minutes:
     the script writer (three tries of 276, 321 and 317 s; the whole script is 4 to 6 thousand tokens at about
     7 a second, and each fix round sends it all again), the voice (40 clips, about 15 s each, 10 minutes), and
     the pictures (made by hand through Gemini in the browser, about 19 minutes for 10). Under 5 minutes: music
     (seconds), final render (about 4 minutes), judge (about 12 s). Whole run 51 minutes. Two film faults are
     fixed with a test each: a version counter that showed a stray "1" because the facts said "one line" (a
     spelled-out "one" no longer licenses a counter to 1), and a blank caption line, which now says a full stop.
     To do: write the script one beat at a time so no request is long, fix the rounds that resend it all,
     and speed up the voice.
     **Fixed 2026-11-07, each with a test, proven by re-rendering the saved film8 at $0.** The final film was
     59.7 MiB, over the 30 MiB upload limit; it now comes out at 22.45 MiB because the picture rate is worked
     out from a 25 MiB cap and a film still over it is squeezed with a two-pass encode. Drawing the 14 beats was
     serial; it now runs 6 at a time (10 and 14 were slower on this 14-core PC), and the voice runs several
     lines at once for a local voice. The joined middle step uses a fast encoder setting; the kept encode stays
     on `medium`. Whole assemble of film8 went from over 4 minutes to 138 s (draw 71 s, join 22 s, final mix
     36 s, checks 6 s). A drawing process that dies now says so in plain words. The 0/10 had a plain cause: the
     writer asked for invented scenes (labs, workers, machines), and a real-footage beat cut for the "a third at
     most" rule was replaced by an invented picture. Now the writer is told to use the moving background (not
     an invented scene) when it has no footage for a line, and a beat cut from footage stands on a moving
     background. **New film run (film9, 2026-11-07, local one-model, $0):** 50.2 s film, 20.8 MiB (cap 25),
     every check ok, judge 2/10 (film8: 0/10, 59.7 MiB). Rerun from the saved script took 10 min 6 s end to
     end; that is not the same as film8's 51 min, because the script (77 min on CPU) was reused, not rewritten.
     The judge is the same 4B model that wrote the script, so its score is weak evidence; the contact sheet
     shows the real faults: label chips drawn over the headline text, the same chip row repeating, no real
     generated pictures (no picture service given). Found on the way: the Vulkan build of llama.cpp on this
     PC's Intel graphics hangs on prompts over about 2,000 tokens (cause not proven; CPU build works, about
     3 tokens/s out); a voice file path coming back as `\\?\C:\...` crashed the render, now kept as a plain
     path.
     **Fixed 2026-11-08, with tests, proven by re-rendering the saved film9 at $0: words drawn on top of each
     other.** Cause: a layer that did not say where it goes was drawn at its default spot (title, chips and
     counter all at the middle of the frame, name plate at the bottom left), and nothing checked whether two
     layers landed on each other, or on the captions burned in at the bottom. `motion.arrange` now measures the
     words of every layer in a beat (`motion.collisions`), leaves any layer that says its own place exactly
     where it is, and moves only layers that did not say: it tries a shift, then a smaller size, and keeps
     them clear of the screen edge and of the caption band (bottom 22%). A name plate that did not say where it
     goes sits above the captions. If the words truly cannot share the screen it stops with the beat number
     and says to give a layer a place. A chip row already shown in an earlier beat is not shown again
     (`storyboard._chip_row`; quiet filler rows are untouched). Film9 re-rendered from its saved script with no
     model and no spend: 21.13 MiB (cap 25), 11 of 11 checks ok, new contact sheet shows the headline clear of
     the chips, no repeated chip row, and the name plate above the captions.
     Still to do: a real image and video provider run (the owner's choice and cost), the "a third at most"
     rule against briefs that say "show the real terminal" (the owner's call), the writer repeating one command
     across beats, writing the script a beat at a time (the one-shot writer hit its 6000-token cap on CPU and
     needed several fix rounds), and the GPU hang.

## What is left (updated 2026-10-27)

All build steps above are done, and the gaps between "works" and "ready to hand out" found on 2026-10-27
are fixed test-first: `proofhouse --version`, help that names `proofhouse`, the demo's reopen lines and
measured run time, the MCP example's JSON-RPC check and install steps, the wrong-width screenshot, the
film record pointing at the tracked MP4, zod forced to 4.6.6, and the full 0.10.0 CHANGELOG.

1. Done: pull request #86 passed the full suite, CI on all three systems and an independent review and
   re-review, and was merged on 2026-10-27.
2. Done: v0.10.0 is on PyPI and GitHub. 0.10.1 (the #88 fix, the agent bridge, mixed stills and clips,
   the hook-writer fix) is prepared on a branch and held until the owner says to push it.
3. U5: a fresh user tries the reference workflow (completion criterion 6). No agent can do this; it waits
   on the owner's tester, with the wheel rebuilt in `dist-tester/`.

4. Done: `proofhouse ui` opens a local page for people who use no AI app. It drives the same make through the
   same pause points as the chat tools: which tool, the questions, the say-back, then the result. Confirm stays
   locked until the say-back has been shown. `proofhouse ui --demo` needs no key: the say-back follows the answers, and recorded replies write and judge.
   Next: images, video, voice and music in the chat tools, and on this page.

Settled: the owner judged the example videos' sound and motion fine; the train-2 upload gap is accepted
with no live key; the film MP4 stays out of the repo and the record points at `../video/final-premium.mp4`.

## Road to 1.0 (planned 2026-11-10)

Two finish lines, in this order: first the installed skill (`resq:proofhouse`) is current and tells the
truth; then Proofhouse ships as 1.0 Stable. The plan lives here, not in a separate file, because this
repo keeps one master plan. "The live-proof table" below means the table under "How far each part has
been proved".

### Goal Capsule

- Objective: a person who installs `resq:proofhouse` gets today's product with instructions that match
  it; then anyone who installs `proofhouse` 1.0.0 can trust each claim in its docs, because someone other
  than the writer reviewed every change since v0.10.3 and each part was run live at least once, except
  the parts the live-proof table still marks "not run live" (Key Decisions), which the README and the
  assurance statement name as not proven in 1.0.
- Means: review with Codex, hand the long fix loops to other plans through `resq:delegate`, keep writing
  and judging in Claude (KTD1, KTD2, KTD3).
- Authority: the repo `CLAUDE.md` first, then the completion criteria in `docs/product-scope.md`, then
  this section. The owner asked for delegated loops and Codex reviews in this run; that covers the
  delegated jobs running side by side (each in its own worktree) and the per-unit reviews below.
- Stop when: a review finds a defect in spend or command-running code that cannot be fixed test-first; a
  paid run would pass the ceiling in KTD5; a delegated job fails twice (then do it here once, then report).
- Nothing leaves the machine without the owner's word: no push, merge, closed pull request, tag, release
  or PyPI upload.

### Product Contract

#### Summary

Bring the repo's skill text up to date with main, land it in `resq` through the sync job, and close the
stale sync pull requests. Then review everything merged since v0.10.3 plus #102, fix what the reviews
find, close the gaps in the live-proof table, get the stranger test done, re-sync the skill to the
release commit, and release 1.0.0.

#### Problem Frame

The installed skill was last synced from 0c63d33 on 2026-10-09. Ten sync pull requests (#32 to #41 in
`host-skills`) are stacked and unmerged. The repo's `skills/proofhouse/SKILL.md` still sends people to the
retired `proofhouse-compiler optimize`, says model profiles cite no sources (10 do), and never mentions the
`proofhouse make` interview. On the release side, main holds #97 to #101 (58 files, +11,305 lines) that
nobody but their writer has reviewed, #102 is open, and the live-proof table shows parts never run live.

#### Requirements

Skill (phase A)

- R1. `skills/proofhouse/SKILL.md` describes main as it is: one front door `proofhouse`, the `make`
  interview (`--for`, `--answers`, `--preset`, `--try-on`), the true count of sourced model profiles, and
  no retired command as the main path.
- R2. The `resq` copy of the skill equals the repo bundle at the commit that holds R1, and it got there
  only through the sync job.
- R3. No stale sync pull request stays open.

Review and fixes (phase B)

- R4. Every change from v0.10.3 to the release commit, #102 included, has an independent review record;
  each finding is fixed test-first or written into Known limits with its reason. Findings in R5 code are
  always fixed, never moved to Known limits.
- R5. Code that spends money or runs commands (`spend.py`, `--allow-commands`, `recording.py`,
  `make_media.py`, `studio.py`) also gets a Claude Opus `reviewer` pass.
- R4b. #102 is merged into main, after its findings are fixed, on the owner's word.

Live proof (phase B)

- R6. The MCP-server kind passes its own check in a live run. (Refusing a `jsonrpc` other than `"2.0"`
  is already done: `tests/test_example_mcp_server.py::test_a_request_without_jsonrpc_2_0_is_refused`.)
- R7. The app kind's live run passes every check, or each failing check is fixed, or named as caused by
  the model with the reviewer agreeing; the score meets the bar in Q4.
- R8. The Claude agent bridge, the Grok agent bridge and Ollama each have one live run in the live-proof
  table, at least as many passing as Q4 sets. Learning an unknown kind and the model-list update are run
  live too if they can be at $0; otherwise they join the Key Decisions list.
- R9. Screen recordings are reachable from the `proofhouse` command, or the note under the live-proof
  table says why not (Q1).
- R10. A fresh user completes the reference workflow (completion criterion 6).

Release (phase B)

- R11. A new assurance statement covers the release commit, and the docs, CHANGELOG, version (1.0.0),
  classifier (`Development Status :: 5 - Production/Stable`) and the installed skill agree with it.
- R12. v1.0.0 is published to GitHub and PyPI through `resq:ship-release`.

#### Key Decisions

- Skill first, then 1.0 Stable. Governs R1 to R12 order. (session-settled: user-directed — chosen over
  release-first: the owner wants the installed skill right before the release work.)
- Parts with no live proof that need a paid key (paid image, voice, music and video services, training
  start, and any of R8's two extra parts that turn out to need one) stay marked "not run live" in 1.0,
  unless the owner gives keys and a ceiling (Q2).

#### Scope Boundaries

- Not in this plan: new kinds, new providers, new media services, a hosted service.
- `skills/proofhouse` in the resq skills repo is never edited by hand; only the sync job writes it.
- The existing host-mode `proofhouse record` (saves a version the host's model wrote) stays as it is.

#### Open Questions

- Q1 (decide before U9): does 1.0 add a screen-recording command? `proofhouse record` is taken by host
  mode, so the name would be `proofhouse screen-record`. **Owner, 2026-11-11: yes, add it.**
- Q2 (decide before U8): do the paid services stay "not run live" in 1.0? **Owner, 2026-11-11: yes, they
  stay "not run live".**
- Q3 (decide after U5): ship an interim 0.11.0 so PyPI has the `make` interview before 1.0?
  **Owner, 2026-11-11: no.**
- Q4 (decide before U7): the least 1.0 Stable accepts. **Owner, 2026-11-11: the default**: the app kind
  scores at least 7/10 with every Proofhouse-caused failure fixed; at least two of the three providers in
  R8 pass live.

### Planning Contract

#### Key Technical Decisions

- KTD1. Codex reviews the code (`codex exec review`), because Claude wrote #97 to #102 and a review must
  come from another company. Each review is saved as a record that `resq:fix-findings` works from.
- KTD2. Long fix loops go to Codex through `delegate.py --job loop --timeout 1800`; `cursor --model
  grok-4.7-high` takes them when Codex's quota is short. Every delegated diff is cross-checked by a tool
  from another company: `agy` for Codex's, `codex exec review` for Cursor's.
- KTD3. Claude writes the skill text and the release docs itself: they need judgment and this
  session's findings, and no command can prove them right beyond the bundle tests.
- KTD4. Small test-first fixes go to Cursor (`composer-2.5`, `--job quick`), because Cursor's monthly
  pool is spent first.
- KTD5. Live runs use the logged-in agent bridge and local programs, as on 2026-10-29, so paid spend is
  $0. Any paid call goes through `spend.send_within_ceiling` with `--max-cost-usd 0` unless the owner
  sets a ceiling.
- KTD6. If the v0.10.3-to-main diff is too large for one Codex review, `agy` (1M-token context) reads the
  whole range and Codex reviews each part.
- KTD7. No Vibe: it is the least steady hand (passed 2 of 3, once rewrote line endings), and the other
  pools cover every job. Grok CLI is the spare for quick fixes only.

#### Sequencing

```
Phase A:  U1 skill text ──> U2 land and sync
Phase B:  U3 review main ─┐
          U4 review #102 ─┴─> U5 fix findings, merge #102 ─┬─> U6 MCP ──────┐
                                                           ├─> U7 app ──────┤
                                                           ├─> U8 providers ┼─> U10 docs, final review,
                                                           └─> U9 recording ┘     skill re-sync
                                                                                   ──> U11 stranger ──> U12 ship
```

U3 and U4 can run at the same time. U6 to U9 can run at the same time, each in its own worktree; their
live-proof table rows are merged into this file by Claude, one unit at a time.

### Implementation Units

| U-ID | Title | Files touched | Depends on | Tool |
|------|-------|---------------|-----------|------|
| U1 | Skill text matches main | `skills/proofhouse/SKILL.md`, both `proofhouse.skill` bundles | none | Claude, Codex review |
| U2 | Land the skill and the sync | `host-skills` sync pull requests | U1 | Claude with `gh` |
| U3 | Review v0.10.3 to main | review record | U2 (order only) | Codex, Opus reviewer |
| U4 | Review #102 | review record | U2 (order only) | Codex |
| U5 | Fix the findings, merge #102 | `src/proofhouse/*`, `tests/*` | U3, U4 | Codex loop, agy cross-check |
| U6 | MCP live check | MCP kind, `tests/*` | U5 | Cursor, then a live run |
| U7 | App checks | `src/proofhouse/*` app kind, `tests/*` | U5, Q4 | Codex loop, then a live run |
| U8 | Other providers live | the live-proof table | U5, Q2 | Claude, live runs |
| U9 | Recording command | `src/proofhouse/cli.py`, `recording.py`, `tests/*` | U5, Q1 | Codex loop |
| U10 | Assurance, release docs, final review, skill re-sync | `docs/assurance/*`, `CHANGELOG.md`, `pyproject.toml`, `README.md`, `skills/proofhouse/*` | U6 to U9 | Claude, Codex review |
| U11 | Stranger test | `dist-tester/` | U10 | the owner's tester |
| U12 | Ship 1.0.0 | tag, GitHub release, PyPI | U11 | `resq:ship-release` |

What consolidation 108 (2026-11-13) already did of these, so the units do not repeat it:

- **U3 (in part).** Three outside reviews of v0.10.3 to main exist as #105, #106 and #107; 106's report is kept
  in `docs/assurance/`. Their findings are fixed on `consolidate-108`, each with a test. The known test defect
  named in U3 is not touched by 108.
- **U5 (in part).** The fixes are made; #102 is not part of 108 and still needs its own review and merge.
- **U10 (in part).** `CHANGELOG.md`, `README.md`, `docs/usage.md` and `docs/development.md` are current for 108.
  The skill text changed (it uses the chat tools when they are there), so U1 and U2's sync must run again
  after 108 lands.
- **U12 (in part).** Publishing now runs the tests and refuses a commit not on main. `main` itself is still
  unprotected on GitHub; that is an account setting for the owner.
- U6 to U9 and U11 are untouched: each needs a live model, the owner's tester or the owner's word.

#### U1. Skill text matches main

- Goal: R1.
- Approach: rewrite the sections that name commands, the interview and the sources line. Keep the
  description's trigger list. Then rebuild both bundles with `uv run python scripts/build_skill_bundle.py`
  (it writes `skills/proofhouse/proofhouse.skill` and `src/proofhouse/optimize/data/proofhouse.skill`) and
  commit both; the sync job installs from the package copy.
- Test scenarios: the bundle and root-parity tests pass; every command the text shows runs on main with
  `--help`; no line names `proofhouse-compiler optimize` as the main path.
- Verification: `tests/test_skill_bundle.py`, `tests/test_skill_root_parity.py`, `tests/test_host_mode.py`
  pass; Codex review of the diff raises nothing left unfixed.

#### U2. Land the skill and the sync

- Goal: R2, R3.
- Approach: on the owner's word, open the pull request and merge after CI passes. Dispatch
  `sync-proofhouse` right after that merge, before anything else lands on main (the job always reads
  main's head), and check that the new sync pull request names that commit. Close #32 to #41 with a note
  naming the new one, and merge it.
- Test scenarios: `resq:proofhouse` loads in a fresh Claude Code session.
- Verification: each file inside `skills/proofhouse/proofhouse.skill` at that commit equals the same file
  under `skills/proofhouse` in the resq skills repo (line endings aside), and no extra files are there.

#### U3. Review v0.10.3 to main

- Goal: R4, R5.
- Approach: Codex reviews the range (KTD1, KTD6). An Opus `reviewer` reads the R5 files. Both write
  findings into one review record. A finding that a test can show comes with that failing test; one that
  cannot (docs, design) is written with a one-line reason and its fix or Known limits line. The record
  also carries the known test defect:
  `tests/test_any_provider.py::test_cli_run_prints_the_output_and_a_cost_line` fails on any machine with
  `GROQ_API_KEY` set, because it never clears that variable.
- Test scenarios: each testable finding names a file, a line and a test that fails on main.
- Verification: the record exists, and each testable finding's test fails on main.

#### U4. Review #102

- Goal: R4.
- Approach: Codex reviews the `fix/film-free-pictures` diff and writes a review record.
- Verification: the review record exists.

#### U5. Fix the findings, merge #102

- Goal: R4, R4b.
- Approach: `resq:fix-findings` rules, run as a Codex loop (KTD2): the failing test is added unchanged,
  then fixed, one commit per finding. Findings on #102 are fixed on its branch; then, on the owner's word,
  #102 merges. `agy` cross-checks the diff; the Opus `reviewer` re-reads fixes to R5 code.
- Test scenarios: each finding's test fails before and passes after; the full suite passes.
- Verification: the summary shows `baseline_failed: true` and `passed: true`; a Codex re-review finds
  nothing new; CI passes on the #102 merge.

#### U6. MCP live check

- Goal: R6.
- Approach: find why the 2026-10-29 run's one check failed, fix it test-first (Cursor, KTD4), and run the
  MCP kind live again through the agent bridge.
- Test scenarios: the cause's test fails before and passes after; the live run passes its check.
- Verification: the new test passes; the live-proof table row shows the live result.

#### U7. App checks

- Goal: R7.
- Approach: re-run the app kind live once to get a fresh record of failed checks (the 2026-10-29 record
  is not in the repo), write a test for each cause that lives in Proofhouse, and fix them in a Codex loop.
  Run the app kind live again.
- Test scenarios: each cause's test fails before and passes after; each check named as caused by the
  model has the Codex reviewer's agreement in the review record.
- Verification: the live-proof table row shows the new live score and checks, meeting Q4.

#### U8. Other providers live

- Goal: R8.
- Approach: one prompt-kind run each through Ollama (local), the Claude agent bridge and the Grok agent
  bridge, at $0 paid spend (KTD5). Try learning an unknown kind and the model-list update the same way;
  if either needs a paid key, say so in the table and leave it to Q2.
- Test scenarios: each run ends with a record and a score; a provider that fails gets a test-first fix,
  then a second run.
- Verification: the "Another provider" row shows three results, at least as many passing as Q4 sets.

#### U9. Recording command

- Goal: R9.
- Approach: if Q1 is yes, a `proofhouse screen-record` subcommand over `proofhouse.recording`, with its
  help text, in a Codex loop; the host-mode `proofhouse record` is untouched. If Q1 is no, only reword the
  note under the live-proof table to give the reason, and end.
- Test scenarios: `--help` lists it; a short recording on this machine makes a file (skipped where
  ffmpeg or Playwright is missing, as on CI); a bad option exits with the usage code; host-mode
  `record` tests still pass.
- Verification: new tests pass; the note "recordings have no `proofhouse` command yet" is gone or gives
  the reason.

#### U10. Assurance, release docs, final review, skill re-sync

- Goal: R4 (final part), R11.
- Approach: Codex reviews everything changed since U5's merge (U6 to U9 and their fixes), and its
  findings go through U5's rules. Then a new statement under `docs/assurance/` checks the 10 completion
  criteria against the release commit; set version 1.0.0 and the Stable classifier; write the CHANGELOG
  entry from the merged pull requests; mark the "not run live" parts in the README. Bring `SKILL.md` up to
  date with the release commit (the screen-recording command if Q1 is yes), rebuild both bundles, and
  run U2's sync steps again.
- Test scenarios: every command the README and CHANGELOG show runs; the version test passes.
- Verification: Codex review of the docs diff; the full suite passes; the installed skill equals the
  bundle at the release commit.

#### U11. Stranger test

- Goal: R10. No agent can do this.
- Approach: rebuild the wheel into `dist-tester/`; the owner's tester follows the README from a clean
  machine and reports where they got stuck. If any stuck point is fixed in code or docs, run U10 again on
  the new commit before U12.
- Verification: the tester's report, with each stuck point fixed or written down.

#### U12. Ship 1.0.0

- Goal: R12.
- Approach: `resq:ship-release` on the owner's word, after its own checks pass on the exact commit.
- Verification: the tag, the GitHub release and the PyPI page show 1.0.0; a fresh install in a clean
  virtual environment, with no cache, runs `proofhouse --version` and one offline `proofhouse` command.

### Verification Contract

- Full suite: `uv run --python 3.12 --extra test --extra live --extra video python -m pytest -q`.
- Skill: `tests/test_skill_bundle.py`, `tests/test_skill_root_parity.py`, `tests/test_host_mode.py`.
- CI passes on all three systems before any merge.
- A delegated job counts only when `delegate.py` reports `baseline_failed: true` and `passed: true`, and
  the cross-check in KTD2 raises nothing left unfixed.
- Release: `resq:ship-release` runs every command the docs show and installs the built package fresh.

### Definition of Done

- Phase A: R1 to R3 hold, and the installed skill equals the repo bundle.
- Phase B: R4 to R12 hold; the live-proof table has no "not run live" row except those Key Decisions
  keeps; the installed skill equals the bundle at the release commit; the owner has said go for each
  push, merge and release.
- No code is left from attempts that did not work; delegate worktrees and branches are removed.

## Known limits

- `--allow-commands` is an opt-in, not a sandbox. Made MCP servers, hooks and app builds run
  model-written code with your rights.
- App setup runs `npm install --ignore-scripts`, but the build itself still runs the project's own build
  files, such as a Rust `build.rs` or Gradle scripts.
- Builds get a cleaned environment plus named tool locations only; names that look like keys, tokens or
  passwords are refused. On Linux and macOS a process that detaches itself can outlive the build's
  time limit.
- The real tool folders a platform names (such as `CARGO_HOME`, `GRADLE_USER_HOME`, `APPDATA`) are visible
  to its build, so a build script can read whatever those tools keep there.
- In a loop with commands allowed, a command can still read files in your home folder (the saved bridge token
  among them). The keys are kept out of its environment, not off the disk.
- On Windows, a program an agent starts as fully detached can outlive the stop that ends a timed-out run.
- Hard case `make-2` expects a film with no picture service to be refused. Main now makes that film on motion
  layers alone, so the case reads "broke"; the case, not the product, is out of date.
- Voice and music are judged on measurements (length, loudness, silence) and on the plan. Nothing listens to
  them, so a clip can pass and still sound wrong.
- When Proofhouse learns a platform, host, deploy target or service it did not know, the pages the model cites
  are not fetched and checked. It is saved unapproved for that reason; read it before approving it.
- In a loop, files named with `--protect` cannot be changed by the agent. Without `--protect`, the agent can
  change the files your check reads and pass it that way; the loop says so once.
- The chat tools (`proofhouse mcp`) make text kinds, sites and apps. Images, video, voice and music are
  command-line only for now.
