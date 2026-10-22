"""
核心引擎
内容分类、保留策略匹配、过期计算、纠错替代、清理调度
"""
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

from .models import ContentItem
from .base_store import BaseStore
from .policy import get_policy, calculate_expire_time
from .audit import AuditLog


class Engine:
    """核心引擎"""

    def __init__(self, store: BaseStore, audit: Optional[AuditLog] = None):
        self.store = store
        self.audit = audit or AuditLog()
        self.logger = logging.getLogger("Engine")
        self.logger.info("核心引擎初始化完成")

    # ========== 内容操作 ==========

    def add(self, item_id: str, title: str, content: str,
            content_type: str, tags: List[str] = None,
            corrects_fake_id: str = None) -> ContentItem:
        """
        添加内容
        - 自动根据类型匹配保留策略，计算过期时间
        - 如果是补充科普，自动标记对应的假科普被取代
        """
        policy = get_policy(content_type)
        now = datetime.now()

        item = ContentItem(
            id=item_id,
            title=title,
            content=content,
            content_type=content_type,
            tags=tags or [],
            created_at=now,
            expire_at=calculate_expire_time(content_type, now),
        )
        self.store.save(item)
        self.audit.log("create", item_id, f"创建{content_type}: {title}")

        # 补充科普：自动标记假科普被取代
        if content_type == "supplement" and corrects_fake_id:
            self._mark_superseded(corrects_fake_id, item_id)

        return item

    def get(self, item_id: str) -> Optional[ContentItem]:
        return self.store.get(item_id)

    def update(self, item_id: str, **fields) -> bool:
        """更新内容"""
        item = self.store.get(item_id)
        if not item:
            return False
        for k, v in fields.items():
            if hasattr(item, k):
                setattr(item, k, v)
        self.store.save(item)
        self.audit.log("update", item_id, f"更新字段: {list(fields.keys())}")
        return True

    def delete(self, item_id: str) -> bool:
        """手动删除"""
        item = self.store.get(item_id)
        if not item:
            return False
        self.store.delete(item_id)
        self.audit.log("delete", item_id, f"手动删除: {item.title}")
        return True

    # ========== 查询 ==========

    def list_by_type(self, content_type: str) -> List[ContentItem]:
        """按类型列出活跃内容"""
        items = self.store.query(content_type=content_type, status="active")
        return sorted(items, key=lambda x: x.created_at, reverse=True)

    def search(self, keyword: str) -> List[ContentItem]:
        """关键词搜索"""
        keyword = keyword.lower()
        all_items = self.store.list_all()
        return [
            i for i in all_items
            if keyword in i.title.lower() or keyword in i.content.lower()
        ]

    # ========== 生命周期 ==========

    def _mark_superseded(self, fake_id: str, supplement_id: str):
        """标记假科普被取代"""
        fake = self.store.get(fake_id)
        if not fake:
            self.logger.warning(f"假科普 {fake_id} 不存在")
            return
        fake.status = "superseded"
        fake.superseded_by = supplement_id
        fake.related_ids.append(supplement_id)
        self.store.save(fake)
        self.audit.log("supersede", fake_id, f"被补充科普 {supplement_id} 取代")

    def cleanup(self) -> Dict[str, int]:
        """
        执行生命周期清理：
        1. 删除过期内容（如新闻）
        2. 删除已被取代的假科普
        """
        deleted_expired = 0
        deleted_superseded = 0

        all_items = self.store.list_all()
        for item in all_items:
            if item.status != "active":
                continue

            # 过期内容删除
            if item.is_expired():
                item.status = "expired"
                self.store.save(item)
                self.store.delete(item.id)
                deleted_expired += 1
                self.audit.log("expire", item.id, f"过期删除: {item.title}")

            # 已被取代的假科普删除
            elif item.is_superseded():
                self.store.delete(item.id)
                deleted_superseded += 1
                self.audit.log("delete", item.id, f"假科普已被纠正，删除: {item.title}")

        self.store.flush()
        return {
            "deleted_expired": deleted_expired,
            "deleted_superseded": deleted_superseded,
            "total_active": self.store.count(status="active"),
        }

    # ========== 统计 ==========

    def stats(self) -> Dict[str, Any]:
        """引擎统计"""
        all_items = self.store.list_all()
        active = [i for i in all_items if i.status == "active"]
        by_type: Dict[str, int] = {}
        for i in active:
            by_type[i.content_type] = by_type.get(i.content_type, 0) + 1

        return {
            "total_items": len(all_items),
            "active_items": len(active),
            "by_type": by_type,
            "audit_stats": self.audit.get_stats(),
        }
