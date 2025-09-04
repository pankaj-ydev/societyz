from server.models import RoomListing

def _build_grid(prefix: str, start: int, end: int):
    """
    Create a full grid for a building prefix (A/B/C).
    If a room exists in DB -> use its status.
    If missing -> treat as 'off' (inactive).
    """
    qs = RoomListing.objects.filter(room_no__startswith=f"{prefix}-").values("room_no", "status")
    status_map = {row["room_no"]: row["status"] for row in qs}

    grid = []
    for num in range(start, end + 1):
        room_code = f"{prefix}-{num}"
        status = status_map.get(room_code, "off")  # default OFF if not present
        grid.append({"code": room_code, "status": status})
    return grid