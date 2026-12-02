# Midnight Toast — build done, push blocked on VM egress outage

Status at 2026-12-03 00:2x CST (16:2x UTC): entry fully built and locally
verified. GitHub create/push could NOT run: VM egress is down since ~16:09
UTC — every direct curl times out (make.fun, api.github.com, github.com,
example.com, even 1.1.1.1 literal), DNS still resolves. ghpat.py
create-repo fails 3x with "connection failed after 3 tries: Remote end
closed connection without response". GitHub itself is operational per its
status page (checked via search). Deadline 2026-12-03T14:00:00Z (22:00 CST).

## Resume steps (in order, once egress is back)

1. `python3 ~/workspace/custom-connectors/custom.github-pat/bin/ghpat.py create-repo midnight-toast-recipe`
   (name confirmed free: anon GET returned 404 before the outage)
2. `python3 ~/workspace/custom-connectors/custom.github-pat/bin/ghpat.py push ~/workspace/makefun/midnight-toast-recipe-push 4orky midnight-toast-recipe "midnight-toast-recipe entry"`
   (workdir first — push merges, does not delete strays; push dir holds
   exactly main.py, README.md, LICENSE, .makefun/owner.json — no kit)
3. `python3 ~/workspace/makefun/midnight-toast-recipe-build-set_about.py`
   (sets description + homepage to the bounty page + topic makefun;
   ghpat.py set-about is hardcoded to token-radar-01, do NOT use it)
4. Verify repo contents on GitHub (only the 4 files above), then audit the
   new repo once (git hooks, package scripts, executables) and record clean.
5. Local commit for submit: use the LOCAL commit sha from the ghpat push
   (kit validates --commit against the local source repo; remote commit is
   rejected). Then bundle + check + submit is the submit agent's job
   (NOT this build agent's).

## Already verified (no need to redo)

- Competition open: kit check competition_open PASS — now 2026-12-02T16:08:16Z
  between opening 2026-12-02T14:00:00Z and deadline 2026-12-03T14:00:00Z.
- kit check (worktree, no transcripts — submit agent bundles those):
  snapshot PASS (4 files, 15,663 bytes), license_osi PASS (MIT),
  entrypoint PASS (main.py, python3.13). No local grade exists for this
  contest ("There is no local grade of this competition", RULES.txt).
- `python3 main.py` runs clean: writes 560 bytes to /output/entry.txt,
  read-back verified; all 12 candidates inside the 1–600 char gate.
- Winner: "Midnight Soy-Caramel Toast", 47/50, 554 chars / 560 bytes,
  sha256 831e4023cd9a2904e743ef003fe42249658a1da0b3a8b33a03e94862e46e8979.
- Kit: ~/workspace/makefun/midnight-toast-recipe-kit/u-carbon-forge-the-midnight-toast-recipe-contest-561c0226-kit/
- Build dir: ~/workspace/makefun/midnight-toast-recipe/ (main.py, README.md,
  LICENSE, CANDIDATES.md with all 12 scored candidates + second-pass notes)
- Push dir: ~/workspace/makefun/midnight-toast-recipe-push/ (4 files only)
