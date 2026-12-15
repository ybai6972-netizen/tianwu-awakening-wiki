# Source import packages

This directory accepts browser-exported `gnlep-source-import/v1` JSON packages.

## Review process

1. Use the single-site TXT Import workspace to select a UTF-8 TXT file.
2. Export the JSON package. It contains the exact original source bytes as Base64, original SHA-256, chapter-level SHA-256, byte offsets, and parsed chapter text.
3. Submit the package in a GitHub Pull Request under this directory (recommended: `source-imports/<work-id>/<filename>.json`).
4. GitHub Actions validates the exact source bytes, chapter hashes, source byte ranges, chapter headings, body text, and full source coverage.
5. A successful validation does not publish the text automatically. A human must review copyright/license status and approve the PR before any source becomes public website content.

Do not place copyrighted full-text material in a public repository unless the repository owner has the rights or permission to publish it. Do not treat a successful hash check as copyright authorization.

The current validator scans JSON files directly in this directory. Subdirectories are reserved for per-work grouping and are validated recursively by the CI workflow.
