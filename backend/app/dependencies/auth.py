from fastapi import Header


async def get_current_user_id(x_user_id: str | None = Header(default=None)) -> str:
    """Return the active user ID (defaults to 'demo-user' until JWT auth is wired)."""
    return x_user_id or "demo-user"
