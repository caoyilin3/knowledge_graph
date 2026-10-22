"""
Pickle 存储实现
纯标准库，零依赖，本地文件持久化
"""
import pickle
import logging
from typing import List, Optional, Dict, Any

from core.base_store import BaseStore
from core.models import ContentItem


class PickleStore(BaseStore):
    """Pickle 文件存储"""

    def __init__(self, filepath: str = "data/content.pkl"):
        self.filepath = filepath
        self.logger = logging.getLogger("PickleStore")
        self._data: Dict[str, ContentItem] = {}
        self._load()

    def _load(self):
        """从文件加载"""
        try:
            with open(self.filepath, "rb") as f:
                raw = pickle.load(f)
            self._data = {k: ContentItem.from_dict(v) if isinstance(v, dict) else v
                          for k, v in raw.items()}
            self.logger.info(f"从 {self.filepath} 加载 {len(self._data)} 条内容")
        except FileNotFoundError:
            self._data = {}
            self.logger.info(f"存储文件不存在，使用空存储: {self.filepath}")
        except Exception as e:
            self.logger.error(f"加载失败: {e}")
            self._data = {}

    def flush(self) -> bool:
        """刷盘保存"""
        try:
            import os
            os.makedirs(os.path.dirname(self.filepath) or ".", exist_ok=True)
            data = {k: v.to_dict() for k, v in self._data.items()}
            with open(self.filepath, "wb") as f:
                pickle.dump(data, f)
            return True
        except Exception as e:
            self.logger.error(f"保存失败: {e}")
            return False

    def save(self, item: ContentItem) -> bool:
        self._data[item.id] = item
        return True

    def get(self, item_id: str) -> Optional[ContentItem]:
        return self._data.get(item_id)

    def delete(self, item_id: str) -> bool:
        if item_id in self._data:
            del self._data[item_id]
            return True
        return False

    def list_all(self) -> List[ContentItem]:
        return list(self._data.values())

    def query(self, **filters) -> List[ContentItem]:
        results = []
        for item in self._data.values():
            match = True
            for key, value in filters.items():
                if not hasattr(item, key) or getattr(item, key) != value:
                    match = False
                    break
            if match:
                results.append(item)
        return results

    def count(self, **filters) -> int:
        return len(self.query(**filters))
