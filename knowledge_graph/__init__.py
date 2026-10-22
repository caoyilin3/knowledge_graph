"""
knowledge-graph 核心引擎
零依赖，纯标准库实现的内容存储与生命周期管理
"""
from core import Engine, ContentItem, BaseStore, AuditLog, RetentionPolicy
from stores import PickleStore

__version__ = "1.0.0"
__all__ = [
    "Engine", "ContentItem", "BaseStore", "AuditLog", "RetentionPolicy",
    "PickleStore",
]
