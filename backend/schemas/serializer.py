def document_Entity(item) -> dict:
    return {
        "id": str(item["_id"]),
        "title": item["title"],
        "description": item["description"],
        "department": item["department"],
        "document_type": item["document_type"],
        "version": item["version"],
        "status": item["status"],
        "file_url": item.get("file_url"),
        "is_processed": item.get("is_processed", False),
        "chats": item.get("chats", []),
    }


def documentsEntity(items) -> list:
    return [document_Entity(item) for item in items]