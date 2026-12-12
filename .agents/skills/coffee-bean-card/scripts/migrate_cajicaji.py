#!/usr/bin/env python3
"""Migrate and clean historical coffee data from 咖记咔叽 JSON backup into coffee-journal."""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from db_ops import CoffeeDB, DEFAULT_DATA_ROOT  # noqa: E402

BACKUP_PATH = Path("/home/antigravity/upload/咖记咔叽-数据备份-2026-12-12.json")


def build_seed_dictionaries() -> dict[str, list[dict[str, Any]]]:
    roasters = [
        {
            "id": "roaster_pincle",
            "canonical_name": "PINCLE",
            "aliases": ["pincle拼一口", "PINCLE"],
            "city": None,
            "country": "中国",
            "typical_channels": ["抖音", "淘宝"],
            "style_tags": ["浅烘", "果香调", "手冲友好"],
            "notes": "原备份中存在 PINCLE 与 pincle拼一口 两个写法，已归并。涵盖 T2 价位手冲拼配与新产季埃塞单品。",
        },
        {
            "id": "roaster_gongsheng",
            "canonical_name": "共生咖啡",
            "aliases": ["共生咖啡"],
            "city": None,
            "country": "中国",
            "typical_channels": ["抖音"],
            "style_tags": ["口粮性价比", "浅烘"],
            "notes": "T1 口粮档常见网购烘焙商。",
        },
        {
            "id": "roaster_hangcui",
            "canonical_name": "HANGCUI COFFEE",
            "aliases": ["夯萃", "HANGCUI COFFEE"],
            "city": None,
            "country": "中国",
            "typical_channels": ["抖音"],
            "style_tags": ["极浅烘", "口粮瑰夏"],
            "notes": "提供明确 Agtron 色值标注（如 95.4），性价比突出。",
        },
        {
            "id": "roaster_quinn",
            "canonical_name": "Quinn coffee",
            "aliases": ["Quinn coffee"],
            "city": None,
            "country": "中国",
            "typical_channels": ["小程序"],
            "style_tags": ["定制批次", "日晒甜感"],
            "notes": "通过萃趣购入花魁 11 定制日晒，属于 T1 口粮性价比档。",
        },
        {
            "id": "roaster_xinlu",
            "canonical_name": "辛鹿",
            "aliases": ["辛鹿"],
            "city": None,
            "country": "中国",
            "typical_channels": ["淘宝"],
            "style_tags": ["同豆不同烘度", "大众精品"],
            "notes": "同一支古吉乌拉嘎 Lecho 处理站 TOH 冠军批次，分别尝试过浅度与极浅两种烘度，适合做烘焙度对比。",
        },
        {
            "id": "roaster_hechuan",
            "canonical_name": "河川水流",
            "aliases": ["河川水流"],
            "city": None,
            "country": "中国",
            "typical_channels": ["淘宝"],
            "style_tags": ["信息透明", "浅烘标注Agtron", "冲煮参数详尽"],
            "notes": "豆卡信息极规范：完整标注产区、海拔、品种、采收月份、Agtron 色值与 V60 冲煮建议。",
        },
        {
            "id": "roaster_riguangcheng",
            "canonical_name": "日光城",
            "aliases": ["日光城 青岛", "日光城"],
            "city": "青岛",
            "country": "中国",
            "typical_channels": ["线下门店"],
            "style_tags": ["高阶特处", "趣味风味"],
            "notes": "青岛精品烘焙品牌，T4 档哥伦比亚氮气定向发酵米兰西瓜风味辨识度极强。",
        },
        {
            "id": "roaster_bigsur",
            "canonical_name": "BIG SUR",
            "aliases": ["BIG SUR COFFEE", "BIG SUR"],
            "city": None,
            "country": "中国",
            "typical_channels": ["线下门店"],
            "style_tags": ["产地直采", "微批次选品", "长养豆期"],
            "notes": "原备份有 BIG SUR 与 BIG SUR COFFEE 两种写法，已归并。注重埃塞产地杯测盲选，建议养豆期偏长（约 30 天+），豆卡背景故事扎实。",
        },
        {
            "id": "roaster_flying_hippo",
            "canonical_name": "FLYING HIPPO",
            "aliases": ["FLYING HIPPO"],
            "city": None,
            "country": "中国",
            "typical_channels": ["京东"],
            "style_tags": ["小包装尝鲜"],
            "notes": "提供 50g 小包装试喝装，方便低门槛尝鲜。",
        },
        {
            "id": "roaster_iris",
            "canonical_name": "IRIS COFFEE",
            "aliases": ["IRIS COFFEE", "IRIS咖啡"],
            "city": None,
            "country": "中国",
            "typical_channels": ["抖音"],
            "style_tags": ["口粮性价比", "高容错", "故事详实"],
            "notes": "原备份有 IRIS COFFEE 与 IRIS咖啡 两种写法，已归并。在 T1 口粮档表现稳定（淡雪白桃高容错、话梅糖故事扎实）。",
        },
        {
            "id": "roaster_ye",
            "canonical_name": "YE COFFEE",
            "aliases": ["YE COFFEE", "烨咖啡"],
            "city": None,
            "country": "中国",
            "typical_channels": ["其他"],
            "style_tags": ["中烘SOE"],
            "notes": "花魁 SOE 实喝体验偏一般，降温后杂味较多。",
        },
        {
            "id": "roaster_xiaofeiji",
            "canonical_name": "小飞机咖啡",
            "aliases": ["小飞机咖啡"],
            "city": None,
            "country": "中国",
            "typical_channels": ["淘宝"],
            "style_tags": ["手冲拼配", "口粮性价比"],
            "notes": "尝试过三产国拼配「野地温泉」，T1 口粮价位。",
        },
        {
            "id": "roaster_moorimoto",
            "canonical_name": "moorimoto",
            "aliases": ["moorimoto", "莫里曼托"],
            "city": None,
            "country": "中国",
            "typical_channels": ["其他"],
            "style_tags": ["极致口粮"],
            "notes": "耶加雪菲 SOE 单价低至 ¥0.09/g，属于超低价位口粮。",
        },
    ]

    origins = [
        {
            "id": "et",
            "level": "country",
            "name_zh": "埃塞俄比亚",
            "name_en": "Ethiopia",
            "parent_id": None,
            "altitude_range": "1500–2400m",
            "typical_flavors": ["白花", "柑橘", "佛手柑", "水蜜桃", "莓果"],
            "terroir_notes": "阿拉比卡咖啡的发源地，拥有极高的基因多样性（原生种 Heirloom 及 JARC 选育编号）。普遍高海拔种植，小农模式搭配水洗/日晒处理站（Washing Station）运作。水洗多呈茉莉、柠檬、红茶般清澈感，日晒常带来爆棚的桃子、草莓与热带果香。",
        },
        {
            "id": "et_guji",
            "level": "region",
            "name_zh": "古吉",
            "name_en": "Guji",
            "parent_id": "et",
            "altitude_range": "1800–2500m",
            "typical_flavors": ["水蜜桃", "草莓", "玫瑰花", "杏桃", "柑橘"],
            "terroir_notes": "位于埃塞俄比亚南部奥罗米亚州，过去常归入西达玛销售，近年因风味辨识度极高而独立成一线精品产区。高海拔与肥沃红土赋予豆子饱满甜感与奔放的核果、莓果香气，包含罕贝拉、乌拉嘎、安娜索拉等明星次产区。",
        },
        {
            "id": "et_guji_hambela",
            "level": "subregion",
            "name_zh": "罕贝拉",
            "name_en": "Hambela Wamena",
            "parent_id": "et_guji",
            "altitude_range": "2000–2350m",
            "typical_flavors": ["草莓糖", "水蜜桃", "玫瑰花", "热带水果"],
            "terroir_notes": "古吉西部极高海拔核心次产区，昼夜温差大、咖啡樱桃成熟缓慢，糖分积累极高。著名“花魁（Buku）”批次即出自罕贝拉的 Buku Abel 等处理站。",
        },
        {
            "id": "et_guji_uraga",
            "level": "subregion",
            "name_zh": "乌拉嘎",
            "name_en": "Uraga",
            "parent_id": "et_guji",
            "altitude_range": "2100–2500m",
            "typical_flavors": ["水蜜桃", "覆盆子", "蔓越莓", "玫瑰花", "花蜜"],
            "terroir_notes": "古吉北部海拔极高的顶级精品次产区（常见 2200–2500m），低温慢熟造就极高的糖分密度与精致花果酸质，Lecho（荔秋）等明星处理站屡在埃塞 TOH 大赛折桂。",
        },
        {
            "id": "et_guji_anasora",
            "level": "subregion",
            "name_zh": "安娜索拉",
            "name_en": "Anasora",
            "parent_id": "et_guji",
            "altitude_range": "1900–2350m",
            "typical_flavors": ["茉莉花", "柑橘", "核果", "蜂蜜"],
            "terroir_notes": "位于古吉高海拔地带，以清雅花香、明亮柑橘酸质与干净甜感著称，水洗与日晒皆有稳定精品表现。",
        },
        {
            "id": "et_yirgacheffe",
            "level": "region",
            "name_zh": "耶加雪菲",
            "name_en": "Yirgacheffe",
            "parent_id": "et",
            "altitude_range": "1800–2300m",
            "typical_flavors": ["茉莉花", "佛手柑", "柠檬", "白桃", "伯爵茶"],
            "terroir_notes": "全球手冲爱好者的经典启蒙产区。水洗耶加雪菲以如香水般的白花香、佛手柑与明亮柠檬酸质闻名，口感轻盈干净如花果茶。",
        },
        {
            "id": "et_yirgacheffe_gedeb",
            "level": "subregion",
            "name_zh": "格德布",
            "name_en": "Gedeb",
            "parent_id": "et_yirgacheffe",
            "altitude_range": "2000–2350m",
            "typical_flavors": ["细腻白花", "甜橙", "蜂蜜", "白桃"],
            "terroir_notes": "耶加雪菲最南端、海拔最高的次产区之一（常见 2100–2350m），聚集了沃卡（Worka）、班可果丁丁、哈罗贝提等顶级微产区。极高海拔让水洗豆兼具凌厉优雅的花香与扎实蜂蜜甜感。",
        },
        {
            "id": "et_sidama",
            "level": "region",
            "name_zh": "西达玛",
            "name_en": "Sidama",
            "parent_id": "et",
            "altitude_range": "1800–2350m",
            "typical_flavors": ["杏桃", "桃子", "甜橙", "花蜜", "莓果"],
            "terroir_notes": "埃塞南部老牌精品大产区，海拔跨越广且微气候丰富（如本萨 Bensa、阿贝格纳 Arbegona）。近年来在埃塞 COE 与 TOH（收获季风味大赛）屡获冠军，风格常兼具优雅花香与厚实果汁感。",
        },
        {
            "id": "et_sidama_arbegona",
            "level": "subregion",
            "name_zh": "阿贝格纳",
            "name_en": "Arbegona",
            "parent_id": "et_sidama",
            "altitude_range": "2100–2350m",
            "typical_flavors": ["杏桃", "水蜜桃果肉", "甜橙", "苹果汁"],
            "terroir_notes": "西达玛东部极高海拔次产区（常在 2200–2300m+），低温慢熟让豆体紧实、酸质精致明亮，果肉感与甜度非常突出。",
        },
        {
            "id": "rw",
            "level": "country",
            "name_zh": "卢旺达",
            "name_en": "Rwanda",
            "parent_id": None,
            "altitude_range": "1500–2200m",
            "typical_flavors": ["红苹果", "黑李/话梅", "红茶", "焦糖", "深色水果"],
            "terroir_notes": "素有“千丘之国”之称的东非高海拔产国，以肥沃火山土壤与波旁（尤其是红波旁）品种著称。水洗卢旺达常带有清爽苹果酸、红茶质感与话梅/焦糖般的圆润甜感。",
        },
        {
            "id": "rw_north",
            "level": "region",
            "name_zh": "北部省",
            "name_en": "Northern Province",
            "parent_id": "rw",
            "altitude_range": "1800–2100m",
            "typical_flavors": ["富士苹果", "黑话梅", "黑巧克力", "焦糖"],
            "terroir_notes": "卢旺达高海拔火山山区之一，雨量充沛、光照充足，产出的水洗与日晒波旁兼具干净度与深色水果醇厚感。",
        },
        {
            "id": "rw_north_gicumbi",
            "level": "subregion",
            "name_zh": "吉昆比县",
            "name_en": "Gicumbi",
            "parent_id": "rw_north",
            "altitude_range": "1800–2000m",
            "typical_flavors": ["富士苹果", "黑话梅", "深色水果", "焦糖"],
            "terroir_notes": "卢旺达北部省高海拔核心县，著名女性运营庄园 NOVA Coffee 便坐落于此。",
        },
        {
            "id": "rw_west",
            "level": "region",
            "name_zh": "西部省",
            "name_en": "Western Province",
            "parent_id": "rw",
            "altitude_range": "1800–2200m+",
            "typical_flavors": ["苹果", "红糖", "栗子", "红茶", "甜美核果"],
            "terroir_notes": "紧邻基伍湖（Lake Kivu）流域并与刚果接壤，拥有肥沃火山土与纽恩威国家森林（Nyungwe National Forest）调节出的温润多雾小气候，是卢旺达最负盛名的精品咖啡带之一。",
        },
        {
            "id": "rw_west_nyamasheke",
            "level": "subregion",
            "name_zh": "尼亚马谢凯",
            "name_en": "Nyamasheke",
            "parent_id": "rw_west",
            "altitude_range": "2000–2200m+",
            "typical_flavors": ["苹果", "栗子", "红糖", "温暖甜感"],
            "terroir_notes": "位于基伍湖畔、纽恩威国家森林正下方下坡处，西与刚果接壤。海拔高达 2000–2200m+，年降水量 1300–1400mm，火山土肥沃；森林汇集云层形成多雾小气候，既延缓咖啡樱桃成熟以积累糖分，又保护咖啡免受极端气候影响，是知名 Kanzu 处理厂所在地。",
        },
        {
            "id": "co",
            "level": "country",
            "name_zh": "哥伦比亚",
            "name_en": "Colombia",
            "parent_id": None,
            "altitude_range": "1400–2100m",
            "typical_flavors": ["柑橘", "焦糖", "热带水果", "西瓜/蜜瓜（特殊发酵）"],
            "terroir_notes": "安第斯山脉贯穿全境，微气候多样且几乎全年有产季。除传统均衡甜感的水洗豆外，哥伦比亚更是全球实验性发酵处理法（厌氧、氮气、热冲击、果肉共发酵等）的前沿创新中心。",
        },
        {
            "id": "cn",
            "level": "country",
            "name_zh": "中国",
            "name_en": "China",
            "parent_id": None,
            "altitude_range": "1000–1800m",
            "typical_flavors": ["坚果", "红糖", "草本", "温润果酸"],
            "terroir_notes": "中国咖啡主要产于云南，近年随着精品化与处理法升级，已广泛应用于手冲单品与风味平衡拼配。",
        },
        {
            "id": "cn_yunnan",
            "level": "region",
            "name_zh": "云南",
            "name_en": "Yunnan",
            "parent_id": "cn",
            "altitude_range": "1200–1700m",
            "typical_flavors": ["红糖", "坚果", "温润水果", "茶感"],
            "terroir_notes": "中国最大咖啡产区（普洱、保山、临沧、德宏等），以卡蒂姆为种植主力，近年亦有瑰夏、铁皮卡等精品品种。在拼配中常提供温和底味与平衡醇厚度。",
        },
    ]

    producers = [
        {
            "id": "prod_yaye_testi",
            "producer_type": "washing_station",
            "name_zh": "Yaye-Testi 处理站",
            "name_en": "Yaye-Testi Washing Station",
            "origin_id": "et_sidama_arbegona",
            "story_notes": "位于西达玛阿贝格纳高海拔（约 2300m）的精品处理站，隶属埃塞知名生豆体系 Testi，以高架床精致日晒与水洗微批次著称。",
            "highlights": ["高海拔 2300m", "Testi 旗下微批次"],
        },
        {
            "id": "prod_testi",
            "producer_type": "exporter",
            "name_zh": "Testi 处理站体系",
            "name_en": "Testi Coffee / Trading",
            "origin_id": "et",
            "story_notes": "埃塞俄比亚极具声誉的家族式精品生豆出口与处理站运营方，在西达玛、古吉、耶加雪菲拥有多座高海拔处理站，品控稳定，是众多国内精品烘焙商（如 BIG SUR）产地行杯测选品的重点合作方。",
            "highlights": ["埃塞一线精品生豆体系", "水洗与日晒品控极稳"],
        },
        {
            "id": "prod_buku_abel",
            "producer_type": "washing_station",
            "name_zh": "Buku Abel 处理站",
            "name_en": "Buku Abel Washing Station",
            "origin_id": "et_guji_hambela",
            "story_notes": "位于古吉罕贝拉核心高海拔区域的明星处理站，因 2017 年在 TOH 夺冠并由国内引入命名为“花魁”而家喻户晓，日晒批次以草莓、水蜜桃、玫瑰花般的甜美果香闻名。",
            "highlights": ["经典“花魁”发源处理站", "高海拔 2200–2350m"],
        },
        {
            "id": "prod_gelana",
            "producer_type": "estate",
            "name_zh": "Gelana 格拉纳庄园",
            "name_en": "Gelana Estate",
            "origin_id": "et_guji",
            "story_notes": "位于埃塞俄比亚古吉产区的精品庄园，以高辨识度的埃塞本土瑰夏（Geisha）批次受到欢迎。",
            "highlights": ["古吉瑰夏代表庄园"],
        },
        {
            "id": "prod_worka",
            "producer_type": "cooperative",
            "name_zh": "沃卡合作社",
            "name_en": "Worka Cooperative",
            "origin_id": "et_yirgacheffe_gedeb",
            "story_notes": "耶加雪菲格德布（Gedeb）极负盛名的老牌咖啡农合作社，以极高海拔带来的干净白花、柑橘与优雅茶感著称。",
            "highlights": ["埃塞老牌经典合作社"],
        },
        {
            "id": "prod_lecho",
            "producer_type": "washing_station",
            "name_zh": "Lecho（荔秋）处理站",
            "name_en": "Lecho Washing Station",
            "origin_id": "et_guji_uraga",
            "story_notes": "位于古吉乌拉嘎（Uraga）2200–2500m 超高海拔的明星处理站，曾凭水洗/日晒批次在埃塞 TOH（Taste of Harvest）收获季大赛斩获双冠军，以干净的蜜桃、莓果与花蜜调性闻名。",
            "highlights": ["古吉乌拉嘎核心处理站", "TOH 双冠军批次", "超高海拔 2200–2500m"],
        },
        {
            "id": "prod_nova",
            "producer_type": "estate",
            "name_zh": "NOVA Coffee 庄园",
            "name_en": "Nova Coffee Estate",
            "origin_id": "rw_north_gicumbi",
            "story_notes": "坐落于卢旺达北部吉昆比县 1800–2000m 火山山区的全女性主导运营咖啡庄园，集种植、处理与出口于一体，获 UTZ 与雨林联盟认证。2024 年凭红波旁日晒以 91.86 分斩获 Best of Rwanda 第一名；其水洗批次则以清澈干净、富士苹果与黑话梅焦糖风味著称。",
            "highlights": ["全女性主导运营", "2024 Best of Rwanda 冠军 (91.86分)", "UTZ/雨林联盟认证"],
        },
        {
            "id": "prod_mutovu",
            "producer_type": "washing_station",
            "name_zh": "Mutovu 处理站",
            "name_en": "Mutovu Washing Station",
            "origin_id": "rw",
            "story_notes": "最初由 10 位卢旺达农民于 2012 年合作建立（每人拥有 1500–5000 棵咖啡树），除处理自家樱桃外亦服务周边村庄，运营 6 年后转交卢旺达贸易公司（RTC）继续深耕。公司持续为农民提供农技支持，2022 与 2023 年秋季各发放 5 万颗种子鼓励更新老树。站址海拔 1800m 以上，樱桃成熟缓慢，风味发展潜力大。",
            "highlights": ["海拔 1800m+", "2012 年 10 位小农联合创立", "2022–2023 年发放 10 万颗新种更新老树"],
        },
        {
            "id": "prod_kanzu",
            "producer_type": "washing_station",
            "name_zh": "Kanzu 坎祖处理厂",
            "name_en": "Kanzu Washing Station",
            "origin_id": "rw_west_nyamasheke",
            "story_notes": "坐落于卢旺达西部基伍湖附近 Nyamasheke 地区海拔约 2000m 的高山上（周边最高可达 2200m+），背靠纽恩威国家森林下坡、可俯瞰基伍湖流域。年降水量 1300–1400mm、火山土肥沃，国家森林汇集云层形成多雾小气候，显著延缓咖啡樱桃成熟并抵御极端气候，孕育出甜润温暖的高品质波旁。",
            "highlights": ["基伍湖流域 Nyamasheke", "海拔 2000–2200m+", "纽恩威森林多雾小气候与火山土"],
        },
    ]

    varieties = [
        {
            "id": "var_heirloom",
            "canonical_name": "Heirloom 埃塞原生种",
            "name_en": "Ethiopian Heirloom",
            "aliases": ["原生种", "当地原生种", "埃塞原生种", "Heirloom", "HEIRLOOM原主种", "埃塞原生种 Heirloom"],
            "lineage_notes": "并非单一植物学品种，而是埃塞俄比亚数千种野生与半野生阿拉比卡本地品种的统称。正是这种丰富基因混合，赋予了埃塞豆复杂多变的花香与水果层次。",
            "typical_flavors": ["白花", "佛手柑", "水蜜桃", "莓果"],
        },
        {
            "id": "var_74110",
            "canonical_name": "74110",
            "name_en": "JARC 74110",
            "aliases": ["74110", "JARC 74110"],
            "lineage_notes": "由埃塞俄比亚吉马农业研究中心（JARC）于 1974 年从西南森林野生种中选育出的抗炭疽病（CBD）优良单一原生种（编号 74 代表 1974 年）。豆粒偏小紧凑，高海拔种植下表现极佳。",
            "typical_flavors": ["细腻花香", "白桃", "甜橙", "蜂蜜"],
        },
        {
            "id": "var_74158",
            "canonical_name": "74158",
            "name_en": "JARC 74158",
            "aliases": ["74158", "JARC 74158"],
            "lineage_notes": "同样出自 JARC 1974 年抗病选育计划的明星单一原生种，在西达玛、古吉超高海拔地区大放异彩，近年在 COE 与精品微批次中频频亮相，以高甜度、饱满核果与果汁感著称。",
            "typical_flavors": ["杏桃", "桃子果肉", "甜橙", "饱满果汁感"],
        },
        {
            "id": "var_geisha",
            "canonical_name": "瑰夏",
            "name_en": "Geisha / Gesha",
            "aliases": ["瑰夏", "艺伎", "Geisha", "Gesha"],
            "lineage_notes": "起源于埃塞俄比亚西南部 Gesha 森林，后经哥斯达黎加传至巴拿马而闻名世界。埃塞本土瑰夏与巴拿马瑰夏风土不同，但同样具备突出的白色花香（玉兰、茉莉）与精致柑橘核果调性。",
            "typical_flavors": ["玉兰花", "茉莉", "柑橘", "蜜桃", "香料"],
        },
        {
            "id": "var_bourbon",
            "canonical_name": "波旁",
            "name_en": "Bourbon",
            "aliases": ["Bourbon", "波旁"],
            "lineage_notes": "阿拉比卡最古老、最核心的母系品种之一（与铁皮卡齐名），从也门经波旁岛（今留尼汪）传播至东非与拉美。以极佳的天然甜感、圆润醇厚度和复杂果酸闻名。",
            "typical_flavors": ["焦糖", "苹果", "深色水果", "巧克力"],
        },
        {
            "id": "var_red_bourbon",
            "canonical_name": "红波旁",
            "name_en": "Red Bourbon",
            "aliases": ["红波旁", "Red Bourbon"],
            "lineage_notes": "波旁的经典成熟果实变种（成熟时呈鲜红色），是卢旺达与布隆迪高海拔精品咖啡的绝对主力，甜感扎实、香气温暖。",
            "typical_flavors": ["红苹果", "红糖", "栗子", "深色浆果"],
        },
        {
            "id": "var_caturra",
            "canonical_name": "卡杜拉",
            "name_en": "Caturra",
            "aliases": ["卡杜拉", "Caturra"],
            "lineage_notes": "波旁的自然矮化突变种，最早发现于巴西，在哥伦比亚大面积种植。颗粒适中、明亮柑橘酸与清甜兼具，对各类特殊发酵处理法适应度极高。",
            "typical_flavors": ["柑橘", "焦糖", "明亮果酸"],
        },
        {
            "id": "var_catimor",
            "canonical_name": "卡蒂姆",
            "name_en": "Catimor",
            "aliases": ["卡蒂姆", "卡迪姆", "Catimor"],
            "lineage_notes": "由卡杜拉与帝汶种（Timor Hybrid）杂交选育的抗叶锈病高产品种，是云南最主要的种植品种。传统易带草本坚果调，精细种植与处理后可呈现温和甜感与平衡感。",
            "typical_flavors": ["坚果", "红糖", "温和草本"],
        },
        {
            "id": "var_sl28",
            "canonical_name": "SL28",
            "name_en": "SL28",
            "aliases": ["SL28"],
            "lineage_notes": "由肯尼亚斯科特农业实验室（Scott Agricultural Laboratories）在 1930 年代从波旁系选育出的抗旱顶级品种，以凌厉的黑加仑、莓果与多汁酸质闻名。",
            "typical_flavors": ["黑加仑", "红莓", "高果汁感"],
        },
        {
            "id": "var_sl32",
            "canonical_name": "SL32",
            "name_en": "SL32",
            "aliases": ["SL32"],
            "lineage_notes": "同样出自肯尼亚斯科特农业实验室（SL）选育系列，常与 SL28/SL34 一同出现在东非风味拼配或微批次中。",
            "typical_flavors": ["明亮果酸", "浆果"],
        },
        {
            "id": "var_typica",
            "canonical_name": "铁皮卡",
            "name_en": "Typica",
            "aliases": ["铁皮卡", "Typica"],
            "lineage_notes": "阿拉比卡最古老的经典原生品系之一，产量偏低但杯测干净度、优雅甜感与细腻茶感极佳。",
            "typical_flavors": ["干净甜感", "细腻花茶", "柔和柑橘"],
        },
    ]

    processes = [
        {
            "id": "proc_washed",
            "category": "washed",
            "category_zh": "水洗",
            "name_zh": "水洗",
            "name_en": "Washed",
            "aliases": ["水洗法", "水洗", "Washed"],
            "method_notes": "采摘后先去果皮与果肉，经水槽发酵分解果胶再洗净干燥。由于去除了外层果肉干扰，最能纯粹展现产区高海拔风土与品种本味。",
            "flavor_impact": "干净度极高、花香与柑橘酸质清澈明亮、茶感细腻。",
        },
        {
            "id": "proc_natural",
            "category": "natural",
            "category_zh": "日晒",
            "name_zh": "日晒",
            "name_en": "Natural",
            "aliases": ["日晒法", "传统日晒法", "日晒", "Natural"],
            "method_notes": "保留完整咖啡樱桃果实直接在高架床或晒场日晒干燥，果肉糖分与芳香物质在漫长干燥期缓慢渗入豆芯，干燥后再脱壳。",
            "flavor_impact": "甜感高、醇厚度圆润，常出现草莓、水蜜桃、杏桃与微微酒香。",
        },
        {
            "id": "proc_honey",
            "category": "honey",
            "category_zh": "蜜处理",
            "name_zh": "蜜处理",
            "name_en": "Honey",
            "aliases": ["蜜处理法", "蜜处理", "Honey"],
            "method_notes": "介于水洗与日晒之间：去除果皮后保留不同比例的果胶层直接干燥（按保留程度分白蜜/黄蜜/红蜜/黑蜜），兼顾干净度与高甜感。",
            "flavor_impact": "香甜温暖、红糖/蜂蜜感明显，酸质柔和圆润。",
        },
        {
            "id": "proc_anaerobic_natural",
            "category": "experimental",
            "category_zh": "特殊发酵",
            "name_zh": "厌氧日晒",
            "name_en": "Anaerobic Natural",
            "aliases": ["厌氧日晒处理法", "厌氧日晒"],
            "method_notes": "将整颗咖啡樱桃放入密闭无氧发酵罐中控温控压发酵，改变微生物代谢路径生成更浓郁的酯类芳香物质，之后再进行日晒干燥。",
            "flavor_impact": "香气奔放、热带水果与酒酿/发酵感显著，口感饱满。",
        },
        {
            "id": "proc_nitrogen_ferm",
            "category": "experimental",
            "category_zh": "特殊发酵",
            "name_zh": "氮气定向发酵",
            "name_en": "Nitrogen Directed Fermentation",
            "aliases": ["氮气定向发酵", "厌氧发酵法"],
            "method_notes": "在密闭发酵罐中充入高纯度氮气排空氧气，并精准控制发酵时间、温度或菌群方向，塑造极具辨识度的特定水果风味（如西瓜、哈密瓜）。",
            "flavor_impact": "风味指向性极强、果香炸裂且比粗放厌氧更干净利落。",
        },
    ]

    return {
        "roasters": roasters,
        "origins": origins,
        "producers": producers,
        "varieties": varieties,
        "processes": processes,
    }


