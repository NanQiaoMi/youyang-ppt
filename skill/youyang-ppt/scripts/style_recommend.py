#!/usr/bin/env python3
"""Content-driven flagship style recommendation (M12.4).

Scores the flagship Style DNAs from what the material actually is:
``brief.json`` (purpose, tone words, delivery mode) and the deck-level facts
of ``content_map.json`` (data density, quote ratio, tone, image availability).

The scoring is a plain, readable weight table — no black box: ``RULES`` names the signals, and
each preset's ``kit.recommend`` gives the points it gets for them.
``references/style-presets/recommend.md`` documents the same table and a test
keeps the two in sync (``--table`` prints it).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import style_registry  # noqa: E402

FLAGSHIPS = style_registry.flagships()


@dataclass(frozen=True)
class Facts:
    purpose: str = ""
    topic: str = ""  # title, audience, notes and thesis
    tone_text: str = ""
    delivery: str = "presenter"
    data_density: float | None = None
    quote_ratio: float | None = None
    image_availability: str | None = None


@dataclass(frozen=True)
class Rule:
    id: str  # the key of this signal in a preset's `kit.recommend`
    signal: str  # human-readable condition, shown in reasons and in recommend.md
    test: Callable[[Facts], bool]

    @property
    def deltas(self) -> dict[str, float]:
        weights = {name: style_registry.kit(name).recommend.get(self.id) for name in FLAGSHIPS}
        return {name: weight for name, weight in weights.items() if weight is not None}


# Keywords are written in lower case; the text they are looked for in may not be.
def _tone_has(*words: str) -> Callable[[Facts], bool]:
    return lambda f: any(word in f.tone_text.casefold() for word in words)


def _topic_has(*words: str) -> Callable[[Facts], bool]:
    storm = "" if "头脑风暴" not in words else "头脑风暴"  # a brainstorm is not a storm at sea
    return lambda f: any(word in f.topic.casefold().replace("头脑风暴", storm) for word in words)


# "history" is also a word for a log: version history, order history and the like are not stories of the past.
_LOG = "version|revision|release|commit|git|change|edit|order|purchase|payment|billing|transaction|credit|browser|browsing|search|chat|call|job|run|login|medical|patient"
_ENGLISH_HISTORY = re.compile(rf"(?<!\w)(?:(?:({_LOG})[\s-]+)?(?:history|histories)|historic)(?!\w)")


def _tells_history(f: Facts) -> bool:
    return any(match.group(1) is None for match in _ENGLISH_HISTORY.finditer(f.topic.casefold()))


def _density(low: float | None, high: float | None) -> Callable[[Facts], bool]:
    def test(f: Facts) -> bool:
        if f.data_density is None:
            return False
        return (low is None or f.data_density >= low) and (high is None or f.data_density < high)

    return test


RULES: tuple[Rule, ...] = (
    # --- purpose (brief.purpose)
    Rule("exec-report", "用途是经营复盘 / 进展汇报", lambda f: f.purpose in {"exec-report", "status-briefing"}),
    Rule("product-launch", "用途是产品发布", lambda f: f.purpose == "product-launch"),
    Rule("keynote", "用途是主题演讲", lambda f: f.purpose == "keynote"),
    Rule("training", "用途是培训课程", lambda f: f.purpose == "training"),
    Rule("case-study", "用途是客户案例", lambda f: f.purpose == "case-study"),
    Rule("pitch", "用途是融资路演", lambda f: f.purpose == "pitch"),
    Rule("tech-talk", "用途是技术分享", lambda f: f.purpose == "tech-talk"),
    # --- subject and audience (brief.title / audience / notes, content_map.deck.thesis)
    Rule("culture", "题材：文化 / 手艺 / 非遗", _topic_has("文化", "手艺", "手工艺", "非遗", "工匠", "匠人", "茶叶", "茶道", "诗词", "书画", "博物馆", "heritage", "handcraft")),
    Rule("community", "题材：社区 / 公益 / 市集 / 活动", _topic_has("社区", "公益", "志愿", "市集", "集市", "邻里", "街坊", "社团", "音乐节", "community", "volunteer", "neighbourhood", "neighborhood")),
    Rule("young", "对象是年轻人或学生", _topic_has("年轻", "青年", "学生", "校园", "潮流", "青春", "创作者", "student", "campus")),
    Rule("school", "题材：学校 / 儿童 / 亲子", _topic_has("学校", "小学", "中学", "幼儿园", "上学", "儿童", "孩子", "亲子", "家长", "少年", "school", "children", "kindergarten")),
    Rule("gala", "题材：年会 / 颁奖 / 庆典 / 首演", _topic_has("年会", "颁奖", "庆典", "晚宴", "晚会", "盛典", "首演", "开幕", "戏院", "剧院", "周年庆", "gala", "award", "premiere")),
    Rule("method", "题材：设计 / 建筑 / 方法论 / 工作坊", _topic_has("设计团队", "设计师", "设计课", "设计思维", "设计方法", "方法论", "工作坊", "创意", "建筑", "workshop", "design thinking", "architecture")),
    Rule("nature", "题材：文旅 / 山水 / 环保 / 城市", _topic_has("文旅", "旅游", "景区", "山水", "河流", "河道", "流域", "湿地", "森林", "生态", "环保", "环境治理", "国潮", "古镇", "城市更新", "城市发展", "园林", "tourism", "landscape", "river", "ecology", "wetland")),
    Rule("process", "题材：流程优化 / 跨部门 / 路线图 / 客户旅程", _topic_has("流程优化", "流程改造", "流程再造", "流程梳理", "业务流程", "审批流程", "办事流程", "办事大厅", "一站式", "政务服务", "跨部门流程", "跨部门配合", "部门协作", "部门协同", "路线图", "里程碑", "客户旅程", "用户旅程", "上线计划", "roadmap", "customer journey", "user journey", "cross-functional", "cross-team", "process improvement", "workflow")),
    Rule("game", "题材：游戏 / 用户增长 / 新手引导 / 闯关", _topic_has("游戏", "玩家", "闯关", "通关", "用户增长", "拉新", "留存", "用户流失", "玩家流失", "互联网产品", "新手引导", "新手村", "gamification", "gaming", "player", "onboarding", "retention", "user growth")),
    Rule("shares", "题材：预算构成 / 募资 / 共建 / 完成度", _topic_has("预算", "资金来源", "资金构成", "经费", "收入构成", "成本构成", "占比构成", "份额", "募资", "筹款", "众筹", "募捐", "捐款", "拼款", "共建", "共创计划", "项目进度", "工程进度", "完成度", "完成进度", "里程碑进度", "crowdfunding", "fundraising", "budget", "funding mix")),
    Rule("service", "题材：服务改进 / 用户体验 / 时间与效率 / 流程复盘", _topic_has("用户体验", "客户体验", "顾客体验", "服务体验", "服务改进", "服务流程", "服务设计", "排队", "等候时间", "等待时间", "时间都去哪", "时间管理", "提效", "效率提升", "流程复盘", "分镜", "故事开场", "service design", "customer experience", "user experience", "waiting time", "time management", "storyboard")),
    Rule("change", "题材：时间去向 / 改版转型 / 前后变化 / 分步计划", _topic_has("时间分配", "时间去向", "一天的时间", "省出", "省下来", "改版", "转型", "转变", "转折", "升级计划", "切换计划", "迁移计划", "搬迁", "分步计划", "分阶段", "前后对比", "作息", "日程", "time budget", "redesign", "transition plan", "migration plan", "turning point", "before and after")),
    Rule("tradeoff", "题材：取舍 / 两难 / 合作共赢 / 一体两面", _topic_has("取舍", "两难", "二选一", "利与弊", "利弊", "得与失", "得失", "权衡", "共赢", "双赢", "合伙人", "战略合作", "联名合作", "强强联合", "一体两面", "两面性", "trade-off", "tradeoff", "dilemma", "win-win", "partnership", "pros and cons", "two sides")),
    Rule("outlook", "题材：预测展望 / 风险 / 长期投入 / 小事的大影响", _topic_has("预测", "展望", "趋势判断", "风险", "隐患", "长期投入", "长期主义", "长期价值", "长期计划", "复利", "定投", "储蓄", "存钱", "未来三年", "未来五年", "未来十年", "三年规划", "五年规划", "蝴蝶效应", "小改动", "小事", "以小见大", "forecast", "outlook", "risk review", "risk assessment", "long-term", "compound interest", "small steps")),
    Rule("ranking", "题材：投票 / 排名 / 调研结果 / 话语权", _topic_has("投票", "票选", "评选", "排名", "排行", "榜单", "问卷", "调研结果", "调查结果", "民意", "话语权", "谁在说话", "发言时间", "发言时长", "金句", "声量", "survey results", "ranking", "leaderboard", "poll results", "share of voice")),
    Rule("mend", "题材：长期改进 / 维修售后 / 互助 / 传承", _topic_has("长期改进", "持续改进", "长期维护", "缝补", "修补", "修旧", "旧物", "翻新", "维修", "报修", "售后", "以旧换新", "互助", "帮扶", "传承", "接班", "老字号", "after-sales", "repair", "mending", "mutual aid", "handing down")),
    Rule("growth", "题材：客户留存 / 品牌与团队成长 / 农业食品 / 教育培养", _topic_has("回头客", "老客户", "老顾客", "客户留存", "会员留存", "客户忠诚", "复购", "品牌成长", "品牌故事", "品牌史", "创业故事", "成长史", "成长历程", "团队成长", "人才培养", "师徒", "带徒", "培养计划", "育人", "农业", "农场", "农产品", "农户", "种植", "种子", "果园", "茶园", "菜园", "园艺", "植物", "食材", "有机食品", "乡村振兴", "customer loyalty", "repeat customers", "agriculture", "farming", "orchard", "gardening", "mentoring", "brand history", "talent development")),
    Rule("people", "题材：社群与招募 / 团队文化 / 宣言倡议 / 汉字语言", _topic_has("社群", "俱乐部", "跑团", "读书会", "同好", "招募", "招聘", "入职", "企业文化", "团队文化", "组织文化", "公司价值观", "凝聚力", "宣言", "倡议", "汉字", "书法", "字体设计", "中文写作", "manifesto", "company culture", "team culture", "recruitment", "hiring", "typography", "chinese characters")),
    Rule("single", "题材：单品 / 餐饮 / 消费品 / 只讲一件东西", _topic_has("单品", "爆款", "招牌菜", "一道菜", "小吃", "早点", "早餐", "餐饮", "餐厅", "饮品", "奶茶", "甜品", "烘焙", "面包", "零食", "快消", "消费品", "新品发布", "新品上市", "一件产品", "一款产品", "signature dish", "restaurant", "food and beverage", "consumer product", "single product", "hero product")),
    Rule("rhythm", "题材：健康 / 睡眠 / 声音 / 监测 / 长期变化", _topic_has("睡眠", "失眠", "助眠", "心率", "血压", "血糖", "慢性病", "慢病", "康复", "健康管理", "心理健康", "身心健康", "情绪", "冥想", "呼吸", "压力管理", "听力", "声学", "噪声", "噪音", "播客", "音频", "监测", "波动", "潮汐", "地震", "气象", "能耗", "长期追踪", "长期跟踪", "长期变化", "insomnia", "sleep", "heart rate", "blood pressure", "wellness", "wellbeing", "mental health", "meditation", "acoustics", "podcast", "monitoring", "seismic")),
    Rule("modules", "题材：组件化与平台 / 团队协作 / 品牌识别 / 共同搭建", _topic_has("组件化", "组件库", "模块化", "设计系统", "设计规范", "平台化", "平台建设", "开放平台", "中台", "低代码", "积木", "拼装", "搭建团队", "团队协作", "团队介绍", "团队分工", "协作方式", "共同搭建", "一起搭", "品牌识别", "视觉识别", "品牌升级", "品牌焕新", "design system", "component library", "modular design", "building blocks", "platform strategy", "teamwork", "team collaboration", "brand identity", "visual identity", "rebrand")),
    Rule("origin", "题材：来历 / 根因 / 技术债 / 历史遗留", _topic_has("来历", "由来", "追根溯源", "刨根问底", "溯源", "根因", "根本原因", "深层原因", "技术债", "旧系统", "遗留系统", "历史遗留", "老代码", "旧代码", "历史包袱", "事故复盘", "故障复盘", "考古", "挖掘", "冰山", "root cause", "technical debt", "tech debt", "legacy system", "legacy code", "postmortem", "post-mortem", "origin story", "archaeology")),
    Rule("concentration", "题材：集中度 / 依赖单一 / 平衡与承重", _topic_has("集中度", "大客户依赖", "依赖单一", "过度依赖", "单一客户", "单一供应商", "单点故障", "单点风险", "鸡蛋放在一个篮子", "风险敞口", "风险分散", "分散风险", "平衡", "失衡", "负担", "承重", "concentration", "single supplier", "single point of failure", "over-reliance", "diversification", "work-life balance", "counterweight")),
    Rule("deviation", "题材：延误 / 偏差 / 错发返工 / 对不上", _topic_has("延误", "延期", "逾期", "晚点", "迟到", "偏差", "误差", "错误率", "差错", "错发", "返工", "准时率", "准点率", "质量事故", "质量问题", "不合格", "对不上", "对不齐", "口径不一", "脱节", "delay", "overdue", "on-time", "deviation", "error rate", "rework", "misalignment")),
    Rule("funnel", "题材：漏斗 / 逐层流失 / 钱或人去了哪里", _topic_has("漏斗", "转化率", "转化漏斗", "逐层", "层层", "流向", "去向", "损耗", "漏掉", "流失去了", "钱去了哪", "钱花在哪", "钱都去", "报名到", "从报名", "从投递", "能源平衡", "用水平衡", "供应链损失", "funnel", "drop-off", "conversion rate", "where the money")),
    Rule("credit", "题材：信用与口碑 / 银行保险 / 百年老店", _topic_has("信用", "诚信", "信誉", "信任", "口碑", "银行", "保险", "理财", "债券", "基金会", "信托", "公证", "账本", "百年", "老店", "年报", "证书", "credit", "banking", "insurance", "trust fund", "centenary", "annual report")),
    Rule("links", "题材：天文与探索 / 转介绍与关系网 / 知识脉络", _topic_has("天文", "星空", "观星", "星星", "星座", "宇宙", "航天", "深空", "卫星", "望远镜", "转介绍", "介绍来", "老客带新客", "口口相传", "人脉", "关系网", "合作网络", "伙伴网络", "校友", "知识地图", "知识图谱", "知识脉络", "知识网络", "学科脉络", "astronomy", "stargazing", "space exploration", "telescope", "constellation", "referral", "knowledge map", "knowledge graph")),
    Rule("vessel", "题材：瓷器与器物 / 家族与代际 / 文物修复", _topic_has("瓷", "陶艺", "陶器", "器物", "窑", "文物", "古董", "藏品", "金缮", "锔", "传家", "家族", "家史", "家谱", "几代人", "三代人", "四代人", "祖辈", "嫁妆", "老物件", "ceramic", "pottery", "heirloom", "family history", "conservation of antiques")),
    Rule("household", "题材：住户与物业 / 用电与家庭开支 / 办公空间", _topic_has("一栋楼", "整栋楼", "老楼", "楼道", "楼栋", "公寓", "宿舍", "小区", "物业", "业主", "住户", "租客", "租房", "合租", "邻居", "家务", "家庭开支", "家庭账本", "用电", "省电", "节电", "节能", "水电", "电费", "办公空间", "办公室搬迁", "办公室改造", "工位", "装修", "apartment", "household", "tenant", "electricity", "energy saving", "office space", "office move", "dormitory", "property management")),
    Rule("polish", "题材：慢工细活 / 珠宝钟表与漆器 / 收藏与高定", _topic_has("漆器", "漆盒", "漆艺", "大漆", "螺钿", "贝壳", "珍珠", "珠宝", "首饰", "钟表", "腕表", "高定", "高级定制", "奢侈品", "收藏家", "藏品", "匠心", "匠人", "慢工", "细活", "精工", "工艺美术", "lacquer", "mother-of-pearl", "jewellery", "jewelry", "watchmaking", "haute couture", "luxury", "craftsmanship")),
    Rule("swell", "题材：出海与航运 / 大促旺季 / 危机应对 / 大起大落", _topic_has("出海", "航运", "海运", "远洋", "港口", "码头", "航海", "海上", "帆船", "船队", "货轮", "海浪", "风浪", "浪潮", "巨浪", "大浪", "冲浪", "台风", "风暴", "大促", "旺季", "双十一", "双11", "危机应对", "危机公关", "抗风险", "大起大落", "渡过难关", "shipping", "maritime", "seafaring", "voyage", "ocean freight", "peak season", "black friday", "crisis response", "storm")),
    Rule("bookcraft", "题材：书籍装帧与出版 / 文具文创 / 印染 / 把零碎理出头绪", _topic_has("装帧", "旧书", "古籍", "手工书", "书籍设计", "出版社", "出版业", "印刷厂", "花纹纸", "湖染", "水拓", "文具", "手账", "手帐", "文创", "印染", "扎染", "蜡染", "染坊", "面料", "配色", "从乱到有序", "从混乱到有序", "理出头绪", "理清头绪", "一团乱", "bookbinding", "marbled", "marbling", "publishing house", "stationery", "dyeing", "textile")),
    Rule("joinery", "题材：分工协作 / 流程交接 / 系统对接与上线 / 木作与家具", _topic_has("榫卯", "斗拱", "木作", "木工", "木匠", "木构", "家具", "分工", "团队协作", "交接", "对接", "系统集成", "联调", "发布流程", "上线流程", "装配", "搭班子", "组建团队", "joinery", "carpentry", "woodwork", "furniture", "teamwork", "collaboration", "handoff", "handover", "integration")),
    Rule("storytelling", "题材：讲故事 / 人物登场 / 戏曲与民俗", _topic_has("皮影", "木偶", "剧团", "戏班", "戏曲", "折子戏", "讲故事", "说书", "民间故事", "传说", "寓言", "童话", "民俗", "庙会", "人物登场", "角色登场", "走到台前", "幕后英雄", "被看见", "shadow puppet", "puppetry", "storytelling", "folk tale", "folklore", "fable", "theatre troupe", "theater troupe")),
    Rule("imprint", "题材：标本与档案 / 摄影与影像 / 田野手记 / 慢慢积累", _topic_has("蓝晒", "标本", "档案", "底片", "胶片", "暗房", "摄影", "老照片", "影像展", "痕迹", "沉淀", "日积月累", "田野调查", "田野笔记", "手记", "sun print", "photogram", "herbarium", "specimen", "archive", "photography", "darkroom", "field notes")),
    Rule("converge", "题材：战略聚焦 / 层层筛选 / 年度取舍 / 石窟壁画与古建", _topic_has("藻井", "敦煌", "石窟", "壁画", "古建", "彩画", "战略聚焦", "聚焦", "层层筛选", "层层收", "收敛", "取舍", "做减法", "年度重点", "优先级", "只做一件", "prioritisation", "prioritization", "trade-off", "narrowing down", "mural", "strategic focus")),
    Rule("cadence", "题材：精密制造与装配线 / 交付节拍与周期 / 工时与计时 / 环环相扣", _topic_has("制造业", "精密制造", "智能制造", "产线", "生产线", "流水线", "车间", "精密加工", "工序", "工时", "节拍", "交付周期", "交付线", "准时交付", "按时交付", "产能", "精益生产", "停机", "机芯", "齿轮", "机械", "计时", "环环相扣", "manufacturing", "assembly line", "production line", "lead time", "takt", "shop floor")),
    Rule("nightlife", "题材：夜间经济 / 餐饮街区与夜市 / 门店与招牌 / 酒吧演出", _topic_has("夜间经济", "夜经济", "夜宵", "宵夜", "夜市", "大排档", "美食街", "餐饮街", "餐饮街区", "步行街", "商业街", "酒吧", "小酒馆", "精酿", "livehouse", "驻唱", "门店开业", "新店", "开店", "门头", "店招", "招牌设计", "霓虹", "打烊", "night market", "nightlife", "night economy", "street food", "storefront", "live venue")),
    Rule("pledge", "题材：竹编与编织 / 合作社 / 认领与报名 / 一起凑成一件事", _topic_has("竹编", "竹艺", "竹器", "篾匠", "编织", "手编", "草编", "藤编", "柳编", "箩筐", "合作社", "供销社", "众人拾柴", "人人出力", "出一份力", "各出一份", "齐心协力", "一起凑", "凑成", "认领", "接龙", "搭把手", "志愿队", "basketry", "basket weaving", "wickerwork", "cooperative", "pitch in", "chip in")),
    Rule("flocking", "题材：人数与规模 / 观鸟与候鸟 / 聚集与迁徙 / 团队扩张", _topic_has("观鸟", "候鸟", "鸟群", "雁阵", "飞鸟", "鸟类", "迁徙", "种群", "聚集", "聚到一起", "人数增长", "人数规模", "人员规模", "规模扩大", "团队扩张", "团队壮大", "扩编", "越来越多的人", "参与人数", "报名人数", "注册用户", "用户规模", "birdwatching", "bird migration", "murmuration", "headcount", "flock of")),
    Rule("tableware", "题材：手作与餐具食器 / 家居与生活方式 / 小店四季 / 慢生活", _topic_has("静物", "手作", "手工坊", "拉坯", "餐具", "食器", "茶具", "咖啡器具", "器皿", "花器", "餐桌", "家居", "软装", "家居用品", "生活方式", "生活美学", "慢生活", "日用品", "日常用品", "杂货铺", "小店四季", "街角小店", "买手店", "tableware", "homeware", "lifestyle", "slow living", "still life")),
    Rule("laps", "题材：运动与健身 / 训练计划 / 夏季活动 / 场馆与会员 / 距离目标", _topic_has("游泳", "泳池", "泳道", "泳队", "跳水", "水上运动", "健身", "锻炼", "运动会", "体育", "训练营", "训练计划", "体能", "马拉松", "跑步", "骑行", "夏令营", "夏季活动", "暑期班", "场馆预约", "里程目标", "swimming", "fitness", "marathon", "workout", "summer camp", "training plan")),
    Rule("ascent", "题材：年度目标与冲刺 / 登山与户外 / 滑雪与雪季 / 团队挑战", _topic_has("登山", "爬山", "雪山", "攀登", "攀岩", "登顶", "山峰", "高峰", "高原", "徒步", "越野", "户外", "滑雪", "雪季", "冰雪", "年度目标", "目标冲刺", "冲刺", "挑战赛", "团队挑战", "里程碑回顾", "mountaineering", "climbing", "hiking", "ski resort", "annual goal", "summit push")),
    Rule("dessert", "题材：占比与分成 / 甜品与蛋糕 / 庆生与周年 / 合伙与分红", _topic_has("蛋糕", "甜品店", "甜点", "巧克力", "草莓", "下午茶", "糕点", "西点", "分成", "分红", "怎么分", "分蛋糕", "利润分配", "股权分配", "合伙开店", "店庆", "生日", "庆生", "满月", "一周岁", "dessert", "patisserie", "birthday", "profit sharing", "revenue share")),
    Rule("spark", "题材：点子与灵感 / 预算消耗 / 倒计时 / 试错", _topic_has("火柴", "点子", "灵感", "头脑风暴", "火花", "点燃", "点着", "星星之火", "燃烧", "烧钱", "预算消耗", "倒计时", "试错", "brainstorm", "ideation", "spark", "ignite", "burn rate", "countdown")),
    Rule("farmland", "题材：乡村与粮食 / 梯田与耕种 / 长期积累", _topic_has("梯田", "水稻", "稻田", "稻米", "插秧", "秋收", "春耕", "耕种", "粮食", "村子", "村庄", "村里", "一亩", "亩产", "terraces", "paddy", "rice farming", "harvest", "village")),
    Rule("unfold", "题材：扇子与国风 / 品牌焕新 / 逐步展开的计划", _topic_has("扇子", "折扇", "团扇", "扇面", "屏风", "国风", "东方美学", "品牌焕新", "老品牌", "老手艺", "慢慢展开", "逐步展开", "徐徐展开", "folding fan", "unfold")),
    Rule("fathom", "题材：用户调研与洞察 / 市场深潜 / 海洋 / 看不见的问题", _topic_has("深海", "海洋", "海底", "潜水", "下潜", "深潜", "鲸", "水下", "冰山", "用户调研", "用户访谈", "用户洞察", "用户研究", "市场洞察", "深入分析", "深度分析", "看不见的", "deep dive", "deep sea", "ocean", "user research", "iceberg")),
    Rule("booklist", "题材：书架与书单 / 读书会 / 课程体系 / 知识整理", _topic_has("书架", "书单", "藏书", "借书", "借阅", "读完", "共读", "读书计划", "读书月", "课程体系", "知识库", "知识管理", "知识整理", "学习计划", "学习路径", "reading list", "reading group", "knowledge base", "curriculum")),
    Rule("rainy", "题材：雨天与天气 / 客流 / 到店 / 保障", _topic_has("下雨", "雨天", "雨季", "梅雨", "暴雨", "台风", "降雨", "防汛", "天气", "气象", "客流", "到店", "进店率", "保障计划", "保障方案", "rainy", "rainfall", "weather", "foot traffic", "footfall")),
    Rule("rivalry", "题材：竞争策略 / 价格战 / 谈判 / 博弈", _topic_has("竞争策略", "竞争对手", "竞品", "价格战", "博弈", "谈判", "对手", "应对", "攻守", "布局", "下一步棋", "棋局", "strategy", "competitor", "competitors", "price war", "negotiation", "game plan", "rival", "rivals")),
    Rule("mailing", "题材：书信与邮票 / 客户来信 / 寄语 / 城市明信片", _topic_has("邮票", "邮局", "邮政", "书信", "来信", "写信", "一封信", "家书", "寄给", "寄语", "明信片", "城市故事", "旅行计划", "五年计划", "三年计划", "postcard", "postcards", "postage", "letters from", "travel plan")),
    Rule("uplift", "题材：新业务与试点 / 起飞 / 亲子与春游 / 放手", _topic_has("风筝", "新业务", "试点", "起飞", "放飞", "腾飞", "起步", "放手", "亲子", "春游", "踏青", "春季活动", "儿童节", "pilot project", "pilot projects", "take off", "taking off", "kite festival", "spring outing")),
    Rule("turntable", "题材：音乐与播客 / 唱片 / 文化活动 / 复古", _topic_has("唱片", "黑胶", "音乐节", "音乐会", "演唱会", "播客", "歌单", "乐队", "专辑", "电台", "复古", "怀旧", "文化活动", "文化节", "listening bar", "vinyl record", "record shop", "podcast", "podcasts", "playlist", "music festival")),
    Rule("timetable", "题材：时间表与排期 / 发布计划 / 车站与出行", _topic_has("时刻表", "时间表", "排期", "日程表", "甘特", "发布计划", "上线计划", "准点", "晚点", "车站", "高铁", "火车", "地铁", "机场", "航班", "出行服务", "timetable", "departure", "departures", "launch schedule", "release schedule", "railway", "train station", "airport")),
    Rule("allocation", "题材：人手与资源分配 / 业务组合 / 组织调整 / 拼图", _topic_has("七巧板", "拼图", "拼法", "人手", "人力分配", "人员分配", "资源分配", "预算分配", "业务组合", "产品组合", "组织调整", "架构调整", "重组", "编制", "seven-piece puzzle", "jigsaw", "resource allocation", "allocation", "headcount", "portfolio mix", "reorganisation", "reorganization")),
    Rule("freight", "题材：跨境与外贸 / 供应链与物流 / 仓储交付", _topic_has("港口", "码头", "集装箱", "货轮", "货柜", "海运", "跨境", "外贸", "出口", "进口", "供应链", "物流", "仓储", "发货", "出货", "到货", "配送", "freight", "logistics", "supply chain", "cross-border", "shipment", "shipments", "warehouse", "container port")),
    Rule("lamplight", "题材：老街与灯会 / 元宵与节庆 / 点亮一条街", _topic_has("灯笼", "元宵", "灯会", "花灯", "河灯", "老街", "点亮", "亮灯", "灯火", "掌灯", "过年", "春节", "lantern festival", "lanterns", "old street", "light up the street")),
    Rule("experiment", "题材：研发与试错 / 配方与打样 / 科普", _topic_has("实验室", "做实验", "配方", "研发", "试剂", "化验", "打样", "小试", "中试", "科普", "样品", "香水", "第几次才成", "laboratory", "experiments", "formula", "prototype")),
    Rule("dimsum", "题材：早茶与点心 / 菜单与后厨 / 出餐", _topic_has("早茶", "点心", "蒸笼", "包子", "面点", "菜单", "后厨", "出餐", "新菜", "中餐", "茶楼", "厨房", "食堂", "dim sum", "new menu", "kitchen", "restaurant")),
    Rule("remedy", "题材：问题诊断与客诉整改 / 中医药 / 流程体检", _topic_has("中医", "中药", "药材", "药铺", "药方", "药柜", "养生", "诊断", "对症", "病根", "客诉", "投诉整改", "流程体检", "问题清单", "开方", "herbal", "diagnosis", "remedy", "complaints")),
    Rule("recital", "题材：团队磨合 / 音乐与艺术教育 / 练习", _topic_has("钢琴", "练琴", "琴童", "合奏", "乐团", "演奏", "磨合", "艺术教育", "音乐教育", "音乐课", "新团队", "调音", "乐器", "recital", "rehearsal", "orchestra", "pianist")),
    Rule("hive", "题材：蜂群式协作 / 集体攒出来的成果 / 养蜂", _topic_has("蜂群", "蜜蜂", "养蜂", "蜂箱", "蜂蜜", "蜂场", "采蜜", "酿蜜", "割蜜", "集体成果", "一人一份", "蜂巢", "任务清单", "还差几格", "分头去做", "honeybee", "beekeep", "swarm", "beehive")),
    Rule("season", "题材：一年一轮 / 四季与十二个月 / 循环往复 / 游乐园与文旅夜场", _topic_has("摩天轮", "游乐园", "游乐场", "主题乐园", "旋转木马", "嘉年华", "文旅夜场", "春夏秋冬", "一年四季", "十二个月", "循环往复", "周而复始", "一年一轮", "转一圈", "再来一圈", "淡旺季", "ferris wheel", "amusement park", "theme park", "carousel", "four seasons", "year-round")),
    Rule("capsule", "题材：扭蛋与盲盒 / 抽样与概率 / 玩具与潮玩", _topic_has("扭蛋", "盲盒", "抽样", "抽检", "抽奖", "抽签", "概率", "运气", "惊喜", "彩蛋", "玩具", "潮玩", "手办", "样本", "blind box", "random sampling", "probability", "toy shop")),
    Rule("chain", "题材：连锁反应 / 上下游影响 / 及时止损", _topic_has("多米诺", "骨牌", "连锁反应", "牵一发", "动全身", "上下游", "波及", "及时止损", "止损", "传导", "一环扣一环", "接连倒下", "导火索", "domino effect", "dominoes", "chain reaction", "knock-on", "ripple effect")),
    Rule("bankshot", "题材：先做哪件 / 换个角度绕过去 / 台球", _topic_has("台球", "桌球", "母球", "球杆", "走位", "清台", "连续得分", "先打哪", "先做哪", "先后顺序", "轻重缓急", "换个角度", "绕过去", "绕个弯", "billiard", "snooker", "cue ball", "another angle", "what to do first")),
    Rule("beacon", "题材：灯塔与领航 / 照亮盲区 / 预警与值守 / 长期守望", _topic_has("灯塔", "领航", "导航", "航标", "盲区", "看得多远", "看得见多远", "预警", "告警", "值守", "值班", "夜班", "瞭望", "守望", "守夜", "lighthouses", "lighthouse keeper", "beacon", "on-call", "blind spot", "lookout", "vigil")),
    Rule("zipup", "题材：两边合并与整合 / 逐项对齐 / 服装与缝纫", _topic_has("拉链", "牛仔", "服装厂", "裁缝", "缝纫", "制衣", "团队合并", "部门合并", "公司合并", "并购整合", "并购", "两边合并", "逐项对齐", "一项项对齐", "统一口径", "合拢", "咬合", "zippers", "denim", "garment", "post-merger", "merging two teams")),
    Rule("leftover", "题材：额度与余量 / 还剩多少 / 美术与写作", _topic_has("铅笔", "橡皮", "卷笔刀", "余量", "额度", "配额", "还剩多少", "剩下多少", "用掉多少", "用到哪儿了", "用到哪了", "省着用", "省着点", "精打细算", "素描", "写生", "手稿", "打草稿", "美术课", "pencils", "quota", "allowance", "what is left", "how much is left", "sketchbook")),
    Rule("picking", "题材：挑选与取舍 / 需求池 / 日料与餐饮", _topic_has("寿司", "日料", "回转", "居酒屋", "刺身", "需求池", "挑哪几个", "挑几个", "拿哪几个", "只拿几个", "先拿哪", "选哪几个", "做哪几个", "不必都要", "不是都要", "贪多", "料理", "conveyor", "omakase", "backlog", "pick and choose", "which ones to pick", "sashimi")),
    Rule("countdown", "题材：工期与截止日 / 还剩几周 / 时间管理", _topic_has("沙漏", "工期", "截止日", "截止日期", "死线", "最后几周", "最后三周", "最后两周", "还剩几周", "还剩几天", "来不及", "时间不够", "赶工", "拖延", "时间管理", "延期", "hourglasses", "deadline", "running out of time", "weeks left", "time management", "overdue")),
    Rule("accuracy", "题材：预测偏差 / 命中率 / 校准", _topic_has("射箭", "箭靶", "靶心", "脱靶", "命中率", "准不准", "预测偏差", "预测准确率", "准确率", "偏差", "校准", "瞄准", "bullseye", "off target", "on target", "forecast accuracy", "hit rate", "calibration")),
    Rule("subtract", "题材：做减法 / 停掉老项目 / 轻装上阵", _topic_has("热气球", "沙袋", "轻装上阵", "轻装", "减负", "断舍离", "停掉", "停了几件", "砍掉", "扔掉", "丢掉包袱", "包袱", "老项目下线", "精简流程", "少做几件", "hot-air balloon", "ballast", "doing less", "letting go", "travel light", "cut the dead weight")),
    Rule("trim", "题材：精简流程 / 拆掉多余环节 / 去依赖", _topic_has("叠叠木", "积木塔", "抽掉", "抽走", "多余环节", "多余的环节", "审批精简", "审批环节", "简化审批", "少几道", "砍掉几道", "流程瘦身", "拆依赖", "去依赖", "站得住", "wooden blocks", "block tower", "still stands", "fewer approvals", "cut the red tape", "remove dependencies")),
    Rule("why", "题材：追根问底 / 原因分析 / 层层拆解", _topic_has("套娃", "追根问底", "刨根问底", "原因分析", "根本原因", "五个为什么", "问到底", "一层一层", "层层拆解", "抽丝剥茧", "问题背后", "往下追问", "深挖", "root cause", "five whys", "5 whys", "nesting doll", "matryoshka", "layer by layer", "dig deeper")),
    Rule("redo", "题材：返工 / 质量复盘 / 补漏", _topic_has("毛线", "织毛衣", "棒针", "针脚", "漏了一针", "漏针", "返工复盘", "返工率", "漏了一", "退回几步", "补漏", "查漏补缺", "质量复盘", "往下拆", "拆了重来", "一针一线", "knitting", "dropped stitch", "rework before", "do it over", "stitch by stitch")),
    Rule("occupied", "题材：同时做的事太多 / 资源占满 / 先停后开", _topic_has("停车场", "停车位", "车位", "占着位", "占位", "项目太多", "同时在做", "同时开了", "在制品", "并行太多", "资源占满", "产能占满", "排满了", "停掉几个项目", "先停后开", "腾出位置", "腾位置", "parking lot", "car park", "too many projects", "work in progress", "wip limit", "at capacity", "stop starting")),
    Rule("window", "题材：限时活动 / 窗口期 / 快到期", _topic_has("冰棍", "雪糕", "融化", "化掉", "限时活动", "限时优惠", "窗口期", "快到期", "临期", "过期前", "趁早用", "优惠券到期", "保质期", "活动倒计时", "先用快到期", "popsicle", "ice lolly", "melting", "limited time", "time-limited", "before it expires", "window of opportunity")),
    Rule("squeeze", "题材：压成本 / 省钱 / 把剩下的用足", _topic_has("牙膏", "牙刷", "挤牙膏", "再挤一挤", "压成本", "压缩成本", "降本", "降低成本", "省钱", "省下来的钱", "费用压降", "压费用", "控费", "toothbrush", "cost cutting", "cost reduction", "cut costs", "cost savings", "squeeze more out")),
    Rule("ledger", "题材：账目 / 对账 / 逐笔核对", _topic_has("打算盘", "珠算", "算账", "对账", "记账", "账目", "一笔一笔", "逐笔核对", "收支明细", "收支账", "报销单", "对得上账", "账本核对", "bookkeeping", "reconcile the accounts", "every penny", "penny by penny", "balance the books")),
    Rule("strike", "题材：收尾 / 逐个攻下 / 冲刺进度", _topic_has("打保龄", "全中", "补中", "补一球", "球瓶", "球道", "扫尾", "逐个攻下", "各个击破", "还剩几件", "还剩两件", "最后几件事", "逐个拿下", "ten pins", "strike and spare", "knock them down", "last few items", "one at a time")),
    Rule("dry", "题材：分批交付 / 等待 / 验收", _topic_has("晾衣", "晾衣服", "晾干", "洗衣", "分批交付", "分批验收", "先收回来", "干了的先收", "等它干", "拧干", "挂出来", "晒衣服", "washing line", "clothesline", "hang it out to dry", "ship in batches", "deliver in batches")),
    Rule("packing", "题材：打包 / 取舍 / 版本范围", _topic_has("收拾行李", "打包行李", "行李清单", "装箱", "装不下", "带不走", "带哪几件", "留下哪件", "搬家", "轻装", "这一版带", "出差清单", "suitcase packing", "pack light", "packing list", "what to leave out", "what fits in")),
    Rule("hatch", "题材：孵化 / 试点 / 等结果", _topic_has("孵化", "孵出", "孵小鸡", "破壳", "出壳", "鸡蛋里", "母鸡", "小鸡", "点子孵化", "孵化器", "先做成一个", "焐一焐", "incubator", "hatch", "hatching ideas", "nest egg", "chicks")),
    Rule("floors", "题材：分阶段 / 升级 / 走到哪一步", _topic_has("乘电梯", "坐电梯", "楼层", "几楼", "上楼", "一层一层", "走到哪一步", "到了第几步", "还有几层", "六个阶段", "分阶段推进", "阶段进展", "逐层", "next floor", "going up", "floor by floor", "stage by stage", "which floor")),
    Rule("missingpiece", "题材：收尾 / 还差一块 / 补齐", _topic_has("只差一", "还差一", "最后一块", "差一块", "收尾", "补上缺口", "补齐缺口", "缺了一块", "凑齐", "就差", "missing piece", "last piece", "one piece short", "almost done", "fill the gap")),
    Rule("coupling", "题材：对接 / 联调 / 编组", _topic_has("对接", "联调", "接口", "接上", "没接好", "接好了", "挂上", "编组", "车厢", "货车", "车皮", "一节一节", "串起来", "集成测试", "wagon", "couple the", "hook up", "integration test", "freight", "all aboard")),
    Rule("shortboard", "题材：短板 / 瓶颈 / 薄弱环节", _topic_has("短板", "木桶", "瓶颈", "薄弱", "最弱", "拖后腿", "拖了后腿", "卡在哪", "卡住了", "堵点", "漏在哪", "漏洞在哪", "补强", "weakest link", "bottleneck", "weak spot", "shortest stave", "what holds us back")),
    Rule("unlock", "题材：试方案 / 找答案 / 解锁", _topic_has("钥匙", "开锁", "挂锁", "解锁", "试了几种", "种办法", "种方案", "找到答案", "找答案", "对的办法", "破解难题", "试错", "一个一个试", "找到关键", "unlock", "padlock", "the right key", "trial and error", "what finally worked")),
    Rule("poweron", "题材：接通 / 通电 / 启用", _topic_has("接通", "通电", "插上", "插头", "插座", "插线板", "电源", "开灯", "点亮", "一插就", "即插即用", "启用仪式", "电线", "plug in", "plug it in", "plugged", "power on", "power up", "switch it on", "lights up")),
    Rule("grewtall", "题材：长高 / 涨了多少 / 量一量", _topic_has("长颈鹿", "长高", "长了多少", "长大了多少", "涨了一截", "高了一截", "量身高", "量一量", "个头", "够得着", "够不着", "再长一", "grew taller", "grown taller", "how tall", "taller", "growth spurt", "measure up")),
    Rule("rollson", "题材：越滚越大 / 口碑 / 复利", _topic_has("雪球", "越滚越大", "滚雪球", "口碑传播", "复利", "利滚利", "从小做大", "越做越大", "一个带一个", "word of mouth", "compounding", "compound growth", "snowballing", "keeps growing")),
    Rule("savesup", "题材：攒起来 / 省钱 / 预算", _topic_has("存钱罐", "存钱", "攒钱", "攒出", "攒下", "攒够", "攒满", "省钱", "省下", "节省开支", "储蓄", "记账", "零花钱", "saving up", "savings", "save money", "saved up", "set aside")),
    Rule("whogoes", "题材：谁先走 / 放行 / 优先级", _topic_has("红绿灯", "绿灯", "红灯", "亮红灯", "亮黄灯", "放行", "先走一步", "谁先谁后", "优先级", "开绿灯", "路口", "traffic light", "green light", "red light", "go or no-go", "right of way", "priorities")),
    Rule("manyhands", "题材：分工 / 多线并行 / 一人多职", _topic_has("章鱼", "分工", "多线并行", "多线作战", "一人多职", "身兼数职", "各忙各的", "各管一摊", "忙不过来", "三头六臂", "八只手", "同时推进", "multitasking", "many hands", "division of labour", "division of labor", "in parallel")),
    Rule("drawsin", "题材：吸引力 / 获客 / 聚拢", _topic_has("磁铁", "吸引力", "吸引来", "吸过来", "获客", "拉新", "老带新", "招人", "招贤", "聚拢", "自己过来", "都过来了", "主动找上门", "attract", "drawn to", "pull people in", "customer acquisition", "referrals")),
    Rule("slowgoing", "题材：慢慢来 / 坚持 / 走到哪了", _topic_has("蜗牛", "慢慢来", "慢慢走", "一直在走", "坚持下去", "长期主义", "每天一点", "日拱一卒", "慢工", "不着急", "养成习惯", "slow and steady", "keep going", "little by little", "one step at a time", "habit")),
    Rule("adapting", "题材：因地制宜 / 入乡随俗 / 换打法", _topic_has("变色龙", "因地制宜", "入乡随俗", "本地化", "换个地方", "换身颜色", "换打法", "一地一策", "一城一策", "因人而异", "适应变化", "localization", "localisation", "adapting to")),
    Rule("together", "题材：众人合力 / 化整为零", _topic_has("蚂蚁", "人多力量大", "化整为零", "一人一点", "一人搬一点", "搬走", "分头干", "蚁群", "like ants", "ant colony", "bit by bit")),
    Rule("nightwatching", "题材：夜里有人守着", _topic_has("猫头鹰", "值夜", "半夜", "凌晨", "有人看着", "还醒着", "夜里谁在", "夜猫子", "night shift", "night owl", "while you sleep")),
    Rule("filtering", "题材：去粗取精 / 线索转化", _topic_has("咖啡", "手冲", "去粗取精", "过滤", "线索转化", "线索到成交", "条线索", "优中选优", "留下精华", "cup of coffee", "shortlist", "filtering")),
    Rule("leaping", "题材：跨越式增长 / 一次比一次远", _topic_has("袋鼠", "跨越式", "跳得更远", "一次比一次远", "一跳比一跳", "起跳", "三级跳", "大跨步", "翻番", "蓄力", "加速增长", "leap", "doubling")),
    Rule("landing", "题材：平稳上线 / 分批放量 / 落地", _topic_has("降落伞", "软着陆", "平稳落地", "平稳上线", "稳稳落地", "分批上线", "灰度发布", "灰度上线", "零故障", "空投", "soft landing", "safe landing", "phased rollout")),
    Rule("uncovering", "题材：表面和真相 / 客户的真话", _topic_has("撕海报", "撕开", "真话", "客气话", "说的和想的", "表面满意", "将就", "真实想法", "底下一层", "揭开", "under the surface", "what customers really")),
    Rule("spotlighting", "题材：只押一个 / 从一堆里挑一个", _topic_has("视幻", "错视", "只押一个", "押一个产品", "盯住", "聚光", "挑出一个", "all in on one", "single bet", "optical illusion")),
    Rule("afterglow", "题材：余温 / 哪里最热", _topic_has("热成像", "热力图", "余温", "热度", "还在聊", "哪里最热", "最受关注", "回响", "heat map", "heatmap", "afterglow", "buzz")),
    Rule("accumulating", "题材：很多小点拼成一片 / 退一步看全局", _topic_has("点彩", "一个点一个点", "拼成一片", "聚沙成塔", "退一步看", "退一步就", "看见全局", "看清全貌", "dot by dot", "the bigger picture", "step back and see")),
    Rule("inspecting", "题材：排查 / 审计 / 看清里面", _topic_has("安检", "透视", "排查", "自查", "体检报告", "隐藏的问题", "摸底", "看清里面", "without opening", "inspection", "x-ray")),
    Rule("itemizing", "题材：明细账 / 钱和时间花在哪", _topic_has("小票", "明细", "花在哪", "花到哪", "算笔账", "账单", "报销", "时间都去哪", "花销", "till receipt", "expenses", "itemized", "where the money went")),
    Rule("focusing", "题材：只做一件事 / 专注", _topic_has("光室", "专注", "只做一件事", "少即是多", "留白", "安静下来", "一件事做到底", "one thing", "less is more", "focus on what matters")),
    Rule("breaking-through", "题材：砍流程 / 攻坚突破", _topic_has("构成主义", "攻坚", "突破", "砍掉", "劈开", "打破僵局", "破局", "精简流程", "几道审批", "道审批", "breakthrough", "break the deadlock", "cut the red tape")),
    Rule("brainstorming", "题材：新点子 / 创意提案", _topic_has("孟菲斯", "歪点子", "歪一点", "创意组", "脑洞", "不按常理", "好玩", "crazy ideas", "quirky", "playful")),
    Rule("joining-up", "题材：一步步连成全貌 / 进度到哪了", _topic_has("连线画", "连点", "连点成线", "连到第几步", "看出全貌", "差最后一步", "一步步连", "join the dots", "connect the dots", "joining the dots")),
    Rule("wayfinding", "题材：流程太绕 / 找出路", _topic_has("迷宫", "绕弯", "绕了多少", "绕来绕去", "弯路", "找出路", "走不出去", "走不通", "死胡同", "a maze", "the maze", "labyrinth", "way out", "detour")),
    Rule("refolding", "题材：同样的资源换个做法", _topic_has("折纸", "纸鹤", "换个折法", "换个做法", "同一张纸", "没加人", "没加钱", "千纸鹤", "一张纸", "paper crane", "refold", "same people", "same budget")),
    Rule("either-or", "题材：三样只能要两样 / 绕回原地", _topic_has("矛盾空间", "不可能三角", "又快又好", "又好又省", "三样都要", "什么都想要", "既要又要", "回到原地", "原地打转", "自相矛盾", "死循环", "pick two", "iron triangle", "impossible triangle", "cannot have it all", "going in circles")),
    Rule("reframing", "题材：换个问法 / 同一份资料的另一种看法", _topic_has("万花筒", "换个问法", "换一种问法", "换种看法", "换一种看法", "同一份资料", "同一批数据", "重新组合", "另一种可能", "千变万化", "kaleidoscope", "reframe", "ask it differently", "new combinations")),
    Rule("interrupting", "题材：被打断 / 通知太多 / 分心", _topic_has("弹窗", "打断", "分心", "通知太多", "消息太多", "窗口太多", "多任务", "免打扰", "老电脑", "复古电脑", "pop-up", "pop ups", "notifications", "interruptions", "distraction", "do not disturb")),
    Rule("walking-in-their-shoes", "题材：去现场 / 换位思考", _topic_has("双重曝光", "去现场", "现场看看", "走访", "换位思考", "同理心", "站在客户", "跟岗", "驻场", "亲自去", "empathy", "in their shoes", "field visit", "double exposure")),
    Rule("quoting", "题材：用户原话 / 差评 / 评论", _topic_has("剪报", "原话", "差评", "用户评论", "用户留言", "吐槽", "一字不改", "一字没改", "拼贴", "他们怎么说", "in their own words", "verbatim", "customer reviews", "newspaper clippings")),
    Rule("taking-apart", "题材：拆开看由什么组成 / 报价构成", _topic_has("爆炸图", "拆开看", "拆开", "报价", "由什么组成", "组成部分", "贵在哪", "解剖", "汉堡", "exploded view", "take it apart", "taking it apart", "teardown", "anatomy of")),
    Rule("cutting-down", "题材：精简 / 删稿 / 提炼重点", _topic_has("涂黑", "删掉", "删减", "精简材料", "精简文档", "提炼重点", "划掉", "太长不看", "写短一点", "一页纸汇报", "只留三句", "redacted", "blackout poetry", "cut it down", "shorter reports", "less text")),
    Rule("root-cause", "题材：查原因 / 复盘线索 / 连起来看", _topic_has("线索墙", "线索", "查原因", "根本原因", "找出原因", "真相", "顺藤摸瓜", "来龙去脉", "复盘事故", "延误原因", "root cause", "investigation", "connect the dots", "what really happened", "red string")),
    Rule("placing-bets", "题材：明年的打算 / 有几成把握", _topic_has("塔罗", "几成把握", "有把握", "押注", "下注", "先打哪张", "一手牌", "明年的牌", "预判", "展望明年", "tarot card", "place our bets", "how sure are we", "predictions for")),
    Rule("digging-deeper", "题材：深挖需求 / 多问一层", _topic_has("刮画", "刮开", "深挖", "挖需求", "多问一层", "真实需求", "用户访谈", "没说出口", "潜力", "scratch art", "beneath the surface", "dig deeper", "user interviews", "hidden needs")),
    Rule("finding-the-leak", "题材：流失在哪一步 / 堵点漏点", _topic_has("水管", "漏在哪", "先找漏", "找漏的", "漏水", "流失在哪", "堵点", "漏点", "哪一步走掉", "转化漏斗", "跑冒滴漏", "leaky", "where we lose", "plumbing", "drop-off", "conversion funnel")),
    Rule("long-run", "题材：长期坚持 / 接力 / 留存", _topic_has("陶瓶", "古希腊", "长跑", "马拉松", "接力", "跑满五年", "坚持五年", "长期主义", "配速", "marathon", "long run", "relay", "endurance", "greek vase")),
    Rule("other-side", "题材：换位思考 / 角色分工", _topic_has("脸谱", "京剧", "戏台", "换位思考", "换到对面", "站在对方", "将心比心", "角色分工", "各部门怎么看", "同一件事两种看法", "peking opera", "in their shoes", "other side of the table", "both sides of", "who plays what")),
    Rule("year-by-year", "题材：周年 / 一年一年长起来", _topic_has("年轮", "周年回顾", "创业史", "发展历程", "一年一圈", "一路走来", "一年年长", "几十年", "公司历史", "成立十年", "tree rings", "anniversary", "year by year", "our first ten years", "company history")),
    Rule("ups-and-downs", "题材：业绩起伏 / 先跌后涨", _topic_has("过山车", "起伏", "大起大落", "谷底", "触底反弹", "先跌后涨", "忽高忽低", "淡季旺季", "冲顶", "翻得上来", "roller coaster", "ups and downs", "bounce back", "rock bottom", "volatile year")),
    Rule("sorting-kinds", "题材：用户分群 / 分门别类", _topic_has("蝴蝶", "分门别类", "用户分群", "用户分层", "客户分类", "分成几类", "几种客户", "四种人", "人群画像", "用户类型", "先分清", "butterfly", "customer segments", "segmentation", "kinds of customers")),
    Rule("lift-off", "题材：发射上线 / 轻装冲刺", _topic_has("火箭", "发射", "升空", "点火", "甩掉包袱", "冲刺上线", "试飞", "甩掉两级", "lift-off", "liftoff", "countdown", "launch day", "drop the weight")),
    Rule("party-night", "题材：年会 / 颁奖 / 庆祝", _topic_has("迪斯科", "镜面球", "年会舞会", "庆功", "联欢", "答谢会", "表彰大会", "舞会", "嗨起来", "都在发光", "party", "awards night", "celebration", "mirror ball", "dance floor")),
    Rule("leave-it-empty", "题材：只留几件 / 空出地方", _topic_has("枯山水", "石头", "只做三件事", "只留三件", "少放一块", "刚刚好", "减法", "空出来", "别再添", "搬走九件", "zen garden", "only three things", "leave it out", "less is enough")),
    Rule("close-first", "题材：扫描一圈 / 先看见", _topic_has("雷达", "扫描一圈", "扫一圈", "先看见", "早看见", "先转舵", "转舵", "离得最近", "早发现", "盯一圈", "radar", "on the radar", "early warning", "coming our way")),
    Rule("draw-to-teach", "题材：讲课 / 边画边讲", _topic_has("黑板", "粉笔", "板书", "第一课", "新人培训", "上一课", "讲课", "课堂", "教案", "公开课", "画一遍", "chalkboard", "chalk", "lesson one", "onboarding class")),
    Rule("one-note-each", "题材：共创会 / 收集意见", _topic_has("便利贴", "便签", "共创会", "意见墙", "意见收集", "收集意见", "需求整理", "一人一张", "每人写一条", "贴出来", "sticky notes", "workshop wall", "what everyone wrote")),
    Rule("piece-it-back", "题材：拼回原样 / 翻旧账", _topic_has("恐龙", "化石", "骨架", "拼回来", "拼回原样", "旧账", "挖出来", "三年前那件事", "dinosaur", "fossils", "skeleton", "piece it back together", "what really happened")),
    Rule("one-tile-short", "题材：就差一环 / 组队打牌", _topic_has("麻将", "听牌", "别拆牌", "理牌", "牌桌", "三缺一", "组队", "搭子", "团队战报", "一副好牌", "mahjong table", "one tile short", "play our hand")),
    Rule("approach", "题材：参观路线与动线 / 园林与景观 / 展陈导览 / 入口与访客", _topic_has("园林", "园子", "花园", "公园", "庭院", "造园", "景观", "参观路线", "参观动线", "游览", "游客", "访客", "导览", "动线", "展陈", "布展", "策展", "新展", "迎宾", "入口改造", "入口", "gardens", "garden tour", "courtyard", "visitor route", "wayfinding", "exhibition design", "entrance")),
    Rule("inward", "题材：阅读 / 绘本 / 夜晚与灯 / 民宿露营", _topic_has("阅读推广", "夜读", "读书会", "图书馆", "图书室", "书店", "绘本", "童话", "睡前", "夜晚", "夜间", "深夜", "一盏灯", "留灯", "民宿", "露营", "年度回顾", "层层深入", "library", "bookshop", "picture book", "bedtime", "paper lantern", "camping", "guesthouse", "year in review")),
    Rule("history", "题材：人物 / 历史 / 行业故事", lambda f: _tells_history(f) or _topic_has("人物", "历史", "口述", "往事", "纪念", "周年", "传记", "老一辈", "老工人", "守灯", "渔民", "矿工", "biography", "anniversary")(f)),
    Rule("howto", "题材：操作指南 / 说明书 / 安装维修", _topic_has("操作指南", "使用指南", "使用手册", "操作手册", "说明书", "安装", "维修", "拆装", "组装", "保养", "how to", "user guide", "assembly", "installation")),
    Rule("formal", "对象是董事会、财务或合规", _topic_has("董事会", "财务", "合规", "审计", "监管", "board of directors", "compliance", "audit")),
    # --- content_map.deck.data_density (numbers per 1,000 source characters)
    Rule("dense-data", "数据密度高（每千字 ≥ 60 个数字）", _density(60, None)),
    Rule("some-data", "数据密度中（每千字 30–60 个数字）", _density(30, 60)),
    Rule("few-numbers", "几乎没有数字（每千字 < 10 个）", _density(None, 10)),
    # --- content_map.deck.quote_ratio
    Rule("quotes", "引语占比 ≥ 10%", lambda f: (f.quote_ratio or 0) >= 0.1),
    # --- brief.delivery.mode
    Rule("reading", "阅读型交付（不上台讲）", lambda f: f.delivery == "reading"),
    Rule("self-running", "自动播放 / 视频", lambda f: f.delivery in {"self-running", "video"}),
    # --- tone words (brief.tone free text + content_map.deck.tone enum)
    Rule("tone-rigorous", "语气：数据 / 结论 / 克制 / 严谨", _tone_has("数据", "结论", "克制", "严谨", "客观", "analytical", "sober")),
    Rule("tone-reflective", "语气：安静 / 思辨 / 留白 / 人情味", _tone_has("安静", "思辨", "留白", "人情味", "叙事", "reflective")),
    Rule("tone-warm", "语气：温暖", _tone_has("温暖", "warm")),
    Rule("tone-dramatic", "语气：张力 / 震撼 / 舞台感", _tone_has("张力", "震撼", "舞台", "激动", "inspiring", "celebratory", "urgent")),
    Rule("tone-instructional", "语气：简洁 / 步骤清楚 / 耐心", _tone_has("简洁", "步骤", "耐心", "可操作", "instructional")),
    # --- content_map.deck.image_availability
    Rule("has-images", "有原文图片或计划生图", lambda f: f.image_availability in {"source-images", "generate"}),
    Rule("no-images", "无图可用", lambda f: f.image_availability == "none"),
)


@dataclass
class StyleScore:
    preset: str
    score: float
    reasons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {"preset": self.preset, "score": round(self.score, 2), "reasons": self.reasons, "summary": style_registry.kit(self.preset).summary}


def facts_from(brief: dict[str, Any] | None, content_map: dict[str, Any] | None) -> Facts:
    brief = brief or {}
    deck = (content_map or {}).get("deck") or {}
    tone_parts = [str(brief.get("tone") or "")]
    tone_parts.extend(str(t) for t in deck.get("tone") or [])
    delivery = (brief.get("delivery") or {}).get("mode") or "presenter"
    topic = " ".join(str(v or "") for v in (brief.get("title"), brief.get("audience"), brief.get("notes"), deck.get("thesis")))
    return Facts(
        purpose=str(brief.get("purpose") or ""),
        topic=topic,
        tone_text=" ".join(tone_parts),
        delivery=str(delivery),
        data_density=deck.get("data_density"),
        quote_ratio=deck.get("quote_ratio"),
        image_availability=deck.get("image_availability"),
    )


def recommend(facts: Facts) -> list[StyleScore]:
    scores = {name: StyleScore(name, 0.0) for name in FLAGSHIPS}
    for rule in RULES:
        if not rule.test(facts):
            continue
        for preset, delta in rule.deltas.items():
            scores[preset].score += delta
            sign = "+" if delta > 0 else ""
            scores[preset].reasons.append(f"{rule.signal}（{sign}{delta:g}）")
    order = {name: index for index, name in enumerate(FLAGSHIPS)}
    return sorted(scores.values(), key=lambda s: (-s.score, order[s.preset]))


def recommend_for_deck(deck: Path) -> list[StyleScore]:
    def read(name: str) -> dict[str, Any] | None:
        path = deck / name
        return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None

    return recommend(facts_from(read("brief.json"), read("content_map.json")))


def weight_table() -> str:
    head = "| 信号 | " + " | ".join(f"`{name}`" for name in FLAGSHIPS) + " |"
    rows = [head, "|---|" + "---|" * len(FLAGSHIPS)]
    for rule in RULES:
        cells = []
        for name in FLAGSHIPS:
            delta = rule.deltas.get(name)
            cells.append("" if delta is None else (f"+{delta:g}" if delta > 0 else f"{delta:g}"))
        rows.append(f"| {rule.signal} | " + " | ".join(cells) + " |")
    return "\n".join(rows)


def render_markdown(scores: list[StyleScore]) -> str:
    lines = ["# 风格推荐（按内容打分）", "", "| 名次 | 风格 | 得分 | 为什么 |", "|---|---|---|---|"]
    for rank, item in enumerate(scores, 1):
        label = f"`{item.preset}`" + (" **推荐**" if rank == 1 else "")
        why = "；".join(item.reasons) or "没有命中的信号"
        lines.append(f"| {rank} | {label} | {item.score:g} | {style_registry.kit(item.preset).summary}。{why} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Rank the flagship styles from brief.json + content_map.json")
    parser.add_argument("deck_dir", nargs="?", type=Path)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--table", action="store_true", help="print the weight table (as in recommend.md)")
    args = parser.parse_args(argv)
    if args.table:
        print(weight_table())
        return 0
    if args.deck_dir is None:
        parser.error("deck_dir is required unless --table is used")
    scores = recommend_for_deck(args.deck_dir.expanduser().resolve())
    if args.json:
        print(json.dumps([s.to_dict() for s in scores], ensure_ascii=False, indent=2))
    else:
        print(render_markdown(scores))
    return 0


if __name__ == "__main__":
    import host

    host.use_utf8_stdio()
    raise SystemExit(main())
