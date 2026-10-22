"""
保留策略定义
不同类型的内容有不同的保留规则
"""
from dataclasses import dataclass
from datetime import timedelta
from typing import Dict, Any


@dataclass
class RetentionPolicy:
    """保留策略"""
    content_type: str           # 内容类型
    retention_days: int = 0     # 保留天数（0 = 永久）
    auto_expire: bool = False   # 是否自动过期
    can_be_superseded: bool = False  # 是否可以被取代


# 默认策略表
DEFAULT_POLICIES: Dict[str, RetentionPolicy] = {
    "news": RetentionPolicy(
        content_type="news",
        retention_days=7,
        auto_expire=True,
        can_be_superseded=False,
    ),
    "science": RetentionPolicy(
        content_type="science",
        retention_days=0,
        auto_expire=False,
        can_be_superseded=False,
    ),
    "fake_science": RetentionPolicy(
        content_type="fake_science",
        retention_days=0,
        auto_expire=False,
        can_be_superseded=True,
    ),
    "supplement": RetentionPolicy(
        content_type="supplement",
        retention_days=0,
        auto_expire=False,
        can_be_superseded=False,
    ),
}


def get_policy(content_type: str) -> RetentionPolicy:
    """获取某类型的保留策略"""
    return DEFAULT_POLICIES.get(
        content_type,
        RetentionPolicy(content_type=content_type),
    )


def calculate_expire_time(content_type: str, created_at) -> Any:
    """根据类型和创建时间计算过期时间"""
    policy = get_policy(content_type)
    if not policy.auto_expire or policy.retention_days <= 0:
        return None
    return created_at + timedelta(days=policy.retention_days)
