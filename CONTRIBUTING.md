# Contributing

This repository is intended for collaborative CTF authoring.

## Workflow

1. Fork the repository on GitHub.
2. Create a branch for your challenge work.
3. Add or update files only under the relevant event and category path.
4. Open a pull request with a short technical summary and validation notes.

## Challenge Layout

Use this structure for real challenges:

```text
<Category>/<challenge-slug>/
├── challenge.yml
├── README.md
├── dist/
├── solver/
└── src/              # only when the challenge needs runtime files or build context
```

Examples:

- `Reverse/byte-breaker/`
- `Web/my-web-challenge/`

## Required Before PR

- `challenge.yml` is valid YAML and uses the right category path.
- `README.md` states the player-facing task clearly.
- `solver/` contains the intended solution notes.
- `dist/` contains all player-facing files.
- `src/` exists only if the challenge needs source or a container build context.
- The challenge has been validated end to end by the setter.

## Do Not Commit

- `.gzctf/conf.yaml`
- `.gzctf/.env`
- `.gzcli/cache/`
- local cookies, runtime logs, and machine-specific secrets

## Pull Request Notes

Every PR should include:

- event name
- category
- challenge slug
- challenge type
- intended difficulty
- short validation summary
