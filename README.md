# uptime-checker-cli

![CI](https://github.com/devcodos/uptime-checker-cli/actions/workflows/ci.yml/badge.svg)
![Gitleaks](https://github.com/devcodos/uptime-checker-cli/actions/workflows/gitleaks.yml/badge.svg)

Python CLI that checks URLs and TCP ports and reports their status. Standard library only; `pytest` for the tests.

## Usage

    python -m uptime_checker https://github.com tcp:github.com:22
    python -m uptime_checker -f targets.txt --json
    python -m uptime_checker --timeout 2 https://example.com

Targets are `http://...`, `https://...` or `tcp:HOST:PORT`. A targets file has one per line, with `#` for comments.

Exit codes: `0` all up, `1` something down, `2` bad input, so it works in scripts and pipelines.

## Development

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements-dev.txt
    pytest

## License

GPL-3.0. See the `LICENSE` file.
