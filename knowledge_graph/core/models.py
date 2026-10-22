"""
数据模型
"""
from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List
from datetime import datetime


@dataclass
class ContentItem:
    """内容条目"""
    id: str
    title: str
    content: str
    content_type: str            # news / science / fake_science / supplement
    created_at: datetime = field(default_factory=datetime.now)
    tags: List[str] = field(default_factory=list)
    status: str = "active"     # active / superseded / deleted / expired

    # 生命周期
    expire_at: Optional[datetime] = None
    superseded_by: Optional[str] = None
    related_ids: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "content_type": self.content_type,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
            "expire_at": self.expire_at.isoformat() if self.expire_at else None,
            "superseded_by": self.superseded_by,
            "tags": self.tags,
            "related_ids": self.related_ids,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ContentItem":
        if isinstance(data.get("created_at"), str):
            data["created_at"] = datetime.fromisoformat(data["created_at"])
        if data.get("expire_at") and isinstance(data["expire_at"], str):
            data["expire_at"] = datetime.fromisoformat(data["expire_at"])
        return cls(**data)

    def is_expired(self) -> bool:
        if self.expire_at is None:
            return False
        return datetime.now() > self.expire_at

    def is_superseded(self) -> bool:
        return self.superseded_by is not None
