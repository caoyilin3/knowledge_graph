"""
审计日志
记录所有内容操作，可追溯
"""
import json
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional


class AuditLog:
    """审计日志"""

    def __init__(self, name: str = "default"):
        self.name = name
        self.logger = logging.getLogger(f"AuditLog[{name}]")
        self.entries: List[Dict[str, Any]] = []

    def log(self, action: str, item_id: str, detail: str = ""):
        """记录一条操作日志"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "action": action,        # create / update / delete / expire / supersede / cleanup
            "item_id": item_id,
            "detail": detail,
        }
        self.entries.append(entry)
        self.logger.debug(f"[{action}] {item_id}: {detail}")

    def get_history(self, item_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """查询历史记录"""
        if item_id:
            return [e for e in self.entries if e["item_id"] == item_id]
        return self.entries.copy()

    def get_stats(self) -> Dict[str, int]:
        """统计操作次数"""
        stats: Dict[str, int] = {}
        for e in self.entries:
            action = e["action"]
            stats[action] = stats.get(action, 0) + 1
        return stats

    def export(self, filepath: str) -> bool:
        """导出为 JSON 文件"""
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(self.entries, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            self.logger.error(f"导出失败: {e}")
            return False

    def clear(self):
        """清空日志"""
        self.entries.clear()
