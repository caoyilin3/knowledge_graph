"""
存储抽象接口
所有存储实现都要继承这个基类
"""
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any

from .models import ContentItem


class BaseStore(ABC):
    """存储抽象基类"""

    @abstractmethod
    def save(self, item: ContentItem) -> bool:
        """保存或更新一条内容"""
        pass

    @abstractmethod
    def get(self, item_id: str) -> Optional[ContentItem]:
        """根据 ID 获取内容"""
        pass

    @abstractmethod
    def delete(self, item_id: str) -> bool:
        """删除内容"""
        pass

    @abstractmethod
    def list_all(self) -> List[ContentItem]:
        """列出所有内容"""
        pass

    @abstractmethod
    def query(self, **filters) -> List[ContentItem]:
        """按条件查询"""
        pass

    @abstractmethod
    def count(self, **filters) -> int:
        """统计数量"""
        pass

    @abstractmethod
    def flush(self) -> bool:
        """持久化刷盘"""
        pass
