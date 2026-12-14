"""Site-wide build settings.

Cloudflare Web Analytics (prepared 2026-12-14, not live yet).
CF_ANALYTICS_TOKEN is the Web Analytics site token from Wilbur's Cloudflare
account. Leave it empty until he provides it: an empty string means no beacon
is written and every built page stays byte-identical to the build without
analytics. Never commit a guessed or placeholder token.
"""

CF_ANALYTICS_TOKEN = "b3fdc07a4dbc49a5bd872ef7846f62cc"
