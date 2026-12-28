# -*- coding: utf-8 -*-
"""Deterministic generator for the TIDELINE synthetic data set.

Run from anywhere:
    python input/generate.py

This writes input/articles.json, input/observations.csv, input/species.json,
input/sites.json, input/tags.json, and reference/data.js.  No network, no
third-party packages, no real observations.
"""
from __future__ import annotations

import csv
import json
import math
import random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "input"
REFERENCE = ROOT / "reference"

START = date(2026, 9, 25)
END = date(2026, 10, 24)
DATES = [START + timedelta(days=i) for i in range((END - START).days + 1)]

SECTIONS = ["要闻", "保护", "观测", "社区", "科普"]

TAGS = [
    {"id": "migration", "name": "迁徙季"},
    {"id": "intertidal", "name": "潮间带"},
    {"id": "spoonbill", "name": "勺嘴鹬"},
    {"id": "blackface", "name": "黑脸琵鹭"},
    {"id": "restoration", "name": "湿地修复"},
    {"id": "volunteer", "name": "志愿者"},
    {"id": "method", "name": "观测方法"},
    {"id": "climate", "name": "气候"},
]

SPECIES = [
    {"id": "SP01", "name": "勺嘴鹬", "english": "Spoon-billed Sandpiper", "group": "鸻鹬类", "note": "嘴端呈勺状，主要在泥滩表层取食。"},
    {"id": "SP02", "name": "黑脸琵鹭", "english": "Black-faced Spoonbill", "group": "鹭类", "note": "嘴扁平如琵琶，眼周为黑色裸皮。"},
    {"id": "SP03", "name": "东方白鹳", "english": "Oriental Stork", "group": "鹳类", "note": "体型高大，常见于浅水和苇塘边缘。"},
    {"id": "SP04", "name": "小天鹅", "english": "Tundra Swan", "group": "雁鸭类", "note": "颈长，在浅水中取食。"},
    {"id": "SP05", "name": "白琵鹭", "english": "Eurasian Spoonbill", "group": "鹭类", "note": "嘴扁平，常在浅水中左右扫动。"},
    {"id": "SP06", "name": "黑腹滨鹬", "english": "Dunlin", "group": "鸻鹬类", "note": "数量多，退潮后沿水线集群。"},
    {"id": "SP07", "name": "环颈鸻", "english": "Ringed Plover", "group": "鸻鹬类", "note": "小型鸻类，常在裸露泥面快速走动。"},
    {"id": "SP08", "name": "红嘴鸥", "english": "Black-headed Gull", "group": "鸥类", "note": "常聚集于堤外水面和浅滩。"},
]

SITES = [
    {"id": "ST01", "name": "芦荡口", "habitat": "芦苇与泥滩交界", "note": "入口近堤，退潮后泥面先露。"},
    {"id": "ST02", "name": "碱蓬滩", "habitat": "碱蓬滩涂", "note": "秋季碱蓬转红，外缘为开阔泥滩。"},
    {"id": "ST03", "name": "老盐垛", "habitat": "盐垛与浅塘", "note": "有旧盐垛和低矮盐蒿。"},
    {"id": "ST04", "name": "潮沟北", "habitat": "潮沟与浅水", "note": "潮沟容易受潮位影响。"},
    {"id": "ST05", "name": "苇塘深", "habitat": "苇塘与水面", "note": "隐蔽性较高，水鸟夜栖地。"},
    {"id": "ST06", "name": "灯塔堤", "habitat": "堤外水面与浅滩", "note": "风较大，鸥类常聚集。"},
]

# Relative abundance by species, then local multipliers by site.
SPECIES_BASE = {
    "SP01": 6.0,
    "SP02": 11.0,
    "SP03": 7.0,
    "SP04": 18.0,
    "SP05": 24.0,
    "SP06": 190.0,
    "SP07": 130.0,
    "SP08": 300.0,
}

