# Security Policy — Brightness Tray

## Who can change this code?

Only the repository owner, **Nur Mohammad Manik** (`nurmohammodmanik`), can push
or edit code here. There are no other collaborators. Nobody else can change
the code in this repo — a stranger cannot slip in a bug, phishing code, hacking
code, or anything that steals data.

- Do not add anyone as a collaborator unless the owner personally decides to.
- Do not merge a pull request from a stranger without reading every line of it.

## What this code does — and does not do

The whole tool is `brightness_tray.py`. It is plain, readable Python.

- It changes screen brightness (WMI / DDC/CI), screen gamma (Dim), and monitor
  power (Screen Off). Nothing else.
- It is **fully offline**: no network code at all — no socket, no HTTP, no
  upload, no download, no tracking. It cannot send your data anywhere, because
  there is no code in it that sends anything.
- It reads no password, no files, no messages. It only writes its own settings
  file (`settings.json` in its hidden install folder) and its own auto-start
  entry in Windows Registry (`HKCU\...\Run` → `BrightnessTray`).

You can check this yourself: open `brightness_tray.py` and search for
`socket`, `urllib`, `requests`, `http`, `eval`, `exec` — none of them exist.

## If you suspect tampering

1. On GitHub, open the commit history of this repo. Every change is listed
   there with its author and date.
2. Only download the tool with the install command in `README.md`, which pulls
   from this repo's official raw link.
3. If a change appears that the owner did not make, do not install it and
   report it to the owner immediately.

## Owner's account protection (set on github.com)

These two settings are the real lock and only the owner can turn them on:

1. **Two-factor authentication (2FA)** on the GitHub account — so nobody can
   sign in as the owner even with a stolen password.
2. **Branch ruleset for `main`** (set 2026-12-09) — Settings → Rules →
   Rulesets, targeting the `main` branch, enforcement Active:
   "Restrict deletions", "Block force pushes", and "Require a pull request
   before merging". Direct pushes to `main` are blocked for everyone except
   actors the owner lists in the ruleset's Bypass list (Always allow).
   Only the owner can change the ruleset or its bypass list.
