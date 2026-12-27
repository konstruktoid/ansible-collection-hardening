# AGENTS.md

This file gives any coding agent, and human contributors, the instructions for working in this
repository. `CLAUDE.md` imports it, and `.claude/` only links to the rules and skills under
`.agents/`, so make every content change here or there.

## Project overview

`konstruktoid.hardening` is an Ansible collection that hardens systemd-based Linux hosts
(AlmaLinux/EL, Debian, Ubuntu), converted from
[ansible-role-hardening](https://github.com/konstruktoid/ansible-role-hardening). It is a
collection of ~40 independent roles under `roles/`, each responsible for one hardening domain
(SSH, sudo, PAM, auditd, sysctl, firewall, mounts, kernel modules, etc.), rather than a single
monolithic role.

## Commands

Test/lint dependencies: `pip install -r requirements.txt` (sets a minimum version for `ansible-core`
and a compatible-release range for `ansible-lint` and `molecule`). `upstream-requirements.txt`
installs all three from their upstream repositories and is used by the `upstream`/`docker-upstream`
tox environments.

- `ansible-lint` — lint against `profile: production` (`.ansible-lint`). This is the primary
  quality gate; do not add suppressions to `.ansible-lint-ignore` to silence findings from new
  changes.
- `tox -e docker` — full test loop: installs role dependencies (`requirements.yml`), runs
  `ansible-lint`, then `molecule test -s docker`.
- `molecule test -s docker` (run from repo root, or `cd extensions/molecule/docker`) — creates
  containers for almalinux10, ubuntu (resolute), and debian (trixie), converges all roles, checks
  idempotence, then runs verifiers.
- `molecule converge -s docker` / `molecule verify -s docker` — iterate on a single stage instead
  of the full destroy/create/idempotence/verify sequence.
- `tox -e qemu` / `tox -e devel` — same loop against the `default` scenario. `tox -e upstream` runs
  that scenario against upstream `ansible-core`/`ansible-lint`/`molecule`, and `tox -e docker-upstream`
  does the same for the `docker` scenario.
- `molecule test` (from `extensions/molecule/default`, or `molecule test -s default` from the
  repo root) — the `default` scenario. It boots AlmaLinux 10, Ubuntu resolute, and Debian trixie
  genericcloud images directly with `qemu-system-x86_64` (UEFI/OVMF, cloud-init NoCloud seed ISOs
  built with `genisoimage`), instead of containers. Requires `qemu-system-x86_64`, `qemu-img`,
  `genisoimage`, and OVMF firmware (`/usr/share/OVMF/OVMF_{CODE,VARS}_4M.fd`) on the host; base
  images are cached under `~/.cache/molecule-qemu/images`.
- `tox -e prerelease` / `molecule test -s prerelease` — the `prerelease` scenario. Same QEMU
  provisioning and same converge/verify playbooks as `default`, but against pre-release images:
  AlmaLinux Kitten 10, the Ubuntu development release, and Debian 14 `forky` daily. Platforms
  set `image_force: true` so the moving base images are refreshed on every run, and use SSH
  ports 22301-22303 so the scenario can run alongside `default`. It also sets
  `molecule_system_upgrade: false`, which `resources/converge.yml` reads: these archives publish
  between the two converges, so an upgrade would fail the idempotence check on a moving target
  rather than on a role. It is expected to fail from time to time as upstream changes, so
  `.github/workflows/molecule-prerelease.yml` runs it on a weekly `schedule` plus
  `workflow_dispatch` only — never on `pull_request`, so it cannot become a required check.
  `.github/workflows/molecule.yml` remains the PR gate.

While iterating, run `ansible-lint` and only the stage the change affects. When those pass, run the
full `docker` scenario once, and the full `default` scenario once as well where the verifiers skip
containers. A full cycle takes tens of minutes, so do not rerun a check that passed unless something
it covers has changed since. Showing a verifier fail before it passes, as described below, is
evidence rather than a rerun.

There is no per-role test setup: all roles are exercised together via
`extensions/molecule/resources/converge.yml`, and verified via
`extensions/molecule/tests/verify_<role>.yml` files included from
`extensions/molecule/resources/verify.yml`. When adding or changing a role, add/update its
`verify_<role>.yml` and, if it needs scenario-specific variables, its `vars:` block in
`converge.yml`.

## Control changes and evidence

- For a changed default, an exception, or a skipped control, state in the pull request: the
  benchmark, its version, and the control ID where it has been verified, the old and new value,
  and the strongest argument against the change.
- In a new or changed `verify_<role>.yml`, write expected values as literals: from the benchmark
  text for a benchmark control, or from the scenario's explicit inputs in `converge.yml` and
  `verify.yml` for site-specific values such as `dns_domains`. `verify.yml` loads every role's
  `defaults/main.yml`, so a `{{ variable }}` in a verifier reads the default, and passes when the
  default is wrong.
- Show a new or changed verifier failing before showing it pass: without the role change, or, for
  a verifier-only change, against a host where `prepare.yml` or a manual step has reverted the
  setting.
- Assert effective state where a tool reports it, for example `sshd -T` or `sysctl -n`, not only
  the content of the file the role wrote.
- Many verifiers, including those for sysctl, kernel modules, mounts, and auditd, skip checks in
  containers. A passing `docker` run is not evidence for them: use the `default` scenario.

## Conventions

Read the path-scoped rules as well before changing the paths they cover:

- [`.agents/instructions/ansible-enterprise.md`](.agents/instructions/ansible-enterprise.md): Ansible
  YAML and Jinja templates.
- [`.agents/instructions/github-actions.md`](.agents/instructions/github-actions.md):
  `.github/workflows/` and any `action.yml`.

Authoring:

- Prefer secure-by-default, maintainable, and auditable changes, in minimal, reversible diffs. Favor
  maintainability over clever one-liners.
- Module-first, always FQCN (`ansible.builtin.*`, `ansible.posix.*`, …), never bare module names. Use
  `shell`/`command` only when no module exists, and guard anything that is not idempotent.
- Clear task names, explicit conditions, and deterministic behavior. Use handlers for restart/reload
  on configuration changes.
- Double-quoted YAML strings, with single quotes only when the value contains a double quote.
- Explicit `owner`, `group`, and quoted octal `mode` strings (e.g. `mode: "0640"`) on managed files,
  restrictive by default.
- Role-scoped variable names prefixed with the role name (e.g. `umask_value`,
  `rsyslog_filecreatemode`) in `defaults/main.yml`.
- Keep templates deterministic and explicit, with no embedded secrets and no permissive fallback
  values unless explicitly required.
- `roles/<name>/meta/main.yml` declares `galaxy_info.platforms` per role. Keep it in sync with any
  OS-conditional logic added to or removed from that role's tasks.

Security:

- Do not remove, weaken, or silently broaden hardening without explicit instruction. Bias
  recommendations toward CIS Benchmarks, DISA STIG guidance, and CMMC-oriented practices.
- Treat SSH, sudo, PAM, audit/logging, SELinux/AppArmor, firewalling, mounts, sysctl, services, and
  authentication as high-sensitivity.
- Enforce least privilege and least functionality. Do not broaden `become` scope, network exposure, or
  firewall rules without need, and never use world-writable modes.
- Never hardcode secrets, credentials, keys, tokens, or passwords.
- Keep access control, logging, and enforcement explicit. Avoid implicit behavior that reduces
  auditability.
- For a sensitive change, document the security rationale, the operational impact, and any
  compatibility tradeoff or deviation from hardening intent. Flag high-impact changes to remote
  access, boot behavior, authentication, or audit posture.
- Fix lint and test failures rather than suppressing them. Suppression is a last resort and needs a
  justification.

## Review expectations

Prioritize security misconfiguration, privilege escalation, file ownership/mode, idempotency, unsafe
module choice, and exposure in network, service, or authentication paths. For each meaningful finding
give: Finding, Risk (Critical/High/Medium/Low), Location, Recommendation, and a safer example as a
short code snippet.