SITE_MULT = {
    "ST01": {"SP01": 0.6, "SP02": 0.4, "SP03": 0.3, "SP04": 1.2, "SP05": 0.6, "SP06": 0.8, "SP07": 0.4, "SP08": 0.5},
    "ST02": {"SP01": 1.8, "SP02": 0.8, "SP03": 0.7, "SP04": 0.6, "SP05": 1.2, "SP06": 1.8, "SP07": 1.7, "SP08": 1.2},
    "ST03": {"SP01": 0.8, "SP02": 1.1, "SP03": 1.0, "SP04": 0.5, "SP05": 0.9, "SP06": 1.1, "SP07": 1.3, "SP08": 1.5},
    "ST04": {"SP01": 1.4, "SP02": 1.7, "SP03": 0.8, "SP04": 0.9, "SP05": 1.5, "SP06": 1.2, "SP07": 0.9, "SP08": 0.7},
    "ST05": {"SP01": 0.3, "SP02": 0.3, "SP03": 1.4, "SP04": 1.8, "SP05": 0.4, "SP06": 0.4, "SP07": 0.3, "SP08": 0.4},
    "ST06": {"SP01": 0.5, "SP02": 0.6, "SP03": 1.1, "SP04": 1.1, "SP05": 0.7, "SP06": 0.6, "SP07": 1.2, "SP08": 1.8},
}

