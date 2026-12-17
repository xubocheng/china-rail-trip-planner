# China 43-City High-Speed Rail Hub Playbook

Machine-readable coordinates and metadata for all **43 cities / 120 stations** live in [china_stations.json](china_stations.json) and are loaded automatically by `scripts/geo_distance.py`. Use this quick-reference guide to catch multi-station pitfalls, new HSR corridors, and peak-hour bottlenecks.

## Table of Contents
1. [East China 华东 (14 Cities)](#east-china-华东)
2. [North China 华北 (5 Cities)](#north-china-华北)
3. [South China 华南 & Hong Kong (9 Cities)](#south-china-华南--hong-kong)
4. [Central China 华中 (3 Cities)](#central-china-华中)
5. [Southwest China 西南 (4 Cities)](#southwest-china-西南)
6. [Northwest China 西北 (4 Cities)](#northwest-china-西北)
7. [Northeast China 东北 (4 Cities)](#northeast-china-东北)

---

## East China 华东

- **上海 (5 stations)**:
  - **上海南** (Lines 1/3/15, `medium`): Major HSR hub after **沪苏湖高铁**—direct ~1h10m–1h30m from **杭州西/湖州/苏州南/杭州东**. Far closer to Xuhui/Huaihai Rd/Xujiahui than Hongqiao.
  - **上海虹桥** (Lines 2/10/17/Airport Link, `large`): Highest national frequency, but 16–20 km from downtown; Yan'an Elevated jams severely on weekday/Friday evenings.
  - **上海站** (Lines 1/3/4, `large`): Downtown Jing'an/People's Square, mainly Jinghu/Huning; **no direct trains from 杭州西**.
  - **上海松江** (Line 9, `medium`): New 沪苏湖 hub; ~45–60 min metro to downtown core.
  - **上海西** (Lines 11/15, `medium`): Selected Huning intercity stops (Putuo/Zhenru).
- **杭州 (4 stations)**:
  - **杭州东** (Lines 1/4/6/19, `large`): Main hub with highest overall frequency.
  - **杭州西** (Lines 3/19, `medium`): Future Sci-Tech City/Yuhang; direct HSR to Shanghai South & Hongqiao via 沪苏湖 and Wenzhou via 杭温. Late-night arrival (>=22:45) requires taxi/ride-hailing.
  - **杭州站** (Lines 1/5, `medium`): Closest to West Lake, limited HSR trains.
  - **杭州南** (Line 5, `medium`): Xiaoshan/Binjiang South.
- **南京 (2 stations)**: **南京南** (Lines 1/3/S1/S3, `large`, all corridors) vs **南京站** (Lines 1/3, `medium`, Xuanwu Lake/Xinjiekou North, strong Huning intercity).
- **苏州 (6 stations)**: **苏州站** (Lines 2/4, old town), **苏州园区** (Lines 3/8, SIP/Jinji Lake #1 choice), **苏州北** (Line 2, Jinghu HSR, ~35–45 min metro from old town), **苏州南** (Wujiang Fenhu, 沪苏湖—**40–50 km from downtown Suzhou, do not confuse with downtown!**), **苏州新区** (Lines 3/6), **昆山南** (18 min to Shanghai Hongqiao).
- **无锡 (3 stations)**: **无锡站** (Lines 1/3, downtown Huning), **无锡东** (Line 2, Jinghu HSR, ~30 min to center), **无锡新区** (Line 3, Xinwu Hi-Tech Zone).
- **常州 (2 stations)**: **常州站** (Line 1, downtown Huning) vs **常州北** (Line 1, Jinghu HSR).
- **宁波 (3 stations)**: **宁波站** (Lines 2/4, `large`, right in downtown Haishu); **余姚北** / **奉化** only for county-level trips.
- **温州 (2 stations)**: **温州南** (S1 Line, `large`, main hub) vs **温州北** (new 杭温高铁 hub, cuts travel time to Hangzhou West sharply).
- **合肥 (3 stations)**: **合肥南** (Lines 1/4/5, `large`, main HSR hub), **合肥站** (Lines 1/3, north downtown), **合肥西** (Line 3, Shushan/Hi-Tech Zone new hub—verify live trains on 12306).
- **济南 (3 stations)**: **济南西** (Line 1, `large`, Jinghu main hub, ~13 km west of Quancheng Sq), **济南站** (`medium`, closest to downtown/Baotu Spring), **济南东** (Line 3, `large`, Jiqing HSR, far east).
- **青岛 (3 stations)**: **青岛站** (Lines 1/3, `medium`, Shinan old town/seafront #1 choice), **青岛北** (Lines 1/3/8, `large`, highest HSR frequency), **青岛西** (West Coast New Area—very far from downtown).
- **厦门 (2 stations)**: **厦门站** (Line 3/BRT, `medium`, **inside Xiamen Island**—always prefer when direct trains exist!) vs **厦门北** (Line 1, `large`, Jimei off-island, ~45–55 min metro to Siming).
- **福州 (2 stations)**: **福州站** (Line 1, `medium`, downtown north—closer) vs **福州南** (Lines 1/5, `large`, Fuxia HSR hub, ~30–40 min metro to Gulou).
- **南昌 (3 stations)**: **南昌西** (Lines 2/4, `large`, main HSR hub in Honggutan), **南昌站** (Line 2, old town), **南昌东** (Changjinghuang HSR east hub).

---

## North China 华北

- **北京 (7 stations)**:
  - **北京南** (Lines 4/14, `large`): Jinghu/Jingjin main hub; taxi queues routinely exceed 30 min at night—strongly prefer Metro 4/14.
  - **北京西** (Lines 7/9, `large`): Jingguang/Zhengxi main hub.
  - **北京朝阳** (Line 3, `large`): Jingha Northeast HSR hub (Metro Line 3 dramatically improves access to Guomao/Chaoyang).
  - **北京丰台** (Lines 10/16, `large`): Mega-hub near Lize CBD; long internal walks.
  - **北京站** (Line 2, `medium`): Inside 2nd Ring Rd; check for select Jingha/Jingtang/Jingjin trains.
  - **北京北** (Lines 2/4/13, Xizhimen) & **清河** (Lines 13/Changping, Haidian North/Zhongguancun Software Park): Jingzhang HSR.
- **天津 (4 stations)**: **天津站** (Lines 2/3/9, `large`, downtown #1 choice for Beijing–Tianjin intercity), **天津西** (Lines 1/6, `large`), **天津南** (Line 3, Jinghu HSR, ~35–40 min metro to downtown), **滨海** (Binhai New Area only).
- **石家庄 (2 stations)**: **石家庄站** (Lines 2/3, `large`, main hub) vs **石家庄东** (Line 1, Hi-Tech Zone east).
- **太原 (2 stations)**: **太原南** (Line 1, `large`, main HSR hub) vs **太原站** (Line 1, downtown).
- **呼和浩特 (2 stations)**: **呼和浩特东** (Line 1, `large`, main HSR hub) vs **呼和浩特站** (Line 2, downtown).

---

## South China 华南 & Hong Kong

- **广州 (6 stations)**:
  - **广州南** (Lines 2/7/22/Foshan 2, `large`): Biggest South China hub, but Panyu location takes 40–50 min metro to Zhujiang New Town.
  - **广州东** (Lines 1/3/11, `medium`): **Tianhe CBD / Zhujiang New Town #1 choice** for Shenzhen/Hong Kong/Chaoshan/Ganshen trains—saves 30+ min over Guangzhou South.
  - **广州白云** (Line 8 access, `large`): New mega-hub in northwest Guangzhou.
  - **广州站** (Lines 2/5, Yuexiu), **广州北** (Line 9, Huadu/Airport), **新塘** (Line 13, Guangshan HSR/Zengcheng).
- **深圳 (5 stations)**:
  - **深圳北** (Lines 4/5/6, `large`): Highest overall frequency; Line 4 crowds heavily at peak.
  - **福田** (Lines 2/3/11/14, `medium`): Underground CBD station—unbeatable for Futian/Nanshan business trips to/from Guangzhou South & Hong Kong West Kowloon.
  - **深圳站** (Lines 1/9, Luohu), **深圳坪山** (Line 16, east), **光明城** (Line 6 branch, Guangming Science City).
- **东莞 (3 stations)**: **虎门** (Line 2, main Guangshen-HK HSR hub), **东莞南** (Tangxia, Ganshen HSR), **东莞站** (Line 2, Shilong).
- **佛山 (1 main station)**: **佛山西** (Foshan Line 3, `large`); for Chancheng/Guicheng, also check **广州南** + Foshan Line 2.
- **珠海 (1 main station)**: **珠海站** (Gongbei Port, downtown south).
- **香港 (1 HSR station)**: **香港西九龙** (MTR Austin / Kowloon Station, `large`). **CRITICAL**: Co-located Mainland+HK immigration ("一地两检")—budget **>=45 min** before departure for clearance!
- **南宁 (2 stations)**: **南宁东** (Line 1, `large`, main HSR hub) vs **南宁站** (Lines 1/2, old town).
- **海口 (2 stations)** & **三亚 (1 station)**: **海口东** (downtown) / **美兰** (airport rail-air seamless transfer) / **三亚站** (Hainan Ring HSR).

---

## Central China 华中

- **武汉 (4 stations)**: **武汉站** (Lines 4/5/19, `large`, Jingguang main hub, Line 19 fast to Optics Valley), **汉口站** (Line 2, `large`, Hankou CBD #1 choice), **武昌站** (Lines 4/7, Wuchang old town), **武汉东** (Lines 2/11, **Optics Valley core #1 choice**).
- **长沙 (3 stations)**: **长沙南** (Lines 2/4/Maglev, `large`, ~25 min Line 2 direct to Wuyi Square), **长沙站** (Lines 2/3, downtown), **长沙西** (Hexi/Xiangjiang New Area—verify live 12306 service).
- **郑州 (3 stations)**: **郑州东** (Lines 1/5/8, `large`, main HSR hub in Zhengdong CBD), **郑州站** (Lines 1/10, Erqi downtown), **郑州航空港** (airport zone, far from downtown).

---

## Southwest China 西南

- **成都 (3 main stations)**: **成都东** (Lines 2/7, `large`, ~15 min Line 2 direct to Chunxi Rd/Taikoo Li), **成都南** (Lines 1/7/18, `medium`, **Hi-Tech Zone/Tianfu Ave/Financial City #1 choice**), **成都西** (Lines 4/9, Qingyang/Wenjiang).
- **重庆 (4 stations)**: **重庆北** (Lines 3/4/10/Loop, `large`, best downtown access—note North vs South Square), **重庆西** (Lines 5/Loop, `large`, ~40–50 min to Jiefangbei), **沙坪坝** (Lines 1/9/Loop, `medium`, fast Chengyu HSR), **重庆东** (Nan'an Chayuan new mega-hub—verify live 12306 service).
- **昆明 (2 stations)**: **昆明站** (Lines 1/2, `medium`, downtown—prefer when direct trains exist!) vs **昆明南** (Lines 1-branch/4, `large`, Chenggong New Area, ~50–60 min metro to old town).
- **贵阳 (3 stations)**: **贵阳北** (Line 1, `large`, main hub, ~15 min Line 1 to downtown), **贵阳东** (no direct metro—avoid if possible or budget taxi), **贵阳站** (Line 1, old town).

---

## Northwest China 西北

- **西安 (2 stations)**: **西安北** (Lines 2/4/14, `large`, main HSR hub, ~35–40 min Line 2 to Bell Tower, Line 14 direct to airport) vs **西安站** (Line 4, `medium`, right by the City Wall/Bell Tower for D/C trains).
- **兰州 (2 stations)**: **兰州西** (Lines 1/2, `large`, main HSR hub) vs **兰州站** (Line 2, downtown east).
- **银川 (1 main station)**: **银川站** (`medium`, ~20–30 min taxi/bus to downtown).
- **乌鲁木齐 (1 main station)**: **乌鲁木齐站** (`large`, ~10–12 km from downtown core).

---

## Northeast China 东北

- **沈阳 (3 stations)**: **沈阳北** (Lines 2/4, `large`, Shenhe CBD) and **沈阳站** (Line 1, `large`, Taiyuan St CBD) are both super central; **沈阳南** (Line 4, Hunnan/Airport) is far south.
- **大连 (2 stations)**: **大连站** (Lines 2-near/3/5, `medium`, downtown Qingniwaqiao—prefer when direct trains exist) vs **大连北** (Lines 1/2, `large`, main HSR hub, ~30–40 min metro to downtown).
- **长春 (2 stations)**: **长春站** (Lines 1/3/4, `large`, downtown core) vs **长春西** (Lines 2/6, `large`, Hada HSR hub, ~25–30 min Line 2 to downtown).
- **哈尔滨 (3 stations)**: **哈尔滨站** (Line 2, `large`, **closest to Central St / St. Sophia Cathedral**—check first!), **哈尔滨西** (Line 3, `large`, main Hada HSR hub), **哈尔滨北** (Line 2, Songbei/Ice & Snow World side).