def extract_brew_stats(raw: dict[str, Any]) -> dict[str, dict[str, Any]]:
    by_bean = defaultdict(list)
    for rec in raw.get("brewingRecords", []):
        bid = rec.get("selectedBeanId")
        if bid:
            by_bean[bid].append(rec)

    stats = {}
    for bid, recs in by_bean.items():
        ratings = [
            r["evaluation"]["rating"]
            for r in recs
            if (r.get("evaluation") or {}).get("rating")
        ]
        reviews = [
            (r["evaluation"].get("review") or "").strip()
            for r in recs
            if (r.get("evaluation") or {}).get("review")
        ]
        stats[bid] = {
            "brew_count": len(recs),
            "avg_rating": round(sum(ratings) / len(ratings), 2) if ratings else None,
            "reviews": reviews,
        }
    return stats


def build_migrated_beans(raw: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    brew_stats = extract_brew_stats(raw)
    supplies = raw["supplies"]
    # Sort chronologically (oldest first) so IDs increment naturally
    supplies_sorted = sorted(
        supplies,
        key=lambda s: (s.get("purchaseDate") or s.get("bakingDate") or "2026-08-01", s.get("createdAt") or ""),
    )

    # Curated mapping keyed by legacy_id so every cleaning fix is explicit & deterministic
    curated: dict[str, dict[str, Any]] = {
        # #17 2026-08-28 IRIS 淡雪白桃
        "1790889289021_e2b5u2n": {
            "bean_type": "single_origin",
            "product_name": "淡雪白桃",
            "roaster_id": "roaster_iris",
            "origin_id": "et",
            "producer_id": None,
            "lot_name": None,
            "variety_ids": ["var_74110"],
            "altitude_min": 1950,
            "altitude_max": 2150,
            "harvest_period": None,
            "process_id": "proc_washed",
            "roast_level": "中浅",
            "agtron": 89.2,
            "flavor_notes": ["白桃"],
            "mouthfeel_notes": [],
            "purchase_channel": None,
            "purchase_store_note": None,
            "story": None,
            "card_story": None,
            "personal_note": "这个豆子感觉随便冲冲都能及格，回味甜感明显。",
        },
        # #16 2026-09-06 moorimoto 耶加雪菲 SOE
        "1791290440262_n8f7e4k": {
            "bean_type": "single_origin",
            "product_name": "耶加雪菲 SOE",
            "roaster_id": "roaster_moorimoto",
            "origin_id": "et_yirgacheffe",
            "producer_id": None,
            "lot_name": None,
            "variety_ids": ["var_heirloom"],
            "altitude_min": 1950,
            "altitude_max": 2000,
            "harvest_period": None,
            "process_id": "proc_washed",
            "roast_level": "中",
            "agtron": None,
            "flavor_notes": ["花香", "佛手柑", "柠檬柑橘"],
            "mouthfeel_notes": ["酸度柔和", "口感干净"],
            "purchase_channel": None,
            "purchase_store_note": None,
            "story": None,
            "card_story": None,
            "personal_note": "酸度明亮，入口带一点酸和酒酿感，冰滴/长滴滤酸度高且明亮。",
        },
        # #15 2026-09-11 小飞机 野地温泉 (blend)
        "1791731572536_29o67d8": {
            "bean_type": "blend",
            "product_name": "野地温泉",
            "roaster_id": "roaster_xiaofeiji",
            "origin_id": None,
            "producer_id": None,
            "lot_name": None,
            "variety_ids": [],
            "altitude_min": None,
            "altitude_max": None,
            "harvest_period": None,
            "process_id": None,
            "blend_components": [
                {
                    "origin_id": "et",
                    "origin_label": "埃塞俄比亚",
                    "producer_id": None,
                    "process_id": "proc_anaerobic_natural",
                    "variety_ids": ["var_heirloom", "var_sl28", "var_sl32", "var_catimor", "var_typica"],
                    "altitude_min": 1750,
                    "altitude_max": None,
                    "ratio_pct": None,
                },
                {
                    "origin_id": "co",
                    "origin_label": "哥伦比亚",
                    "producer_id": None,
                    "process_id": "proc_washed",
                    "variety_ids": ["var_caturra"],
                    "altitude_min": 1670,
                    "altitude_max": None,
                    "ratio_pct": None,
                },
                {
                    "origin_id": "cn_yunnan",
                    "origin_label": "中国·云南",
                    "producer_id": None,
                    "process_id": "proc_washed",
                    "variety_ids": ["var_catimor"],
                    "altitude_min": 1450,
                    "altitude_max": None,
                    "ratio_pct": None,
                },
            ],
            "roast_level": "中",
            "agtron": None,
            "flavor_notes": [],
            "mouthfeel_notes": [],
            "purchase_channel": "淘宝",
            "purchase_store_note": None,
            "story": None,
            "card_story": None,
            "personal_note": "略有甜感，但有时会觉得酸感偏高、甜度不够。",
        },
        # #14 2026-09-15 YE COFFEE 花魁·SOE
        "1792074036932_m2c9a6r": {
            "bean_type": "single_origin",
            "product_name": "花魁 SOE",
            "roaster_id": "roaster_ye",
            "origin_id": "et",
            "producer_id": None,
            "lot_name": None,
            "variety_ids": [],
            "altitude_min": None,
            "altitude_max": None,
            "harvest_period": None,
            "process_id": "proc_natural",
            "roast_level": "中深",
            "agtron": None,
            "flavor_notes": ["花香", "水蜜桃", "红酒"],
            "mouthfeel_notes": [],
            "purchase_channel": None,
            "purchase_store_note": None,
            "story": None,
            "card_story": None,
            "personal_note": "这个豆子是真一般，降温以后杂味比较多，容易苦。",
            "repurchase": "不回购",
        },
        # #13 2026-09-19 IRIS 话梅糖 卢旺达 吉昆比县 NOVA
        "1792412406498_5s4y3v9": {
            "bean_type": "single_origin",
            "product_name": "话梅糖",
            "roaster_id": "roaster_iris",
            "origin_id": "rw_north_gicumbi",
            "producer_id": "prod_nova",
            "lot_name": "NOVA",
            "variety_ids": ["var_bourbon"],
            "altitude_min": 1800,
            "altitude_max": 2000,
            "harvest_period": None,
            "process_id": "proc_washed",
            "roast_level": "浅",
            "agtron": 95,
            "flavor_notes": ["富士苹果", "黑话梅", "黑色水果", "黑巧克力", "焦糖"],
            "mouthfeel_notes": ["甜感足", "风味清澈干净"],
            "purchase_channel": "抖音",
            "purchase_store_note": None,
            "story": "来自卢旺达北部吉昆比县 1800–2000m 火山山区的全女性运营庄园 Nova Coffee，集种植、处理与出口于一体，获 UTZ 与雨林联盟认证；庄园红波旁日晒曾以 91.86 分斩获 2024 Best of Rwanda 第一名。水洗批次清澈干净，带有深色水果、富士苹果与黑话梅焦糖甜感。",
            "card_story": "卢旺达北部全女性运营庄园 Nova Coffee（2024 Best of Rwanda 冠军庄园），1800–2000m 火山红土孕育的水洗波旁，清澈干净且带深色水果与黑话梅焦糖甜。",
            "personal_note": "配 pd 巧克力司康赞，整体发挥稳定、好甜。",
        },
        # #12 2026-09-21 FLYING HIPPO 格拉纳瑰夏 SOE
        "1792589186557_7b8c9d0": {
            "bean_type": "single_origin",
            "product_name": "格拉纳瑰夏 SOE",
            "roaster_id": "roaster_flying_hippo",
            "origin_id": "et_guji",
            "producer_id": "prod_gelana",
            "lot_name": "Gelana",
            "variety_ids": ["var_geisha"],
            "altitude_min": None,
            "altitude_max": None,
            "harvest_period": None,
            "process_id": "proc_washed",
            "roast_level": "中浅",
            "agtron": None,
            "flavor_notes": ["红莓", "柑橘", "可可", "香料"],
            "mouthfeel_notes": ["甜香"],
            "purchase_channel": "京东",
            "purchase_store_note": None,
            "story": None,
            "card_story": None,
            "personal_note": None,
        },
        # #11 2026-09-26 BIG SUR 水洗希尔达
        "1793008220144_2k1j0h9": {
            "bean_type": "single_origin",
            "product_name": "水洗希尔达",
            "roaster_id": "roaster_bigsur",
            "origin_id": "et",
            "producer_id": "prod_testi",
            "lot_name": "希尔达 Sewda",
            "variety_ids": ["var_heirloom"],
            "altitude_min": 1900,
            "altitude_max": 2100,
            "harvest_period": "25/26",
            "process_id": "proc_washed",
            "roast_level": "中浅",
            "agtron": None,
            "flavor_notes": ["玉兰花", "水蜜桃", "佛手柑", "青柠", "西瓜汁"],
            "mouthfeel_notes": ["甜感与重量感高", "body扎实紧致", "触感细腻干净"],
            "purchase_channel": "线下门店",
            "purchase_store_note": "BIG SUR 门店",
            "story": "2026 年 BIG SUR 埃塞产地行，在 Testi 精心准备的 28 支高水准水洗埃塞盲测中再次脱颖而出入选新产季豆单。延续希尔达标志性的优雅玉兰花香与甜美杏桃，今年甜感与重量感更上一层楼，兼具上扬明亮酸质与扎实紧致的细腻质感。",
            "card_story": "BIG SUR 2026 埃塞产地行从 Testi 28 支水洗盲测中精选入单。玉兰花香扑鼻，兼具上扬明亮酸质、沁心甜感与紧致细腻的扎实 body。",
            "personal_note": "冲对了的时候好甜（5★）；研磨过细容易下水慢导致风味偏淡。",
        },
        # #09 2026-09-26 BIG SUR 日晒马森秋
        "1793008220145_3l2k1j0": {
            "bean_type": "single_origin",
            "product_name": "日晒马森秋",
            "roaster_id": "roaster_bigsur",
            "origin_id": "et_sidama_arbegona",
            "producer_id": "prod_yaye_testi",
            "lot_name": "Masincho Premium",
            "variety_ids": ["var_74158"],
            "altitude_min": 2300,
            "altitude_max": 2300,
            "harvest_period": "2026-01",
            "process_id": "proc_natural",
            "roast_level": "浅",
            "agtron": None,
            "flavor_notes": ["杏桃", "桃子果肉", "甜橙", "苹果汁"],
            "mouthfeel_notes": [],
            "purchase_channel": "线下门店",
            "purchase_store_note": "BIG SUR 线下",
            "story": "25/26 新产季 2026 年 1 月采收，来自西达玛阿贝格纳 2300m 超高海拔的 Masincho Premium 微批次，由 Yaye-Testi 处理站以精致日晒处理单一原生种 74158，呈现饱满的杏桃果肉与甜橙苹果汁调性。",
            "card_story": "西达玛阿贝格纳 2300m 超高海拔 25/26 新产季微批次，Yaye-Testi 处理站日晒单一原生种 74158，满口杏桃果肉与甜橙苹果汁。",
            "personal_note": None,
        },
        # #08 2026-10-03 日光城 米兰西瓜
        "1793259812345_x9y8z7w": {
            "bean_type": "single_origin",
            "product_name": "米兰西瓜",
            "roaster_id": "roaster_riguangcheng",
            "origin_id": "co",
            "producer_id": None,
            "lot_name": "东京 Glitch 同款",
            "variety_ids": ["var_caturra"],
            "altitude_min": None,
            "altitude_max": None,
            "harvest_period": None,
            "process_id": "proc_nitrogen_ferm",
            "roast_level": "中浅",
            "agtron": None,
            "flavor_notes": ["西瓜", "哈密瓜", "葡萄", "石榴"],
            "mouthfeel_notes": [],
            "purchase_channel": None,
            "purchase_store_note": None,
            "story": "哥伦比亚卡杜拉经氮气定向发酵打造的标志性趣味风味豆，东京 Glitch 同款生豆批次，呈现极高辨识度的西瓜、哈密瓜与葡萄石榴香气。",
            "card_story": "哥伦比亚卡杜拉氮气定向发酵（东京 Glitch 同款批次），西瓜与哈密瓜的清甜果香辨识度拉满。",
            "personal_note": "西瓜风味很足、甜酸平衡，但手冲出来感觉比店里喝的略寡淡一点。",
        },
        # #10 2026-10-11 PINCLE 杏桃软糖
        "1793409876543_q1w2e3r": {
            "bean_type": "single_origin",
            "product_name": "杏桃软糖",
            "roaster_id": "roaster_pincle",
            "origin_id": "et_guji",
            "producer_id": None,
            "lot_name": None,
            "variety_ids": [],
            "altitude_min": 2350,
            "altitude_max": 2350,
            "harvest_period": "25/26",
            "process_id": "proc_natural",
            "roast_level": "浅",
            "agtron": None,
            "flavor_notes": ["杏桃", "黄糖", "红茶"],
            "mouthfeel_notes": ["果肉饱满"],
            "purchase_channel": "淘宝",
            "purchase_store_note": None,
            "story": "26 产季埃塞古吉 2350m 高海拔日晒浅烘，主打一咬一口果肉饱满的杏桃软糖感，收尾带黄糖与红茶甜韵。",
            "card_story": "26 产季古吉 2350m 高海拔日晒，像咬下一口果肉饱满的杏桃软糖，尾韵带黄糖与红茶感。",
            "personal_note": "酸，很有辨识度的典型埃塞味。",
        },
        # #07 2026-10-22 河川水流 Gedeb 74110
        "1792795891181_kjoypaw": {
            "bean_type": "single_origin",
            "product_name": "Gedeb 74110",
            "roaster_id": "roaster_hechuan",
            "origin_id": "et_yirgacheffe_gedeb",
            "producer_id": None,
            "lot_name": None,
            "variety_ids": ["var_74110"],
            "altitude_min": 2349,
            "altitude_max": 2349,
            "harvest_period": "2026-01",
            "process_id": "proc_washed",
            "roast_level": "浅",
            "agtron": 97,
            "flavor_notes": ["细腻花朵", "甜橙", "蜂蜜"],
            "mouthfeel_notes": [],
            "purchase_channel": "淘宝",
            "purchase_store_note": "淘宝店铺",
            "story": "2026 年 1 月采收于耶加雪菲格德布 2349m 超高海拔的单一 74110 水洗批次，浅烘至 Agtron 97。官方建议养豆 20–30 天，用 V60 93–95℃、1:16–17 萃取细腻花朵与甜橙蜂蜜感。",
            "card_story": "耶加雪菲格德布 2349m 超高海拔 2026.01 新采收水洗 74110，浅烘 Agtron 97，呈现细腻花朵、甜橙与蜂蜜甜感。",
            "personal_note": None,
        },
        # #06 2026-10-30 辛鹿花野 极浅
        "1793746073282_p1mn3o6": {
            "bean_type": "single_origin",
            "product_name": "辛鹿花野（极浅）",
            "roaster_id": "roaster_xinlu",
            "origin_id": "et_guji_uraga",
            "producer_id": "prod_lecho",
            "lot_name": "TOH 双冠军 · Lecho",
            "variety_ids": ["var_heirloom"],
            "altitude_min": 2200,
            "altitude_max": 2500,
            "harvest_period": None,
            "process_id": "proc_washed",
            "roast_level": "极浅",
            "agtron": None,
            "flavor_notes": ["水蜜桃", "蔓越莓", "玫瑰花"],
            "mouthfeel_notes": [],
            "purchase_channel": None,
            "purchase_store_note": None,
            "story": "来自古吉乌拉嘎（Uraga）Lecho（荔秋）处理站 2200–2500m 超高海拔的 TOH 双冠军水洗批次（极浅烘焙版），更突出清扬的玫瑰花香与蔓越莓果酸。",
            "card_story": "古吉乌拉嘎 Lecho 处理站 2200–2500m 超高海拔 TOH 双冠军水洗极浅烘，突出水蜜桃、蔓越莓与玫瑰花香。",
            "personal_note": None,
        },
        # #05 2026-10-30 辛鹿花野 浅度
        "1793746702966_j5uk827": {
            "bean_type": "single_origin",
            "product_name": "辛鹿花野（浅度）",
            "roaster_id": "roaster_xinlu",
            "origin_id": "et_guji_uraga",
            "producer_id": "prod_lecho",
            "lot_name": "TOH 双冠军 · Lecho",
            "variety_ids": ["var_heirloom"],
            "altitude_min": 2200,
            "altitude_max": 2500,
            "harvest_period": None,
            "process_id": "proc_washed",
            "roast_level": "浅",
            "agtron": None,
            "flavor_notes": ["水蜜桃", "覆盆子", "花蜜"],
            "mouthfeel_notes": [],
            "purchase_channel": None,
            "purchase_store_note": None,
            "story": "来自古吉乌拉嘎（Uraga）Lecho（荔秋）处理站 2200–2500m 超高海拔的 TOH 双冠军水洗批次（浅度烘焙版），呈现水蜜桃、覆盆子与甜润花蜜风味。",
            "card_story": "古吉乌拉嘎 Lecho 处理站 2200–2500m 超高海拔 TOH 双冠军水洗浅烘，水蜜桃、覆盆子与花蜜甜润交织。",
            "personal_note": None,
        },
        # #04 2026-11-02 Quinn 花魁11定制日晒
        "1793886291483_1f0saep": {
            "bean_type": "single_origin",
            "product_name": "花魁 11 定制日晒",
            "roaster_id": "roaster_quinn",
            "origin_id": "et_guji_hambela",
            "producer_id": "prod_buku_abel",
            "lot_name": "花魁 11 定制批次",
            "variety_ids": ["var_heirloom"],
            "altitude_min": 2200,
            "altitude_max": 2350,
            "harvest_period": None,
            "process_id": "proc_natural",
            "roast_level": "中浅",
            "agtron": 85,
            "flavor_notes": ["玫瑰花", "草莓糖", "水蜜桃", "沙糖橘"],
            "mouthfeel_notes": [],
            "purchase_channel": "小程序",
            "purchase_store_note": "萃趣",
            "story": "出自古吉罕贝拉 2200–2350m 核心产区 Buku Abel 处理站的经典花魁系列定制日晒批次，甜美的玫瑰花、草莓糖与水蜜桃沙糖橘风味表现讨喜。",
            "card_story": "古吉罕贝拉 Buku Abel 处理站 2200–2350m 定制日晒花魁 11，玫瑰花、草莓糖与水蜜桃沙糖橘甜香拉满。",
            "personal_note": None,
        },
        # #03 2026-11-09 夯萃 埃塞俄比亚 瑰夏
        "1795042143406_10aaxq4": {
            "bean_type": "single_origin",
            "product_name": "古吉瑰夏",
            "roaster_id": "roaster_hangcui",
            "origin_id": "et_guji",
            "producer_id": "prod_gelana",
            "lot_name": "Gelana 庄园",
            "variety_ids": ["var_geisha"],
            "altitude_min": 1350,
            "altitude_max": 1600,
            "harvest_period": None,
            "process_id": "proc_washed",
            "roast_level": "极浅",
            "agtron": 95.4,
            "flavor_notes": ["玉兰花", "柑橘", "蜜桃"],
            "mouthfeel_notes": [],
            "purchase_channel": "抖音",
            "purchase_store_note": "抖音商城",
            "story": "来自古吉 Gelana 庄园的水洗埃塞瑰夏，极浅烘焙（Agtron 95.4），以亲民 T1 口粮价位提供清雅的玉兰花、柑橘与蜜桃调性。",
            "card_story": "古吉 Gelana 庄园水洗瑰夏，极浅烘 Agtron 95.4，T1 口粮价位即可喝到清雅玉兰花、柑橘与蜜桃。",
            "personal_note": None,
        },
        # #02 2026-11-30 共生咖啡 柑橘茉莉
        "1796305520785_co0jxbn": {
            "bean_type": "single_origin",
            "product_name": "柑橘茉莉",
            "roaster_id": "roaster_gongsheng",
            "origin_id": "et_guji_anasora",
            "producer_id": "prod_worka",
            "lot_name": None,
            "variety_ids": ["var_heirloom"],
            "altitude_min": 1750,
            "altitude_max": 1800,
            "harvest_period": None,
            "process_id": "proc_washed",
            "roast_level": "浅",
            "agtron": None,
            "flavor_notes": ["茉莉", "柑橘", "青苹果", "红西柚"],
            "mouthfeel_notes": [],
            "purchase_channel": "抖音",
            "purchase_store_note": "抖音商城",
            "story": None,
            "card_story": None,
            "personal_note": None,
        },
        # #01 2026-12-09 PINCLE 苹果派（手冲版）
        "1797067258008_ab0inpk": {
            "bean_type": "blend",
            "product_name": "苹果派（手冲版）",
            "roaster_id": "roaster_pincle",
            "origin_id": "rw",
            "producer_id": None,
            "lot_name": "Mutovu × Kanzu 单国拼配",
            "variety_ids": ["var_red_bourbon"],
            "altitude_min": 1800,
            "altitude_max": 2100,
            "harvest_period": None,
            "process_id": "proc_honey",
            "blend_components": [
                {
                    "origin_id": "rw",
                    "origin_label": "卢旺达 · Mutovu 处理站",
                    "producer_id": "prod_mutovu",
                    "process_id": "proc_honey",
                    "variety_ids": ["var_red_bourbon"],
                    "altitude_min": 1800,
                    "altitude_max": None,
                    "ratio_pct": None,
                },
                {
                    "origin_id": "rw_west_nyamasheke",
                    "origin_label": "卢旺达 · Nyamasheke · Kanzu 处理厂",
                    "producer_id": "prod_kanzu",
                    "process_id": "proc_honey",
                    "variety_ids": ["var_red_bourbon"],
                    "altitude_min": 2000,
                    "altitude_max": 2200,
                    "ratio_pct": None,
                },
            ],
            "roast_level": "浅",
            "agtron": None,
            "flavor_notes": ["苹果", "栗子", "红糖", "红豆沙"],
            "mouthfeel_notes": ["香甜且温暖"],
            "purchase_channel": "抖音",
            "purchase_store_note": "抖音商城",
            "story": "卢旺达单一产国双处理站红波旁蜜处理拼配：融合了 2012 年由 10 位小农联合创立、后获卢旺达贸易公司持续发放 10 万颗新种更新老树的 Mutovu 处理站（1800m+），以及坐落于基伍湖畔 Nyamasheke、背靠纽恩威国家森林多雾火山小气候的 Kanzu 处理厂（2000–2200m+），呈现香甜温暖的苹果、栗子、红糖与红豆沙调性。",
            "card_story": "卢旺达单国双站红波旁蜜处理拼配：汇聚 1800m+ Mutovu 与基伍湖纽恩威森林下坡 2000m+ Kanzu 处理厂，交织苹果、栗子、红糖与红豆沙的温暖甜香。",
            "personal_note": None,
        },
    }

    # Match by actual legacy IDs dynamically if any generated ID differed; fallback by exact raw name!
    by_name_fallback = {
        "淡雪白桃埃塞74110精品手冲冷萃黑咖啡豆美式": "1790889289021_e2b5u2n",
        "莫里曼托 耶加雪菲 SOE": "1791290440262_n8f7e4k",
        "野地温泉": "1791731572536_29o67d8",
        "花魁·SOE 烨咖啡": "1792074036932_m2c9a6r",
        "IRIS 话梅糖 卢旺达 吉昆比县 NOVA": "1792412406498_5s4y3v9",
        "格拉纳瑰夏 SOE": "1792589186557_7b8c9d0",
        "25/26新产季 埃塞 水洗希尔达": "1793008220144_2k1j0h9",
        "25/26新产季埃塞俄比亚 日晒马森秋": "1793008220145_3l2k1j0",
        "米兰西瓜 东京Glitch同款": "1793259812345_x9y8z7w",
        "杏桃软糖 26产季埃塞日晒": "1793409876543_q1w2e3r",
        "Gedeb 74110河川水流": "1792795891181_kjoypaw",
        "TOH双冠军 辛鹿花野 极浅": "1793746073282_p1mn3o6",
        "TOH双冠军「辛鹿花野」浅度": "1793746702966_j5uk827",
        "花魁11定制日晒": "1793886291483_1f0saep",
        "夯萃 埃塞俄比亚 瑰夏": "1795042143406_10aaxq4",
        "柑橘茉莉Citrus jasmine": "1796305520785_co0jxbn",
        "pincle苹果派（手冲版）卢旺达拼配": "1797067258008_ab0inpk",
    }

    month_seq: dict[str, int] = defaultdict(int)
    migrated: list[dict[str, Any]] = []
    audit_log: list[dict[str, str]] = []

    for s in supplies_sorted:
        legacy_id = s["id"]
        raw_name = s["name"]
        spec_key = legacy_id if legacy_id in curated else by_name_fallback.get(raw_name)
        if not spec_key or spec_key not in curated:
            raise ValueError(f"No curated mapping for bean: {legacy_id} / {raw_name}")
        spec = curated[spec_key]

        pdate = s.get("purchaseDate") or s.get("bakingDate") or "2026-08-01"
        ym = pdate[:7].replace("-", "")
        month_seq[ym] += 1
        new_id = f"{ym}-{month_seq[ym]:03d}"

        rest_raw = s.get("beanRestDays")
        rest_days = int(rest_raw) if rest_raw and str(rest_raw).isdigit() else None

        bean = {
            "id": new_id,
            "bean_type": spec["bean_type"],
            "product_name": spec["product_name"],
            "display_title": spec["product_name"],
            "roaster_id": spec["roaster_id"],
            "origin_id": spec["origin_id"],
            "producer_id": spec["producer_id"],
            "lot_name": spec["lot_name"],
            "variety_ids": spec["variety_ids"],
            "altitude_min": spec["altitude_min"],
            "altitude_max": spec["altitude_max"],
            "harvest_period": spec["harvest_period"],
            "process_id": spec["process_id"],
            "blend_components": spec.get("blend_components", []),
            "roast_level": spec["roast_level"],
            "agtron": spec["agtron"],
            "roast_date": s.get("bakingDate") or None,
            "rest_days": rest_days,
            "flavor_notes": spec["flavor_notes"],
            "mouthfeel_notes": spec["mouthfeel_notes"],
            "weight_g": s.get("weight"),
            "price_cny": s.get("price"),
            "purchase_channel": spec["purchase_channel"],
            "purchase_store_note": spec["purchase_store_note"],
            "purchase_date": s.get("purchaseDate") or None,
            "story": spec["story"],
            "card_story": spec["card_story"],
            "rating": None,
            "repurchase": spec.get("repurchase"),
            "personal_note": spec["personal_note"],
            "brew_count": 0,
            "legacy_id": legacy_id,
        }
        migrated.append(bean)
        audit_log.append(
            {
                "new_id": new_id,
                "raw_name": raw_name,
                "clean_name": bean["product_name"],
                "raw_brand": s.get("brand") or "",
                "roaster_id": bean["roaster_id"],
            }
        )

    return migrated, audit_log


def main() -> None:
    raw = json.loads(BACKUP_PATH.read_text(encoding="utf-8"))
    db = CoffeeDB(DEFAULT_DATA_ROOT)

    dicts = build_seed_dictionaries()
    for table_name, rows in dicts.items():
        db.tables[table_name] = rows

    migrated_beans, audit_log = build_migrated_beans(raw)
    db.tables["beans"] = [db.enrich_bean(b) for b in migrated_beans]

    errors = db.validate_all()
    if errors:
        print("VALIDATION ERRORS:", file=sys.stderr)
        for e in errors:
            print(" -", e, file=sys.stderr)
        sys.exit(1)

    db.save()
    md_counts = db.sync_knowledge_markdown()
    stats = db.stats_report()

    print(f"SUCCESS: Migrated {len(db.tables['beans'])} beans cleanly!")
    print("Knowledge Markdown synced:", json.dumps(md_counts, ensure_ascii=False))
    print("\n--- Price Tier & Roaster Stats ---")
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