ARTICLES = [
    {
        "id": "A01",
        "section": "要闻",
        "title": "潮水退到第二道刻度",
        "dek": "东汀迁徙季进入高峰段：从芦荡口到灯塔堤，六条样线都留下了记录；真正需要盯住的，不只是鸟的数量。",
        "body": [
            "10月24日清晨，东汀湿地的潮水退到第二道刻度。芦荡口的泥滩先露出来，勺嘴鹬沿着水线来回筛泥，观测组的记录板在半小时里翻过三页。",
            "从九月下旬开始，东汀的候鸟记录逐日累积。最近一周，黑腹滨鹬、环颈鸻和红嘴鸥在浅滩与堤外水面之间移动，黑脸琵鹭和东方白鹳则更偏爱潮沟与苇塘交界处。",
            "迁徙高峰不是一个整齐的日期。潮位、风向和夜间温度都会把鸟群推向不同的站点。对读者来说，比“来了多少”更重要的是知道数字从哪里来、什么时候截止，以及哪些天其实没有完成观测。",
        ],
        "tags": ["migration", "intertidal", "blackface"],
        "publishedAt": "2026-10-24T08:30:00+08:00",
        "byline": "要闻编辑",
        "cover": "assets/birds/sp02.svg",
        "lead": True,
    },
    {
        "id": "A02",
        "section": "观测",
        "title": "10月24日快报：六站记录仍处高位，浅滩鸟群尚未散场",
        "dek": "截至傍晚，六个观测点都完成了至少一个时段的记录；个别物种的下午时段有缺记。",
        "body": [
            "今天的风从东北转向偏东，上午的浅滩水位比昨天低。芦荡口、碱蓬滩和潮沟北的观测组都在退潮后进入样线，苇塘深和灯塔堤则在下午补记。",
            "从记录看，红嘴鸥在堤外水面占据多数，黑腹滨鹬与环颈鸻仍是浅滩上数量最多的鸻鹬类。勺嘴鹬的记录分散在几处泥滩，单点数量不高，却比一周前稳定。",
            "数据台把每天拆成早晚两个时段，再取较高值，是为了避免把同一批鸟重复相加。今天有个别时段缺记；这类空白在表里按缺测处理，不会填成零。",
        ],
        "tags": ["migration", "method", "intertidal"],
        "publishedAt": "2026-10-24T18:10:00+08:00",
        "byline": "值班编辑",
        "cover": "assets/birds/sp01.svg",
    },
    {
        "id": "A03",
        "section": "保护",
        "title": "把一片滩涂留白：碱蓬滩修复区限流开放",
        "dek": "今年秋天，碱蓬滩修复区只开放一条窄木栈道，观鸟者与鸟群之间的距离被重新画过。",
        "body": [
            "碱蓬滩的红色来得比去年晚一些。修复区把原先直穿滩面的便道改成沿堤木栈道，游客不再能走到水线附近，滩涂中部留出了一块没有脚印的空白。",
            "湿地管理站在开放前做了两次试运行。上午高峰时段把人流限制在栈道容量以内，志愿者在入口解释观鸟规则：不投喂、不追逐、不放鸟鸣。",
            "限流不是把门关起来。管理站把每日开放时段和退潮时间对齐，并在数据台公布观测日期。对鸟群来说，少掉的是惊飞；对社区来说，多出来的是一条可以反复走的路。",
        ],
        "tags": ["restoration", "intertidal", "volunteer"],
        "publishedAt": "2026-10-23T09:20:00+08:00",
        "byline": "保护编辑",
        "cover": "assets/motifs/reeds.svg",
    },
    {
        "id": "A04",
        "section": "社区",
        "title": "清晨五点半的班表：志愿者如何接力六条样线",
        "dek": "东汀的观测季里，每天最早的记录往往从一个普通闹钟开始。",
        "body": [
            "五点半，志愿者周岚（化名）在停车场清点记录板和手电。六条样线分成三组，先走芦荡口和碱蓬滩，再回潮沟北补记。",
            "班表贴在社区活动室的墙上，每人每周两次。有人负责计数，有人负责拍下潮位刻度，也有人专门记录“今天没看见”。后一项常被忽略，却是区分零记录与缺测的依据。",
            "志愿者不替专业调查下结论。他们只把看到的东西按时间、地点和时段写清楚，再由数据编辑汇总。清晨的班表看起来琐碎，却让六站的数据有了连续的骨架。",
        ],
        "tags": ["volunteer", "method", "migration"],
        "publishedAt": "2026-10-22T07:45:00+08:00",
        "byline": "社区编辑",
        "cover": "assets/motifs/reeds.svg",
    },
    {
        "id": "A05",
        "section": "科普",
        "title": "勺嘴鹬的勺子嘴，怎么在泥里找饭吃",
        "dek": "那把像小勺子一样的嘴，并不是用来舀水，而是用来在泥里“筛”出小动物。",
        "body": [
            "勺嘴鹬的嘴端向两侧扩成小勺形。它会先在泥面来回扫，再把嘴伸进浅浅的泥水，靠嘴端的感觉器官寻找小型无脊椎动物。",
            "这种取食方式对滩涂表面很敏感。泥太硬，嘴伸不进去；水太深，鸟又看不准。潮水刚退、泥面还湿亮的那段时间，往往最适合它们。",
            "在东汀的样线表里，勺嘴鹬常出现在潮沟边和碱蓬滩外缘。记录员会分开记早晚两个时段，因为同一片泥滩在涨潮前后可能属于不同的鸟群。",
        ],
        "tags": ["spoonbill", "intertidal", "migration"],
        "publishedAt": "2026-10-21T11:00:00+08:00",
        "byline": "科普编辑",
        "cover": "assets/birds/sp01.svg",
    },
    {
        "id": "A06",
        "section": "要闻",
        "title": "候鸟先到，游客后到：东汀公布观鸟季分区指引",
        "dek": "新的指引把六条样线分成开放、限流和静默三类，观鸟者需要按区进入。",
        "body": [
            "栖湾市东汀湿地保护与教育中心今天发布观鸟季分区指引。开放区集中在堤外栈道，限流区在碱蓬滩外缘，静默区覆盖潮沟北与芦苇深的核心滩涂。",
            "指引没有使用“最佳机位”这样的说法。相反，它建议观鸟者把望远镜对准水线，把脚步留在木栈道上，并尽量在上午高峰后进入。",
            "管理站表示，分区不是永久封控。每两周会根据潮位、鸟群分布和栈道承载情况复核一次，调整结果会写进下一条观测快报。",
        ],
        "tags": ["migration", "intertidal", "volunteer"],
        "publishedAt": "2026-10-20T10:15:00+08:00",
        "byline": "要闻编辑",
        "cover": "assets/motifs/flock.svg",
    },
    {
        "id": "A07",
        "section": "保护",
        "title": "给滩涂做减法：互花米草清理后的第一个秋天",
        "dek": "清理之后，滩面没有立刻变“好看”，先出现的是泥水、空地和重新长出的碱蓬。",
        "body": [
            "去年冬天，东汀在碱蓬滩外缘清理了一片互花米草。今秋第一次完整观测，志愿者发现原先连成片的草带中间出现了一条潮沟，泥滩向外打开。",
            "恢复不是把植被全部拔掉。管理站保留了部分芦苇带和草滩，给小型鸟群留出遮挡；清理区则用木桩标出边界，避免观鸟者误入。",
            "数据编辑提醒，清草区的鸟群变化需要更长时间才能判断。几周的记录只能说明“这里有人来过”，还不能说明“这里已经恢复”。",
        ],
        "tags": ["restoration", "climate", "intertidal"],
        "publishedAt": "2026-10-19T08:50:00+08:00",
        "byline": "保护编辑",
        "cover": "assets/motifs/reeds.svg",
    },
    {
        "id": "A08",
        "section": "观测",
        "title": "早晚两次计数为什么不能相加：东汀样线的新口径",
        "dek": "同一片滩涂、同一群鸟，上午和下午各数一次，直接相加就会把记录变成重复。",
        "body": [
            "东汀的观测表从今年迁徙季起采用两个时段：上午退潮后与下午补记。记录员分别写下两个计数，数据台再取其中较高的一次。",
            "取较高值不是更精确，而是更保守。早晚之间，鸟群可能在站点间移动，也可能因为潮位变化短暂离开。把两个数字相加，会制造出并不存在的“新增”。",
            "这个口径也有边界：它不能识别跨站点的同一批个体，因此全站合计仍然是“记录鸟次”，不是种群数量。数据台把这句话放在图表旁边，避免读者把它当成普查结果。",
        ],
        "tags": ["method", "migration", "intertidal"],
        "publishedAt": "2026-10-18T14:30:00+08:00",
        "byline": "观测编辑",
        "cover": "assets/birds/sp03.svg",
    },
    {
        "id": "A09",
        "section": "社区",
        "title": "从拍鸟到记数：一位志愿者的换机故事",
        "dek": "她把长焦镜头收进包里，换成了记录板、手表和一只能测潮位的旧手机。",
        "body": [
            "林苇（化名）以前拍鸟，按快门的时间比看鸟长。今年秋天，她报名做了观测志愿者，第一件事是把相机包换成记录板。",
            "记录板上的格子并不浪漫：日期、站点、物种、时段、数量、备注。最难填的是“没看见”。她花了几天才习惯写下零，而不是留空。",
            "她说，拍鸟让她记住一只鸟的样子，记数让她记住一群鸟来过的时间。两者不冲突，只是前者属于相册，后者属于可以复查的公共记录。",
        ],
        "tags": ["volunteer", "method"],
        "publishedAt": "2026-10-17T06:55:00+08:00",
        "byline": "社区编辑",
        "cover": "assets/motifs/flock.svg",
    },
    {
        "id": "A10",
        "section": "科普",
        "title": "黑脸琵鹭的“黑脸”，其实是一张裸皮",
        "dek": "识别黑脸琵鹭，先看嘴，再看脸；黑色的脸不是羽毛，而是眼睛周围裸露的皮肤。",
        "body": [
            "黑脸琵鹭的嘴扁平而长，末端扩成琵琶形。眼先、眼周和额部有黑色裸皮，和白色羽毛形成很清楚的对比。",
            "在东汀，它们常在潮沟与浅水塘交界处活动，觅食时把嘴半张着伸入水中，左右扫动。远看像一把白色的勺子，近看才看得出那张“黑脸”。",
            "观察时不要为了拍正面而靠近水线。黑脸琵鹭对突然的移动很敏感，受惊后会整群起飞。留在栈道上，用望远镜也能看清嘴形。",
        ],
        "tags": ["blackface", "intertidal", "migration"],
        "publishedAt": "2026-10-16T12:20:00+08:00",
        "byline": "科普编辑",
        "cover": "assets/birds/sp02.svg",
    },
    {
        "id": "A11",
        "section": "要闻",
        "title": "潮沟口的小卖部撤摊之后",
        "dek": "观鸟季的人流带来了生意，也带来了垃圾和越界。一次撤摊，让社区重新讨论“靠鸟吃鸟”这件事。",
        "body": [
            "潮沟口的临时小卖部在国庆后撤了摊。管理站说，摊点占用了栈道入口，包装袋也经常被风吹到滩面上。",
            "摊主没有离开太久。社区协调会在十月中旬开了一次会，讨论把摊位迁到停车场一侧，并约定只卖不需要现场加工的食品。",
            "对观鸟者来说，少了一个买水的地方；对社区来说，问题没有被“清理”掉，而是被移到了一个更可控的位置。迁徙季的管理，很多时候就是这类细小的重新安排。",
        ],
        "tags": ["volunteer", "intertidal"],
        "publishedAt": "2026-10-15T10:40:00+08:00",
        "byline": "要闻编辑",
        "cover": "assets/motifs/reeds.svg",
    },
    {
        "id": "A12",
        "section": "保护",
        "title": "老盐垛的芦苇割了三分之一：为谁留出通道",
        "dek": "收割不是清空。留下三分之二的苇带，为的是给鸟群留出遮挡，也给潮水留出进出的路。",
        "body": [
            "老盐垛的芦苇在十月初完成了一次轮割，预留了三分之一不割。留下的苇带从堤根延伸到潮沟，割过的区域则露出低矮的盐蒿。",
            "管理站说，轮割的目的是控制芦苇扩张，同时保留夜栖和躲避猛禽的遮挡。割得太干净，鸟群不会停；完全不割，潮沟又会被淤塞。",
            "观测组会在接下来两周重点看这一带的夜间记录。白天的数量不能说明夜栖质量，夜间的补记和次日清晨的对照，才更有参考价值。",
        ],
        "tags": ["restoration", "intertidal", "climate"],
        "publishedAt": "2026-10-14T09:05:00+08:00",
        "byline": "保护编辑",
        "cover": "assets/motifs/reeds.svg",
    },
    {
        "id": "A13",
        "section": "观测",
        "title": "夜班观测：气温下降后，灯塔堤上的鸟群如何换位",
        "dek": "日落后，灯塔堤的风向改变，鸟群从堤外侧移向内侧的浅水。记录员在冷风里写下第一行夜间数据。",
        "body": [
            "十月十三日傍晚，灯塔堤的风力比白天弱，气温降到十四摄氏度。观测组在堤顶架起单筒望远镜，隔着水面看鸟群从外堤飞向内塘。",
            "夜班只记录是否发生大规模换位，不做精确计数。理由很简单：光线不足时，数量误差会比白天大得多。记录表上多了一栏“能见度”，用来标记这类限制。",
            "夜间数据不进入白天的日合计，而是单独存放。数据台目前只展示早晚两个日间时段，这是为了避免把不同可靠性的数字混在一起。",
        ],
        "tags": ["method", "climate", "migration"],
        "publishedAt": "2026-10-13T19:00:00+08:00",
        "byline": "观测编辑",
        "cover": "assets/birds/sp04.svg",
    },
    {
        "id": "A14",
        "section": "科普",
        "title": "为什么同一批鸟，早上数出来和傍晚不一样",
        "dek": "不是会说谎的鸟，是潮水、光线和观测时段一起改变了“看见”的条件。",
        "body": [
            "同一个站点，早上数到一百多只，傍晚可能只剩一半。鸟没有全部飞走，潮水也没把滩涂淹没，但它们的聚集位置已经变了。",
            "早上退潮后，泥滩裸露，鸟群分散在水线附近；下午涨潮，它们被逼向堤内的高滩和苇塘，和芦苇、堤坝重叠后，更难辨认。",
            "所以东汀把早晚两个时段分开记录，再取较高值。这样做的目的不是制造一个更漂亮的数字，而是让读者知道：每一次计数都发生在特定的时间和条件下。",
        ],
        "tags": ["method", "intertidal", "migration"],
        "publishedAt": "2026-10-12T08:10:00+08:00",
        "byline": "科普编辑",
        "cover": "assets/birds/sp07.svg",
    },
    {
        "id": "A15",
        "section": "社区",
        "title": "一张手绘地图的修订：志愿者补上三处潮沟",
        "dek": "地图上原本空白的地方，原来有一条会随潮水改道的潮沟。",
        "body": [
            "社区活动室墙上挂着一张手绘的东汀湿地地图，最早是志愿者用铅笔画的。十月的一次讨论中，三个人同时指出：潮沟北侧少画了一条支汊。",
            "视觉编辑把原图重新描了一遍，用虚线标出季节性潮沟，并注明“会变”。新的版本不再追求把每一条水线画准，而是强调它每年都会改。",
            "修订后的地图被放进了观鸟指引，也被用作数据台的背景草图。它没有坐标精度，只帮助读者理解六条样线之间的相对位置。",
        ],
        "tags": ["volunteer", "intertidal", "restoration"],
        "publishedAt": "2026-10-11T15:25:00+08:00",
        "byline": "视觉编辑",
        "cover": "assets/motifs/tide.svg",
    },
    {
        "id": "A16",
        "section": "要闻",
        "title": "栖湾市发布候鸟迁徙季交通与观鸟提示",
        "dek": "周末上午的堤顶路容易拥堵，管理站建议错峰进入，并把望远镜留在栈道范围内。",
        "body": [
            "栖湾市东汀湿地保护与教育中心发布迁徙季提示：周末上午八点到十点是入口最拥挤的时段，建议观鸟者提前或延后一小时进入。",
            "堤顶路只允许小型车辆通行，停车位集中在湿地入口西侧。管理站提醒，不要把车停在潮沟口的应急通道上，也不要携带宠物进入滩涂。",
            "提示还列出三种不推荐的行为：投喂、追逐、用手机播放鸟鸣。这些行为会改变鸟群的自然移动，也会让记录失去意义。",
        ],
        "tags": ["migration", "volunteer"],
        "publishedAt": "2026-10-10T09:30:00+08:00",
        "byline": "要闻编辑",
        "cover": "assets/motifs/flock.svg",
    },
    {
        "id": "A17",
        "section": "保护",
        "title": "湿地边界的木桩：一次关于“看得见”的管理试验",
        "dek": "没有围栏，只有一排低矮木桩。它们并不阻挡人，却让边界变得可见。",
        "body": [
            "在今年迁徙季，东汀在部分滩涂边缘打下一排木桩，桩顶涂成浅色，间距大约二十米。没有铁丝网，也没有“禁止入内”的红牌。",
            "管理站的解释是，硬围栏会改变鸟群对地形的判断，也会让社区产生被排除的感觉。木桩只负责提示：“再往前是核心滩涂”。",
            "几周下来，木桩外的脚印明显少了，但并非零。管理站正在考虑在入口增加一块小牌子，说明木桩的含义，而不是增加更多桩。",
        ],
        "tags": ["restoration", "volunteer", "intertidal"],
        "publishedAt": "2026-10-09T11:45:00+08:00",
        "byline": "保护编辑",
        "cover": "assets/motifs/reeds.svg",
    },
    {
        "id": "A18",
        "section": "观测",
        "title": "一份被潮水改写的样线表",
        "dek": "潮沟北的样线被一次意外涨潮截断，记录表上留下了两格空白。",
        "body": [
            "十月五日清晨，潮沟北的样线在走到第三段时被上涨的潮水截断。记录员没有绕行，而是在安全位置退回，上午与下午的勺嘴鹬两格都留空。",
            "这份表后来被保存下来。数据台没有把缺失的时段补成零，而是标成“缺测”；当天其他物种的数据照常进入统计。",
            "观测组在复盘时写下一句：能被看见的空白，比被填满的表格更有用。下一次，他们准备把潮位站的即时读数带进现场。",
        ],
        "tags": ["method", "intertidal", "climate"],
        "publishedAt": "2026-10-08T07:30:00+08:00",
        "byline": "观测编辑",
        "cover": "assets/birds/sp06.svg",
        "correction": {
            "text": "更正：文中站点原写为潮沟南，应为潮沟北；2026-10-17 18:05 修订。",
            "date": "2026-10-17T18:05:00+08:00",
        },
    },
    {
        "id": "A19",
        "section": "科普",
        "title": "小天鹅为何在浅水里排成队",
        "dek": "队列不是表演。浅水、风向和取食方式，让它们的身体自然排成一条线。",
        "body": [
            "小天鹅在浅水里取食时，会把长颈伸到水面下，身体保持水平。几只鸟一起移动，后面的鸟会沿着前面的水线走，队列就这样出现了。",
            "在东汀，小天鹅多见于苇塘深和灯塔堤内侧，喜欢水深不超过它们脖子长度的地方。它们不会在陡岸停留，也不喜欢被人从堤上俯视。",
            "观测记录里，小天鹅的数量比黑腹滨鹬少得多，但它们的出现常被当作迁徙季深入的信号。记录员会特别注明水深和风向，因为这些条件会改变它们停留的位置。",
        ],
        "tags": ["migration", "climate", "intertidal"],
        "publishedAt": "2026-10-07T13:10:00+08:00",
        "byline": "科普编辑",
        "cover": "assets/birds/sp04.svg",
    },
    {
        "id": "A20",
        "section": "社区",
        "title": "老年观鸟队的望远镜维修课",
        "dek": "镜片里的小霉点，可能比一只没认出来的鸟更让人沮丧。",
        "body": [
            "社区活动室的桌上摆着六副望远镜，最旧的一副皮盒已经开裂。维修课没有讲师，只有一位志愿者带着棉签、气吹和一小瓶镜头水。",
            "大家学的不是拆镜片，而是先判断问题出在哪一层：目镜、物镜，还是眼罩。能擦的擦，不能擦的送去维修，不在现场硬拆。",
            "维修课结束后，老年观鸟队把每副望远镜的编号和状态写在卡片上，放回柜子。下一次清晨观测，他们至少能确认手里的镜子是清楚的。",
        ],
        "tags": ["volunteer", "method"],
        "publishedAt": "2026-10-06T09:15:00+08:00",
        "byline": "社区编辑",
        "cover": "assets/motifs/flock.svg",
    },
    {
        "id": "A21",
        "section": "要闻",
        "title": "东汀湿地与三所学校共建“潮汐课堂”",
        "dek": "课堂不在教室里。学生先用一周记录潮位，再带着问题走进栈道。",
        "body": [
            "东汀湿地与栖湾市三所学校合作的“潮汐课堂”本周开课。第一节课没有讲鸟种，而是让学生记录学校附近一处水面的潮位变化。",
            "第二节课，学生带着自己的记录来到湿地，对照栈道边的潮位标尺，观察同一时间不同位置的差别。观测组只负责安全和提问，不替学生给答案。",
            "课程的最后一项作业是写一条“给观鸟者的提醒”。有学生写了“不要为了拍照走到泥里”，也有人写“请把没看见的日子也记下来”。",
        ],
        "tags": ["volunteer", "method", "migration"],
        "publishedAt": "2026-10-05T10:05:00+08:00",
        "byline": "要闻编辑",
        "cover": "assets/motifs/reeds.svg",
    },
    {
        "id": "A22",
        "section": "保护",
        "title": "恢复一片泥滩需要几年：从一张监测表说起",
        "dek": "第一年看泥，第二年看草，第三年才看鸟。恢复的进度，不能只由某一天的数量决定。",
        "body": [
            "东汀的泥滩恢复记录从三年前开始。第一年只测潮沟和泥面高程，第二年加入植被覆盖，第三年才开始把鸟群记录放进同一张表。",
            "管理站把恢复目标拆成三层：潮水能不能进出、底栖动物能不能留下来、鸟群能不能在低潮时找到食物。三层的周期不一样，不能用同一天的观察下结论。",
            "公众更容易看到第三层，也更容易被某一天的数量打动。监测表把前两层放在前面，是想提醒读者：鸟群出现之前，滩涂已经先发生了变化。",
        ],
        "tags": ["restoration", "climate", "method"],
        "publishedAt": "2026-10-03T08:40:00+08:00",
        "byline": "保护编辑",
        "cover": "assets/motifs/reeds.svg",
    },
    {
        "id": "A23",
        "section": "观测",
        "title": "十月的第一场北风：迁徙季的“发令枪”",
        "dek": "北风把鸟群从北面的停歇地推下来，也把潮位和能见度一起改写。",
        "body": [
            "十月一日，东汀刮起今年秋天第一场持续的北风。当天下午，灯塔堤外侧的红嘴鸥和小型鸻鹬类明显增多，部分鸟群沿着水线向南移动。",
            "风向不是唯一的信号，但它常常是迁徙季的“发令枪”。北风带来的降温会让鸟群缩短在单一站点的停留时间，也会改变它们使用浅滩和苇塘的比例。",
            "数据编辑提醒，单日的变化不能直接归因于风。潮位、观测时段和站位都会进入同一天的记录，数据台把它们放在一起，是为了让读者看见变化的背景。",
        ],
        "tags": ["climate", "migration", "intertidal"],
        "publishedAt": "2026-10-01T16:20:00+08:00",
        "byline": "数据编辑",
        "cover": "assets/birds/sp08.svg",
    },
    {
        "id": "A24",
        "section": "科普",
        "title": "观鸟季的边界：不喂食、不追逐、不播放鸟鸣",
        "dek": "把鸟留在远处，是观鸟者能为它们做的最直接的一件事。",
        "body": [
            "迁徙季的东汀，栈道上有三种常见行为最容易把鸟群惊飞：投喂、追逐，以及用手机播放鸟鸣。管理站把它们写进入口提示，也写进志愿者的班前说明。",
            "投喂会改变鸟群的取食路线，追逐会让鸟群把能量花在起飞上，播放鸟鸣则会让它们误判领地或同伴的位置。三种行为的共同点是：都把人放在了鸟群的决策里。",
            "观鸟不是把鸟看清，而是学会在看不见的地方停下。带上望远镜，留在栈道，记录下你所看到的时间、地点和条件，这已经足够。",
        ],
        "tags": ["volunteer", "migration", "intertidal"],
        "publishedAt": "2026-09-29T09:00:00+08:00",
        "byline": "科普编辑",
        "cover": "assets/birds/sp07.svg",
    },
]


