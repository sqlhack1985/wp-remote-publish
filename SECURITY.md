# Security Policy

## Supported versions

| Version | Supported |
| ------- | --------- |
| 0.1.x   | yes       |

## Reporting a vulnerability

Please open a **private** security advisory on GitHub, or email the maintainer via the GitHub profile contact options.

Do **not** open a public issue for secret leaks or remote-publish auth bypasses.

## Security notes for operators

1. Always set a long random `RP_SECRET` before uploading `remote-publish.php`.
2. Keep `secret.txt` out of git and out of web-accessible directories.
3. Prefer HTTPS endpoints only.
4. Restrict server access logs that may store request headers if possible.
5. Rotate secrets after staff changes or suspected leaks.

## Auth model

This project uses a shared secret header (`X-RP-Secret`) compared with `hash_equals`. Anyone with the secret can create posts as the configured author. Treat the secret like an API key.
