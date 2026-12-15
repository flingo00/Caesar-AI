# Configuration

Copy `.env.example` to `.env`. Environment variables:

| Variable | Purpose |
|---|---|
| CAESAR_MODE | `auto`, `local`, or `cloud` |
| CAESAR_LOCAL_BASE_URL | Local API base URL |
| CAESAR_LOCAL_MODEL | Local model identifier |
| CAESAR_CLOUD_BASE_URL | Cloud API base URL |
| CAESAR_CLOUD_MODEL | Cloud model identifier |
| CAESAR_CLOUD_API_KEY | Cloud API key; keep private |
| CAESAR_HISTORY_PATH | JSON history path |
| CAESAR_REQUEST_TIMEOUT | Request timeout in seconds |

In `auto` mode Caesar tries local first, then cloud if a cloud key is configured. Explicit local/cloud modes do not switch providers.
