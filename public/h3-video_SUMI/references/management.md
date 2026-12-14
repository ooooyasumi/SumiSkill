# Tasks & Platform Management

## Commands

Run `python3 scripts/h3_video.py` followed by one of the subcommands below. Base URL: `https://cp.compshare.cn/minimax/v2` with Bearer authentication.

| Command | API Endpoint |
| --- | --- |
| `submit --request REQUEST.json` | `POST /video_generation` |
| `status TASK_ID` or `wait TASK_ID --output FILE.mp4` | `GET /query/video_generation/{task_id}` |
| `tasks [--page N] [--page-size N] [--status STATUS] [--model MODEL]` | `GET /query/video_generation` |
| `cancel TASK_ID` | `DELETE /video_generation/{task_id}` |
| `balance` | `GET /query/point_usage_summary` |
| `packages` | `GET /query/point_packages` |
| `skills [--page N] [--page-size N] [--keyword WORD]` | `GET /skills` |
| `skill-create --request SKILL.json` | `POST /skills` |
| `skill-update SKILL_ID --request SKILL.json` | `PUT /skills/{skill_id}` |
| `skill-delete SKILL_ID` | `DELETE /skills/{skill_id}` |

`tasks --status` supports `queued`, `running`, `succeeded`, `failed`, and `cancelled`. To locate tasks in `moderating`, `scheduled`, or `blocked` states, paginate through all results and filter locally, or query directly via `status TASK_ID`. Download URLs are only returned in single-task queries or success callbacks.

## Polling, Downloading & Cancellation

- **Non-terminal states**: Keep waiting while status is `scheduled`, `moderating`, `queued`, or `running`. A task may return to `queued` after Context-IR runs, and may continue processing even when estimated remaining time shows `0`.
- **Terminal states**: `succeeded`, `failed`, `cancelled`, and `blocked`. On `failed` or `blocked`, inspect `task.error.message`. If the query HTTP request itself fails, handle it as a request error.
- **Polling behavior**: `wait` polls every 10 seconds by default with a 15-minute single-run timeout. If timed out or interrupted, resume waiting with the same `TASK_ID`. If a task succeeded and you need to download later, re-run `wait TASK_ID --output ...` to fetch a fresh download URL. If status is `succeeded` but the download URL is temporarily absent, keep polling the same ID.
- **Cancellation**: Cancellation only takes effect during server-permitted stages. Cancelling while queued for post-upscaling may skip upscaling and deliver native `768P`, leaving the task as `succeeded`. Always check the latest post-cancel status. Use `balance` as the source of truth for reserved and available credits.

## Platform Skills & Callbacks

Platform Skills are reusable prompt rule sets. Search available rules with `skills --keyword`, then pass the returned `skill_id` in your generation request. When creating a Skill, the JSON body takes `name`, `content` (supports multi-line Markdown), and optional `description`. When updating, pass all three fields explicitly (`description` may be an empty string). Official Skills cannot be deleted. Execute Skill management commands only when requested by the user.

If you have a public webhook receiver, include `callback_url` and a separately generated `callback_token` in the generation JSON. The receiver should validate `X-Callback-Token`, persist the event, respond quickly with `2xx`, and deduplicate by `task.id`, `task.status`, and `task.updated_at`. Terminal states can be double-checked via the single-task query API. For normal local workflows, polling is sufficient.

[CompShare MiniMax H3 Video Task API Documentation](https://www.compshare.cn/docs/minimax-h3/api/minimax-h3-video-api)
