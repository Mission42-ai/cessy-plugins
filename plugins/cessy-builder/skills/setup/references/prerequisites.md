# Prerequisites: Git, Python 3 and the optional backup

The project notes are versioned with Git, and the notes check runs with
Python 3. The builder never uses either; they only approve an installation
that needs their permission.

## Check

Run both in the project folder:

```text
git --version
python3 --version
```

Python must be version 3.9 or newer. On Windows, `python3` may be missing or
open the Microsoft Store; try `py -3 --version` and `python --version` and use
the first command that reports Python 3 wherever the plugin says `python3`.

## Install what is missing

Explain first, in one sentence, why it is needed ("so I can keep a history of
our project notes and check them") and what the builder will see.

**macOS.** Run `xcode-select --install`. One system dialog appears; the
builder clicks Install and agrees. It installs Git and Python 3 together and
takes a few minutes. Check again when it has finished. If the dialog says the
tools are already installed but a check still fails, ask the builder to
restart the app you run in.

**Windows.** Run, one at a time, and let the builder confirm each
administrator prompt:

```text
winget install --id Git.Git -e --source winget
winget install --id Python.Python.3.13 -e --source winget
```

If `winget` is missing, open the official download pages (git-scm.com and
python.org) for the builder; in the Python installer they tick "Add python.exe
to PATH". Afterwards the client must be restarted so it finds the new
commands; say so, and continue in the same folder.

**Linux.** Install with the distribution's package manager, for example
`sudo apt install git python3`. The password prompt is the builder's; ask them
to type it themselves if your shell cannot show it.

Never ask the builder to type other commands. If an installation fails twice,
stop with a plain explanation of what is missing.

## Set up Git silently

In the project folder, without asking:

1. If the folder is not yet a Git repository: `git init`.
2. If no repository-local name is set: `git config user.name "<builder's name>"`.
   Use the name the builder gave in this conversation; if none, ask for the
   name to put on the project history.
3. If no repository-local email is set: `git config user.email
   "builder@example.invalid"`. Do not ask for a real address.
4. If `.git/info/exclude` does not list `docs/files/`, add that line, so
   the builder's own documents (contracts, spreadsheets, end-user feedback)
   never enter the history. This file stays local and is never committed.
5. Never change global Git settings and never rewrite existing history.
6. Leave any remotes a folder already has alone: the project notes are
   pushed only to the backup below, never to an existing remote.

Commit only as "Closing a write" in
[wiki-validator](../../../shared/wiki-validator.md) says: named paths only
(`docs/wiki`, plus `AGENTS.md` and `CLAUDE.md` when they changed), never
`git add -A` or `git add .`, never `docs/files/`. Never show commit output.

## Optional online backup

Offer it once, after Git works: "Your project notes are saved on this
computer. If you like, I can also keep a private copy on GitHub, so nothing is
lost if this computer is. Documents you bring, such as contracts or
spreadsheets, stay only on this computer. Recommended only if you already
have a GitHub account or want one." Default: no backup. Record nothing in
the wiki.

If the builder wants it:

1. Check `gh --version`. If missing, install it like Git (macOS:
   `brew install gh` only when Homebrew exists, otherwise the official
   installer from cli.github.com; Windows:
   `winget install --id GitHub.cli -e`).
2. Run `gh auth login --web --git-protocol https`. The builder confirms the
   one-time code in the browser; you read the code from the output and tell
   it to them.
3. Choose the remote name: `origin` only if the folder has no `origin`,
   otherwise `cessy-backup`. Never reuse an existing remote as the backup.
4. Create a private repository named after the project, without pushing
   yet (there may be no commit so far):
   `gh repo create <name> --private --source . --remote <remote name>`.
5. Record it as the backup in a local Git setting, which is never
   committed: `git config cessy.backup <remote name>`. Only this setting
   makes later writes push.
6. After the first commit of setup, push once with
   `git push -u <remote name> HEAD`. From then on every write pushes as
   "Closing a write" says: a failed push never stops work and is mentioned
   only when it fails again in the same conversation.

In a repair, keep an existing `cessy.backup` as it is; never point it at
another remote. Never make the repository public, and never put secrets
into the project folder.
