#!/usr/bin/env python3
"""核心引擎测试"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import logging
logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(name)s | %(message)s")

from core import Engine, AuditLog
from stores import PickleStore


def main():
    print("=" * 50)
    print("  knowledge-graph 核心引擎测试")
    print("=" * 50)

    # 初始化
    store = PickleStore("data/test.pkl")
    audit = AuditLog()
    engine = Engine(store=store, audit=audit)

    # 添加四类内容
    print("\n📥 添加内容...")
    engine.add("news-001", "OpenAI 发布 GPT-5", "OpenAI 今天发布了 GPT-5...", "news", tags=["AI"])
    engine.add("sci-001", "什么是黑洞？", "黑洞是引力极强的天体...", "science")
    engine.add("fake-001", "喝柠檬水能治癌", "网传柠檬水可以杀灭癌细胞...", "fake_science")
    engine.add("sup-001", "辟谣：柠檬水不能治癌", "柠檬水只是普通饮品，无法治癌...",
               "supplement", corrects_fake_id="fake-001")

    # 统计
    print("\n📊 当前统计:")
    stats = engine.stats()
    print(f"  总内容: {stats['total_items']}")
    print(f"  活跃内容: {stats['active_items']}")
    print(f"  类型分布: {stats['by_type']}")

    # 查询
    print("\n🔍 假科普状态:")
    fake = engine.get("fake-001")
    print(f"  状态: {fake.status}")
    print(f"  被谁取代: {fake.superseded_by}")

    # 清理
    print("\n🧹 执行清理...")
    result = engine.cleanup()
    print(f"  过期删除: {result['deleted_expired']}")
    print(f"  取代删除: {result['deleted_superseded']}")
    print(f"  剩余活跃: {result['total_active']}")

    # 审计日志
    print("\n📝 审计日志:")
    for entry in audit.get_history()[-5:]:
        print(f"  [{entry['action']}] {entry['item_id']}: {entry['detail']}")

    # 保存
    store.flush()
    print("\n✅ 测试完成，数据已保存")


if __name__ == "__main__":
    main()
