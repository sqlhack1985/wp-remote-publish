# wp-remote-publish

[![CI](https://github.com/sqlhack1985/wp-remote-publish/actions/workflows/ci.yml/badge.svg)](https://github.com/sqlhack1985/wp-remote-publish/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Tiny **open-source** toolkit for remote WordPress publishing:

- `wordpress/remote-publish.php` — secret-authenticated JSON endpoint
- `cli.py` — local CLI to probe categories and publish one article

Designed for maintainers and developers who need a small, auditable remote publish path (draft/publish), without installing a heavy plugin stack.

> Maintainer: [@sqlhack1985](https://github.com/sqlhack1985) (primary maintainer)

## Features

- Shared-secret auth via `X-RP-Secret` (constant-time compare)
- Actions: `info` / `categories` / `publish`
- Publish from local `.txt` / `.md` files
- No Composer / no Node required for the CLI (Python 3 stdlib)

## Quick start

### 1) Initialize local secret

```bash
python3 cli.py init
```

This writes `secret.txt` and syncs `RP_SECRET` inside `wordpress/remote-publish.php`.

### 2) Upload endpoint

Upload `wordpress/remote-publish.php` to your WordPress root (same level as `wp-load.php`), or into `wp-content/`.

Endpoint examples:

- `https://example.com/remote-publish.php`
- `https://example.com/wp-content/remote-publish.php`

### 3) Probe site

```bash
python3 cli.py info --url https://example.com/remote-publish.php
```

### 4) Publish one article (default: draft)

```bash
python3 cli.py publish \
  --url https://example.com/remote-publish.php \
  --file examples/hello.txt \
  --category-id 1 \
  --status draft
```

## Security

- Treat `secret.txt` and `RP_SECRET` as credentials.
- Do not commit real secrets. Keep `secret.txt` gitignored.
- Prefer HTTPS.
- Rotate secret if leaked; re-upload PHP after rotation.
- See [SECURITY.md](SECURITY.md).

## Project layout

```text
wp-remote-publish/
  cli.py
  wordpress/remote-publish.php
  examples/hello.txt
  LICENSE
  SECURITY.md
  CHANGELOG.md
```

## Development

```bash
python3 -m py_compile cli.py
php -l wordpress/remote-publish.php
```

## Roadmap

- [ ] Optional Application Password mode
- [ ] Media upload helper
- [ ] GitHub Action example for draft publishing from PRs

## License

MIT © contributors