def build_observations():
    rng = random.Random(8427)
    rows = []
    for day_index, day in enumerate(DATES):
        iso = day.isoformat()
        season = 0.35 + 0.85 * math.exp(-((day_index - 25) / 8.5) ** 2)
        for site in SITES:
            for species in SPECIES:
                for period, multiplier in (("AM", 1.0), ("PM", 0.82)):
                    # Two deliberately constructed boundary cases for SP01.
                    if species["id"] == "SP01" and iso == "2026-10-05":
                        value = None
                    elif species["id"] == "SP01" and iso == "2026-10-03":
                        value = 0
                    else:
                        if rng.random() < 0.018:
                            value = None
                        else:
                            base = (
                                SPECIES_BASE[species["id"]]
                                * season
                                * SITE_MULT[site["id"]][species["id"]]
                                * multiplier
                            )
                            noise = rng.lognormvariate(-0.02, 0.28)
                            value = max(0, int(round(base * noise)))
                    rows.append(
                        {
                            "date": iso,
                            "site": site["id"],
                            "species": species["id"],
                            "period": period,
                            "count": value,
                        }
                    )
    return rows


def enrich_articles():
    out = []
    for item in ARTICLES:
        body_chars = sum(len(p) for p in item["body"])
        extra = dict(item)
        extra["readingMinutes"] = max(1, round(body_chars / 280))
        extra["synthetic"] = True
        out.append(extra)
    return out


