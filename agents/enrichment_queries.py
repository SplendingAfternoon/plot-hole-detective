"""Tavily search harvest queries — Chinese sources prioritized."""

from __future__ import annotations

# Priority 1: cultivation steps per novel (Chinese)
PRIORITY_1_QUERIES = [
    '仙逆 王林 修炼境界 步骤 site:zhihu.com OR site:toutiao.com',
    '求魔 苏铭 修炼境界 灭生境 site:zhihu.com OR site:toutiao.com',
    '我欲封天 孟浩 超脱境 道源 site:zhihu.com OR site:toutiao.com',
    '一念永恒 白小纯 永恒境 修炼 site:zhihu.com OR site:toutiao.com',
    '三寸人间 王宝乐 源境 site:zhihu.com OR site:toutiao.com',
    '光阴之外 许青 煌天境 site:zhihu.com OR site:toutiao.com',
    '耳根宇宙 修炼体系 十步踏天 site:zhihu.com OR site:toutiao.com OR site:baike.baidu.com',
]

# Priority 2: cross-novel lore / side characters
PRIORITY_2_QUERIES = [
    '天逆珠 仙逆 求魔 苏铭 王林 site:zhihu.com OR site:toutiao.com',
    '灭生老人 王林 戮默 求魔 site:zhihu.com OR site:toutiao.com',
    '孟浩漂流瓶 一念永恒 白小纯 site:zhihu.com OR site:toutiao.com',
    '罗天 耳根宇宙 超脱 site:zhihu.com OR site:toutiao.com',
]

# Priority 3: steps 1-3 comparison
PRIORITY_3_QUERIES = [
    '耳根小说 修炼等级对比 仙逆 求魔 封天 site:zhihu.com',
    '耳根宇宙 修炼体系对比 site:baike.baidu.com OR site:zhihu.com',
    'site:bilibili.com 仙逆 求魔 封天 境界对照',
    'site:163.com 耳根 五部曲 穿插 时间线',
]

ALL_ENRICHMENT_QUERIES = PRIORITY_1_QUERIES + PRIORITY_2_QUERIES + PRIORITY_3_QUERIES

# Novel metadata: (cn, protagonist, pub_index, timeline_index)
NOVEL_META: dict[str, tuple[str, str, int, int]] = {
    "Renegade Immortal": ("仙逆", "Wang Lin", 1, 2),
    "Pursuit of the Truth": ("求魔", "Su Ming", 2, 1),
    "I Shall Seal the Heavens": ("我欲封天", "Meng Hao", 3, 3),
    "A Will Eternal": ("一念永恒", "Bai Xiaochun", 4, 4),
    "A World Worth Protecting": ("三寸人间", "Wang Baole", 5, 5),
    "Beyond Time": ("光阴之外", "Xu Qing", 6, 6),
}

CSV_FIELDS = [
    "Novel_en",
    "Novel_cn",
    "Protagonist",
    "Step",
    "Realm_en",
    "Realm_cn",
    "Chapter",
    "Source_url",
    "Language",
    "Pub_index",
    "Timeline_index",
    "Fan_mislabel",
]
