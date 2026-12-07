# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project uses [semantic versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- The V2 scientific gate now blocks a benchmark run that supplies no
  screening decision for a case. A run with every decision missing used to
  score a perfect primary exclusion reason accuracy from an empty
  denominator and pass the gate (#50; thanks @mir-ashiq, #53).
- Evidence validation no longer accepts a whitespace-only page, section,
  table, figure, or paragraph as the source locator that full-text Tier 1 and
  Tier 2 evidence require. Booleans, empty lists, and objects no longer count
  as a locator either; a list or object used to raise a `TypeError` (#45).
- `probability_at_most` now rejects a sample larger than the population or a
  bad-item count larger than the population, and checks that `N`, `K`, and `n`
  are non-negative integers, as `probability_zero_found` already did. It used
  to return 1 for such impossible inputs (#46).
- `validate_review_config` now accepts only JSON `true` or `false` for
  `ai_policy.paid_api_authorized`, as its error message says. The numbers `1`,
  `0`, `1.0`, and `0.0` used to pass and were returned unchanged, and a list
  or object raised a `TypeError` instead of a contract error (#47).
- `resolve_issue` now strips whitespace from `owner_ref` before comparing it
  with the affected references. A padded owner such as `" study:S1 "` used to
  be listed in `stale_refs` even when nothing depended on it.
- The V2 efficiency gate now fails when a measurement is not a finite
  number. A NaN or infinite timing or token sample, or a NaN approval-pause
  count, used to pass the gate with no reason, because comparisons with NaN
  are always false.
- `current_state` now raises `ExecutionControlError` when two ledger events
  share a `sequence` number. It used to sort them in input order and let the
  later one overwrite the phase, so the same ledger could show a phase as both
  unfinished and locked, thanks @yztutu (#52).

## [0.3.2] - 2026-12-04

### Added

- A test that fails when a CHANGELOG release heading has no matching link
  reference, or a link points at the wrong compare range, thanks
  @Aadithya-kl (#34).

### Fixed

- V2 runtime, screening, corrections, and benchmark commands report file,
  JSON, and contract errors as JSON on stderr. Benchmark errors exit with
  status 2, and `BLOCKED` results still exit with status 1 (#40).
- A resumed fan-out run now reports the same `completed_set_sha256` as an
  uninterrupted one, by hashing the union of previously completed and newly
  applied IDs (#41).
- Workspace lifecycle records reject impossible calendar timestamps, such as
  29 February in a non-leap year (#42).
- PRISMA flow-count verification refuses a block whose published counts do
  not match its own derivation rows, or whose rows do not equal their source
  value plus approved adjustments, even when the block hash was refreshed (#43).

## [0.3.1] - 2026-11-27

### Added

- `--uninstall` on `.agents/install.py` removes a previous install from its
  manifest, keeping edited files unless `--force` is given, leaving unrelated
  files alone, and deleting empty installer directories. `--dry-run` prints
  the plan without changing anything (#21).
- A test that fails when published version strings in the README or user
  manual drift from `CITATION.cff`, thanks @bfs2021 (#28).
- A test that fails when a skill's name or default prompt drifts from its
  folder and skill file, thanks @fadiuniv1 (#35).

### Changed

- `python3 .agents/run_tests.py` can now run a filtered subset of the
  suite, thanks @fadiuniv1 (#36).

## [0.3.0] - 2026-11-18

### Added

- A Python 3.10+ standard-library installer at `.agents/install.py` for Codex,
  Claude Code, or both, with shared validators always at `.agents/shared/` (#18).
- Dry-run previews, conflict checks, explicit force replacement, and a versioned
  file-hash manifest for upgrades that preserve local changes by default (#18).
- Installer regression tests covering layouts, conflicts, upgrades, frontmatter,
  and validator execution from a target project (#18).
- A Python 3.10+ standard-library PRISMA 2020 flow renderer for Mermaid, SVG,
  and text, reusing derived-count verification with optional source and
  exclusion-reason breakdowns, a fictional example, and regression tests (#19).
- An optional "other methods" column on the PRISMA 2020 flow diagram for
  websites, organisations, and citation searching, contributed by
  Golden007-prog. Diagrams without that block stay byte-identical (#23).

### Changed

- Reporting step 8 now directs agents to render the PRISMA figure from derived
  counts; the CLI reference documents its input, validation, and exit codes (#19).
- Installation and quick-start documentation now use the installer and explain
  native project skill discovery for both agents (#18).

### Fixed

- The citation paragraph in the README still named version 0.1.0 after the
  0.2.0 release; it now matches the released version, as does the stale
  version line in the user manual.

### Security

- GitHub Actions in `.github/workflows/tests.yml` are pinned to commit SHAs
  (`actions/checkout` v4.4.0 and `actions/setup-python` v5.6.0) (#1).

## [0.2.0] - 2026-11-14

### Added

- `examples/minimal-review/`: a fictional review configuration, protocol and
  phase result, with a walkthrough and a test that runs its commands (#15).
- `docs/validators.md`, a reference for the shared validator CLIs, checked
  against `--help` (#15).
- `docs/method-modules.md`, the files a new method module must update (#15).
- A test that fails on broken relative Markdown links and heading anchors (#12).
- A synthetic mixed benchmark fixture with one failing and one passing gate (#16).
- Apache-2.0 headers on the shared Python modules, with a test (#11).

### Changed

- `python3 .agents/run_tests.py` now runs every test module. Stale
  expectations about removed behaviour were deleted, and the rest still run (#13).
- `release_gate()` reports `promotion_allowed: false`. It stays false until
  real paired model runs can be verified (#16).
- The quick start explains how to install the skills and use them from
  Claude Code (#15).

### Fixed

- Repository links in CONTRIBUTING, CITATION, SECURITY and the README pointed
  at a non-existent repository (#14).
- `.gitignore` now also covers PubMed, Web of Science and EndNote exports (#11).

## [0.1.0] - 2026-10-22

First public release.

### Added

- A coordinator skill and fourteen phase skills, from protocol through
  independent quality control.
- Shared validators for review configuration, screening decisions, corrections,
  audit policy, execution control, and the workspace lifecycle.
- A user manual, a pipeline map, and an A–Z methods outline.
- A GitHub Actions workflow that runs `python3 .agents/run_tests.py`.
- Community files: contributing guide, code of conduct, security policy,
  citation metadata, and issue and pull-request templates.

### Notes

- The scientific release benchmark is still pending paired model runs.
  `promotion_allowed` remains false.
- `python3 .agents/run_tests.py` runs every `test_*.py` module under `.agents/`
  except two modules that do not match the lean tree. See the comment in
  `.agents/run_tests.py`.
- This release replaces the previous private licence. Public terms are the
  Apache License, Version 2.0. Copyright 2026 Ooi Pin Jun.

[Unreleased]: https://github.com/pinjun99/systematic-review-skills/compare/v0.3.2...HEAD
[0.3.2]: https://github.com/pinjun99/systematic-review-skills/compare/v0.3.1...v0.3.2
[0.3.1]: https://github.com/pinjun99/systematic-review-skills/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/pinjun99/systematic-review-skills/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/pinjun99/systematic-review-skills/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/pinjun99/systematic-review-skills/releases/tag/v0.1.0