def write_json(path: Path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    INPUT.mkdir(exist_ok=True)
    REFERENCE.mkdir(exist_ok=True)
    articles = enrich_articles()
    observations = build_observations()

    write_json(INPUT / "articles.json", articles)
    write_json(INPUT / "species.json", SPECIES)
    write_json(INPUT / "sites.json", SITES)
    write_json(INPUT / "tags.json", TAGS)

    with (INPUT / "observations.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["date", "site", "species", "period", "count"])
        for row in observations:
            writer.writerow(
                [
                    row["date"],
                    row["site"],
                    row["species"],
                    row["period"],
                    "" if row["count"] is None else row["count"],
                ]
            )

    payload = {
        "meta": {
            "title": "潮线 TIDELINE",
            "subtitle": "东汀滨海湿地迁徙季新闻资讯门户",
            "dataStart": DATES[0].isoformat(),
            "dataEnd": DATES[-1].isoformat(),
            "periods": ["AM", "PM"],
            "synthetic": True,
            "disclaimer": "虚构数据·非真实观测",
            "source": "ClawHunt Visual Coding Task #00148 (synthetic)",
            "license": "CC BY 4.0 (data/text/art), MIT (code)",
        },
        "sections": SECTIONS,
        "tags": TAGS,
        "species": SPECIES,
        "sites": SITES,
        "articles": articles,
        "observations": [
            [row["date"], row["site"], row["species"], row["period"], row["count"]]
            for row in observations
        ],
    }
    (REFERENCE / "data.js").write_text(
        "/* Generated from ../input by input/generate.py. Synthetic data. */\n"
        "window.TIDELINE = "
        + json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        + ";\n",
        encoding="utf-8",
    )

    print(f"Wrote {len(articles)} articles, {len(observations)} observation rows.")
    print(f"Data window: {DATES[0]} .. {DATES[-1]}; {len(SITES)} sites; {len(SPECIES)} species.")
    missing = sum(1 for row in observations if row["count"] is None)
    zeros = sum(1 for row in observations if row["count"] == 0)
    print(f"Missing cells: {missing}; explicit zero cells: {zeros}.")


if __name__ == "__main__":
    main()
