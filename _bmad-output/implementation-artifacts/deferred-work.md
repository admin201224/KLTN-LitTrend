## Deferred from: code review (2026-04-14)
- **Token counts accumulation**: Currently, `token_counts` is `dict[str, int] | None`. Multiple nodes emitting token counts might overwrite this state variable unless a custom dict merge reducer is implemented. Deferred until specific token counting logic is needed.
