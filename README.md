# 🚄 China Rail Trip Planner (`china-rail-trip-planner`)

> **面向 AI Agent 的中国高铁全链路选站、精准测距、时间反推与 12306 实时查票开源 Skill**  
> An open-source Agent Skill covering **43 major Chinese HSR cities (120 stations)** for end-to-end station selection, 4-tier distance verification, deterministic time-budgeting, and live 12306 ticket planning — from natural-language queries or event invitation posters/screenshots.

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/Release-v1.1.0-brightgreen.svg)](https://github.com/xubocheng/china-rail-trip-planner/releases)
[![Coverage](https://img.shields.io/badge/Coverage-43%20Cities%20%7C%20120%20Stations-orange.svg)](#三全国-43-城-120-座高铁枢纽完整覆盖表)
[![Python](https://img.shields.io/badge/Scripts-Python%203%20Stdlib%20Only-yellow.svg)](skills/china-rail-trip-planner/scripts/geo_distance.py)

---

## 一、这个 Skill 是用来做什么的？

当你跨城参加**晚宴、会议、面试、演唱会、拜访客户或短途出差**时，真正困扰你的往往不是“有没有高铁”，而是下面这四个连环问题：

1. **离目的地最近、最方便的是哪个高铁站？**  
   大城市动辄 3–7 个火车站（如北京 7 站、广州 6 站、苏州 6 站、上海 5 站、深圳 5 站）。只看直线距离经常踩坑——**最近的不一定有直达车，班次最多的可能离市区最远且晚高峰堵死**。
2. **目标地址到最近地铁站到底有多远？几号口出？**  
   内置**四级地理距离核验引擎**（[`scripts/geo_distance.py`](skills/china-rail-trip-planner/scripts/geo_distance.py) + 43 城 120 站坐标库），避免大模型靠印象拍脑袋估距离，并明确标注距离核验来源。
3. **我应该买什么车次、什么时间段的票？几点出门？**  
   结合**确定性时间预算脚本**（[`scripts/time_budget.py`](skills/china-rail-trip-planner/scripts/time_budget.py)）与 **12306 官方公开余票页实查**，扣除出站步行、进站安检、市内接驳和周五晚高峰拥堵，按“宽裕 / 均衡推荐 / 极限卡点”分级给出真实余票与票价。
4. **回程赶得上末班车吗？需要提前几分钟离场？落地太晚怎么办？**  
   精确算出每趟晚班车对应的**最晚离场时刻**；若当晚无合适末班车，自动触发**同城备选车站**与**次日早班车**双兜底，并在落地晚于 `22:45` 时预警地铁停运、提醒提前约车。

**支持两种输入方式**：
- 📷 **直接丢一张图片**：活动海报、邀请函、会议日程截图、订座确认单（Agent 自动识别日期、起止时间与详细地址）。
- 💬 **直接一句话提问**：“我明晚要去 XX 地址参加活动，从 XX 站出发，离哪个高铁站最近？买什么票？几点走？回程也帮我看看。”

---

## 二、核心原理解读：如何确定“目标位置 ↔ 地铁站 / 高铁站”的距离？

这是很多用户最关心的问题：**AI 到底是怎么判断目标地址离哪个地铁站、哪个高铁站最近的？靠猜还是靠算？**

在 `v1.1.0` 中，我们将距离判断彻底工程化为**四级递进核验体系（4-Tier Verification Ladder）**，并要求 Agent 在最终报告里**透明标注本次采用的是哪一级核验方式**：

| 层级 | 核验方式 | 精度与原理 | 触发条件 |
| :--- | :--- | :--- | :--- |
| **Tier 1（最精确）** | **高德地图 Web Service API**（`scripts/geo_distance.py` 读取 `AMAP_KEY`） | 门牌级地理编码（GCJ-02）→ 半径 2.5km 地铁站 POI 检索（精确米数+线路）→ 调用高德**真实公交地铁路径规划**与**真实驾车路径规划**到该城所有高铁站 | 用户/环境配置了免费的 `AMAP_KEY` 环境变量 |
| **Tier 2（无 Key 精准）** | **浏览器访问网页地图**（高德地图 `ditu.amap.com` / 百度地图 `map.baidu.com`，无需登录） | 直接在网页地图查真实步行导航米数、精确地铁出口号、真实换乘站数与驾车公里数 | 无 `AMAP_KEY`，且目标地址较偏僻/新建园区/需要精确出口号 |
| **Tier 3（无 Key 程序化）** | **开源 OSM 地理编码 + Overpass 地铁口检索 + 43 城 120 站坐标库 Haversine 测距** | 通过 OpenStreetMap 获取目标坐标与周边地铁站/出入口节点，使用球面距离公式（Haversine）并乘以城市经验绕行系数校准（**步行 ×1.30，步速 75m/min；驾车 ×1.35，平峰/高峰分速**），对全城高铁站做数学确定性排序 | 无 `AMAP_KEY` 时的默认快速脚本模式（也支持直接传 `--lat --lon` 离线测距） |
| **Tier 4（兜底交叉核验）** | **联网多源交叉检索 + 枢纽手册** | 定向检索 `"<地址> 最近地铁站 几号口 步行 几米"` 与 `"<地址> 到 <高铁站> 地铁 打车 公里"`，结合内置 43 城枢纽库交叉核验 | OSM 缺少该中文门牌号且无需/无法打开网页地图时 |

### 为什么要区分“直线距离”与“实际步行/路网距离”？
- 城市里从地铁站走到门牌号，**实际步行距离通常是直线距离的 1.25–1.35 倍**；如果中间隔着河流、高架或大型换乘站地下通道（如上海人民广场/徐家汇、北京西直门、深圳车公庙），选错出口往往多走 8–12 分钟。
- 选高铁站更不能只看直线距离：例如上海华亭路 72 号距上海站仅 6–7 km、距上海南站 7–8 km，但**杭州西站根本没有直达上海站的列车**；只有把**地理距离 + 地铁直达性 + 高峰拥堵 + 12306 真实直达覆盖**四维叠加，才能得出真正靠谱的最优车站。

### 整体五步端到端架构

```mermaid
flowchart LR
    A["1. 输入解析<br/>文字提问 / 活动海报截图"] --> B["2. 四级距离核验 + 43城枢纽库<br/>scripts/geo_distance.py"]
    B --> C["3. 确定性时间预算<br/>scripts/time_budget.py"]
    C --> D["4. 12306 公开页实查<br/>城市级检索 + 实时余票/票价 + 兜底"]
    D --> E["5. 结构化决策输出<br/>选站对比 + 核验来源 + 去/回程表 + 避坑提醒"]
```

---

## 三、全国 43 城 / 120 座高铁枢纽完整覆盖表

内置 [`references/china_stations.json`](skills/china-rail-trip-planner/references/china_stations.json) 与 [`references/major-hub-playbook.md`](skills/china-rail-trip-planner/references/major-hub-playbook.md)，覆盖**全国全部 4 个直辖市、全部大陆省会/首府、全部 5 个计划单列市、香港西九龙，以及所有长三角/珠三角高频多站城市**：

| 区域 | 覆盖城市（共 43 城） | 已收录核心高铁/动车站（共 120 站） |
| :--- | :--- | :--- |
| **华东（14 城）** | 上海、杭州、南京、苏州、无锡、常州、宁波、温州、合肥、济南、青岛、厦门、福州、南昌 | 上海虹桥/上海南/上海站/上海松江/上海西；杭州东/杭州西/杭州站/杭州南；南京南/南京站；苏州站/苏州北/苏州园区/苏州南/苏州新区/昆山南；无锡站/无锡东/无锡新区；常州站/常州北；宁波站/余姚北/奉化；温州南/温州北；合肥南/合肥站/合肥西；济南西/济南站/济南东；青岛站/青岛北/青岛西；厦门北/厦门站；福州站/福州南；南昌西/南昌站/南昌东 |
| **华北（5 城）** | 北京、天津、石家庄、太原、呼和浩特 | 北京南/北京西/北京朝阳/北京丰台/北京站/北京北/清河；天津站/天津西/天津南/滨海；石家庄站/石家庄东；太原南/太原站；呼和浩特东/呼和浩特站 |
| **华南与香港（9 城）** | 广州、深圳、东莞、佛山、珠海、香港、南宁、海口、三亚 | 广州南/广州东/广州白云/广州站/广州北/新塘；深圳北/福田/深圳站/深圳坪山/光明城；虎门/东莞南/东莞站；佛山西；珠海站；香港西九龙（含一地两检≥45分钟预警）；南宁东/南宁站；海口东/美兰；三亚站 |
| **华中（3 城）** | 武汉、长沙、郑州 | 武汉站/汉口站/武昌站/武汉东；长沙南/长沙站/长沙西；郑州东/郑州站/郑州航空港 |
| **西南（4 城）** | 成都、重庆、昆明、贵阳 | 成都东/成都南/成都西；重庆北/重庆西/沙坪坝/重庆东；昆明南/昆明站；贵阳北/贵阳东/贵阳站 |
| **西北（4 城）** | 西安、兰州、银川、乌鲁木齐 | 西安北/西安站；兰州西/兰州站；银川站；乌鲁木齐站 |
| **东北（4 城）** | 沈阳、大连、长春、哈尔滨 | 沈阳北/沈阳站/沈阳南；大连北/大连站；长春站/长春西；哈尔滨西/哈尔滨站/哈尔滨北 |

> 即使目的地不在上述 43 城内（如三四线地级市/县级站），本 Skill 依然可以无缝工作：自动走 12306 城市级查询 + 地图/联网核验！

---

## 四、真实实战效果示例

以一次真实场景为例：用户上传一张 **周五 18:00–21:00、地点为「上海市徐汇区华亭路72号」** 的活动邀请函，问 Agent：*“离上海哪个高铁站最近？从杭州西出发，帮我看看去程和回程买什么票。”*

1. **四维选站结论**：锁定 **上海南站**（距华亭路 72 号约 7–8 公里，**地铁 1 号线 5 站 12 分钟直达常熟路站**，且杭州西经沪苏湖高铁有大量直达车）；排除“距目的地略近但杭州西无直达车”的**上海站**，以及“远 16–18 公里且周五晚高峰延安高架极易堵车”的**上海虹桥站**（仅作备选）。
2. **去程筛选（杭州西 → 上海南）**：精选 **C3056**（宽裕）、**C3088**（最推荐，时间与票价均衡）、**C3634**、**G3068**（最紧凑，下车乘 1 号线约 17:45 抵达），附带各席别实时余票与票价。
3. **回程筛选（上海南 → 杭州西）**：
   - 脚本精准算出 **C3061（21:35 发）** 最晚需 `20:55` 离场，提示“21:00 散场再走极其极限，选此趟须提前至 20:45 离场”；
   - 强烈推荐 **C3059（22:24 发 → 23:35 到杭州西，二等座 ¥76，当日末班）**：完整待到散场还有约 44 分钟缓冲；
   - 自动发出**深夜落地提醒**：23:35 抵达杭州西站时杭州地铁已停运，需提前预约网约车。

---

## 五、你可以怎么问你的 Agent？（高频提问话术库）

安装好本 Skill 后，直接用自然语言提问即可：

1. **直接发一张活动海报 / 邀请函截图**  
   > “帮我看看图片里这个位置离哪个高铁站最近？最好地铁或打车都方便。我要从 **杭州西** 出发过去，帮我查一下去程和回程买什么票、几点走合适。”
2. **跨城开会 / 拜访客户当日往返**  
   > “这周五上午 **10:00** 在 **上海静安嘉里中心** 开会，下午 **16:30** 结束。我从 **南京南** 出发，想当日往返，帮我看看坐到哪个站最近、买哪两趟高铁、大概几点出门？”
3. **多站大城市纠结选站**  
   > “明天要去 **北京中关村软件园**，从 **天津 / 上海** 过去，坐到北京南站、北京西站还是清河站更省时间？帮我把地铁距离、打车和实时车票一起算清楚。”
4. **晚间演唱会 / 饭局，评估能否当天回还是住一晚**  
   > “周六晚上 **21:30** **南京奥体中心** 演唱会散场，我回 **杭州西** 还能赶上高铁吗？赶不上的话帮我看看回 **杭州东** 的晚班车，或者周日早上的头班高铁。”
5. **精确到“几点从家里/公司出门”**  
   > “我从 **杭州未来科技城** 打车去杭州西站大概要 **25 分钟**，明天下午 **15:00** 要到 **苏州工业园区金鸡湖** 见客户，帮我按‘稳妥’和‘极限’两套方案算出几点出门、买哪趟票。”
6. **去香港 / 厦门 / 昆明等特殊枢纽避坑**  
   > “明天要去 **厦门中山路**（或 **香港中环 / 广州珠江新城 / 武汉光谷**），帮我优先找离市区最近的高铁站，查一下从 **深圳 / 杭州** 过去的实时票，并告诉我预留多少进站/通关时间。”

---

## 六、安装与使用指南

### 方式 1：直接下载 `.skill` 打包文件
在 [Releases](https://github.com/xubocheng/china-rail-trip-planner/releases) 或仓库 [`dist/china-rail-trip-planner.skill`](dist/china-rail-trip-planner.skill) 下载标准 `.skill` 包导入或解压使用。

### 方式 2：克隆仓库并复制到本地 Skills 目录

```bash
git clone https://github.com/xubocheng/china-rail-trip-planner.git
```

将 `skills/china-rail-trip-planner` 复制到对应 Agent 的 Skills 目录：

| Agent 平台 | 全局 Skills 目录 |
| :--- | :--- |
| **Antigravity / 通用 `.agents`** | `~/.agents/skills/china-rail-trip-planner/` |
| **Claude Code** | `~/.claude/skills/china-rail-trip-planner/` |
| **Codex** | `~/.codex/skills/china-rail-trip-planner/` |
| **项目级 Skills（通用）** | `<你的项目>/.agents/skills/china-rail-trip-planner/` |

### 方式 3（可选增强）：配置高德地图 API Key 启用 Tier 1 街道级实测
如果你希望距离与地铁步行米数达到**高德地图街道级实测精度**，只需去高德开放平台申请一个免费 Web 服务 Key，设置环境变量即可（不配置也能零 Key 正常运行 Tier 2/3/4）：

```bash
# macOS / Linux
export AMAP_KEY="你的高德Web服务Key"

# Windows PowerShell
$env:AMAP_KEY="你的高德Web服务Key"
```

### 方式 4：命令行独立体验内置双脚本（零第三方依赖）

```bash
# 1) 查看全部 43 城 120 站列表
python skills/china-rail-trip-planner/scripts/geo_distance.py --list-cities

# 2) 按坐标或地址测算目标位置到全城所有高铁站的距离排序（支持自动调用 AMAP_KEY 或无 Key OSM 兜底）
python skills/china-rail-trip-planner/scripts/geo_distance.py \
  --city 上海 --address "上海市徐汇区华亭路72号" --lat 31.2127 --lon 121.4519

# 3) 确定性时间预算反推 + 检验回程某趟车是否需提前离场
python skills/china-rail-trip-planner/scripts/time_budget.py \
  --event-start 18:00 --event-end 21:00 --last-mile-min 20 \
  --station-size medium --mode metro --day-of-week fri \
  --rail-duration-min 79 --home-to-origin-min 30 --check-return-train 21:35
```

---

## 七、仓库结构说明

```text
china-rail-trip-planner/
├── README.md                                  # 项目详尽介绍、测距原理解读、43城总表与话术库
├── LICENSE                                    # MIT 开源协议
├── dist/
│   └── china-rail-trip-planner.skill          # 经官方脚本校验通过的可分发 .skill 包
└── skills/
    └── china-rail-trip-planner/               # 纯净的 Agent Skill 目录（可直接安装）
        ├── SKILL.md                           # 5 步核心工作流与触发规则
        ├── scripts/
        │   ├── geo_distance.py                # 4 级地理测距与最近地铁/高铁站排序脚本
        │   └── time_budget.py                 # 确定性时间预算与离场时刻反推脚本
        └── references/
            ├── china_stations.json            # 全国 43 城 120 座高铁站结构化坐标与属性库
            ├── distance-verification-guide.md # 4 级距离核验规范与来源标注指南
            ├── major-hub-playbook.md          # 全国 43 城高铁枢纽选站与避坑手册
            ├── 12306-query-guide.md           # 12306 无登录实查策略、过滤规则与兜底规范
            └── output-template.md             # 标准化决策输出模板
```

---

## 八、前置能力要求与合规声明

- **Agent 能力要求**：要完成 12306 实时余票查询，Agent 需具备浏览器自动化能力（如 Antigravity Browser Subagent、Playwright MCP、Chrome DevTools 等）与联网能力；仅具备本地命令能力的 Agent 仍可运行双脚本完成 43 城选站排序与时间预算计算。
- **合规与安全边界**：
  - 仅访问 12306 官方公开余票查询页，不索取、不存储、不输入任何账号密码；
  - 严格禁止绕过或破解任何验证码（CAPTCHA）及反爬校验；
  - 高铁余票与票价实时动态变化，输出结果仅供决策参考，最终请以铁路 12306 官方 App 为准。

---

## 九、开源协议

本项目基于 [MIT License](LICENSE) 开源，欢迎提交 Issue / PR 补充更多城市高铁新线与实用场景！
