"""
Qdrant Maintenance Utilities
Xóa các run collections cũ để giảm thời gian startup Qdrant.
"""
import logging
from qdrant_client import AsyncQdrantClient
from backend.app.core.config import get_settings

logger = logging.getLogger(__name__)


async def cleanup_old_run_collections(keep_last_n: int = 10) -> dict:
    """
    Xóa các Qdrant collections có tên dạng 'run_*' (collections tạm của từng analysis run).
    Giữ lại N collections gần nhất (theo tên lexicographic ~ thứ tự UUID).
    Gọi khi startup để tránh Qdrant mất nhiều thời gian load hàng chục collections cũ.

    Args:
        keep_last_n: số run collections giữ lại (default: 10)

    Returns:
        dict summary {"deleted": int, "kept": int, "errors": int}
    """
    settings = get_settings()
    client = AsyncQdrantClient(url=settings.QDRANT_URL, timeout=10.0)

    deleted = 0
    kept = 0
    errors = 0

    try:
        # Lấy danh sách tất cả collections
        response = await client.get_collections()
        all_collections = [c.name for c in response.collections]

        # Lọc chỉ lấy run_* collections
        run_collections = sorted(
            [name for name in all_collections if name.startswith("run_")]
        )

        total_runs = len(run_collections)

        if total_runs <= keep_last_n:
            logger.info(
                f"Qdrant cleanup: {total_runs} run collections found, "
                f"≤ {keep_last_n} threshold, skipping."
            )
            await client.close()
            return {"deleted": 0, "kept": total_runs, "errors": 0}

        # Collections cần xóa: tất cả trừ N cái mới nhất
        to_delete = run_collections[: total_runs - keep_last_n]
        to_keep = run_collections[total_runs - keep_last_n :]

        logger.info(
            f"Qdrant cleanup: {total_runs} run collections found. "
            f"Deleting {len(to_delete)}, keeping {len(to_keep)}."
        )

        for name in to_delete:
            try:
                await client.delete_collection(name)
                deleted += 1
                logger.debug(f"Deleted collection: {name}")
            except Exception as e:
                logger.warning(f"Failed to delete collection '{name}': {e}")
                errors += 1

        kept = len(to_keep)
        logger.info(
            f"Qdrant cleanup done: deleted={deleted}, kept={kept}, errors={errors}"
        )

    except Exception as e:
        logger.warning(f"Qdrant cleanup failed (non-fatal): {e}")
    finally:
        await client.close()

    return {"deleted": deleted, "kept": kept, "errors": errors}


async def list_run_collections() -> list[str]:
    """Trả về danh sách tên tất cả run_* collections hiện có trong Qdrant."""
    settings = get_settings()
    client = AsyncQdrantClient(url=settings.QDRANT_URL, timeout=10.0)
    try:
        response = await client.get_collections()
        return sorted(
            [c.name for c in response.collections if c.name.startswith("run_")]
        )
    except Exception as e:
        logger.warning(f"list_run_collections failed: {e}")
        return []
    finally:
        await client.close()


async def delete_run_collection(run_id: str) -> bool:
    """Xóa một run collection cụ thể sau khi pipeline hoàn thành."""
    collection_name = f"run_{run_id}"
    settings = get_settings()
    client = AsyncQdrantClient(url=settings.QDRANT_URL, timeout=10.0)
    try:
        await client.delete_collection(collection_name)
        logger.info(f"Deleted run collection: {collection_name}")
        return True
    except Exception as e:
        logger.warning(f"Failed to delete run collection '{collection_name}': {e}")
        return False
    finally:
        await client.close()


async def delete_all_run_collections() -> dict:
    """
    Xóa TOÀN BỘ run_* collections trong Qdrant (để reset startup âm đạo ~2phút).
    Dùng khi Qdrant bị overload với quá nhiều collections cũ.

    Cảnh báo: không thể undo. Chỉ gọi khi biết chắc cần reset hoàn toàn.

    Returns:
        dict {"deleted": int, "errors": int, "collections_removed": list[str]}
    """
    settings = get_settings()
    client = AsyncQdrantClient(url=settings.QDRANT_URL, timeout=10.0)

    deleted = 0
    errors = 0
    removed_names = []

    try:
        response = await client.get_collections()
        run_collections = [
            c.name for c in response.collections if c.name.startswith("run_")
        ]

        if not run_collections:
            logger.info("delete_all_run_collections: no run_* collections found, nothing to delete.")
            return {"deleted": 0, "errors": 0, "collections_removed": []}

        logger.warning(
            f"delete_all_run_collections: about to DELETE ALL {len(run_collections)} run_* collections!"
        )
        for name in run_collections:
            try:
                await client.delete_collection(name)
                deleted += 1
                removed_names.append(name)
                logger.debug(f"Deleted: {name}")
            except Exception as e:
                logger.warning(f"Failed to delete '{name}': {e}")
                errors += 1

        logger.info(
            f"delete_all_run_collections done: deleted={deleted}, errors={errors}"
        )

    except Exception as e:
        logger.error(f"delete_all_run_collections failed: {e}")
    finally:
        await client.close()

    return {"deleted": deleted, "errors": errors, "collections_removed": removed_names}
