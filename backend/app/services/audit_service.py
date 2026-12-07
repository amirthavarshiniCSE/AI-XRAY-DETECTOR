"""Activity trail. Entries hold identifiers only: no names, ages, findings or notes."""
from datetime import datetime, timezone

from .context import Context


def record(ctx: Context, user_id, action: str, target: str | None = None) -> None:
    ctx.audit.insert({"user_id": user_id, "action": action, "target": target,
                      "created_at": datetime.now(timezone.utc)})


def list_activity(ctx: Context, user: dict, page: int, page_size: int) -> dict:
    entries, total = ctx.audit.page(user["_id"], (page - 1) * page_size, page_size)
    items = [{k: e[k] for k in ("action", "target", "created_at")} for e in entries]
    return {"items": items, "total": total, "page": page, "page_size": page_size}
