# 🚄 China Rail Trip Planner (`china-rail-trip-planner`)

> **面向 AI Agent 的中国高铁全链路选站、时间反推与 12306 实时查票开源 Skill**  
> An open-source Agent Skill for end-to-end China High-Speed Rail (HSR) station selection, deterministic time-budget calculation, and live 12306 ticket planning — from either natural-language queries or event invitation posters/screenshots.

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Agent Skill](https://img.shields.io/badge/Format-Agent%20Skill%20(.skill)-blue.svg)](dist/china-rail-trip-planner.skill)
[![Python](https://img.shields.io/badge/Script-Python%203%20Stdlib%20Only-yellow.svg)](skills/china-rail-trip-planner/scripts/time_budget.py)

---

## 一、这个 Skill 是用来做什么的？

当你跨城参加**晚宴、会议、面试、演唱会、拜访客户或短途出差**时，真正困扰你的往往不是“有没有高铁”，而是下面这四个连环问题：

1. **离目的地最近、最方便的是哪个高铁站？**  
   大城市动辄 3–5 个火车站（例如上海有上海南、上海虹桥、上海站、上海松江；北京有北京南、北京西、北京朝阳、北京丰台、清河）。只看直线距离经常踩坑——**最近的不一定有直达车，班次最多的可能离市区最远且晚高峰堵死**。
2. **我应该买什么车次、什么时间段的票？**  
   直接联网检索 12306 官方公开余票页，给出**真实车次、发到时刻、历时、各席别实时余票与票价**，并按“宽裕 / 均衡推荐 / 极限卡点”帮你筛好，而不是给你一堆过时的时刻表截图或几十条原始列表。
3. **我到底应该几点出门？活动时几点必须离场？**  
   内置确定性时间预算计算脚本（`scripts/time_budget.py`），自动扣减**大/中型枢纽出站步行、安检进站缓冲、地铁/打车接驳时长、工作日/周五晚高峰拥堵溢价**，反推出精确到分钟的到达窗口与出门时间。
4. **回程赶得上末班车吗？落地太晚怎么办？**  
   自动核验活动结束后的同日返程车次：明确标注哪趟车必须“提前几分钟离场”、哪趟车能“从容待到散场”；若当晚无合适末班车，自动触发**同城备选车站**与**次日早班车**双兜底，并在落地晚于 `22:45` 时提醒地铁停运风险、建议提前约车。

**支持两种输入方式**：
- 📷 **直接丢一张图片**：活动海报、邀请函、会议日程截图、订座确认单（Agent 自动识别日期、起止时间与详细地址）。
- 💬 **直接一句话提问**：“我明晚要去 XX 地址参加活动，从 XX 站出发，离哪个高铁站最近？买什么票？几点走？回程也帮我看看。”

---

## 二、设计原理解读：为什么普通对话容易翻车，而这个 Skill 很稳？

很多用户直接问通用大模型“从杭州西去上海徐汇华亭路坐哪个站买什么票”，常常会遇到四个典型痛点。这个 Skill 的核心设计，就是把这些隐性踩坑点全部结构化、工程化：

### 1. 破除“直线距离幻觉”与“过时路网认知”
- **常见翻车**：大模型看到“徐汇区华亭路72号”，可能凭地图距离推荐“上海站”（直线约 6–7 km），却不知道**杭州西站根本没有直达上海站的列车**；或者凭旧记忆以为杭州西去上海只能到上海虹桥站，忽略了**沪苏湖高铁开通后，杭州西直达上海南站只需 1 小时 10 分左右，且地铁 1 号线 5 站直达常熟路站**。
- **Skill 解法**：强制执行**四维选站评估**（直线距离 + 地铁直达/换乘 + 高峰打车风险 + 始发站真实直达覆盖），并内置 [major-hub-playbook.md](skills/china-rail-trip-planner/references/major-hub-playbook.md) 覆盖上海、杭州、北京、广深、南京、苏州、成都、武汉、西安十大枢纽的新线与换乘经验。

### 2. “城市级一网打尽 + 精准过滤”的 12306 实查策略
- **常见翻车**：只查“杭州西 → 上海虹桥”，结果彻底漏掉了更近、更快、更便宜的“杭州西 → 上海南”车次；或者直接用搜索引擎搜二手时刻表，查出早已停运的车次和错误的余票。
- **Skill 解法**：[12306-query-guide.md](skills/china-rail-trip-planner/references/12306-query-guide.md) 规定了**无登录查询官方 12306 公开余票页**的标准动作——出发/到达采用“具体站 ↔ 城市级”策略（如 `杭州西 → 上海`、`上海 → 杭州西`），在页面内精准勾选始发/终到站过滤，一次性看全所有可达车站的实时车次、余票状态（`有 / 具体张数 / 候补 / 无`）与票价，并严守合规边界（绝不索取账号密码，绝不绕过验证码）。

### 3. 把“时间算术”从 LLM 幻觉中剥离，交给确定性脚本
- **常见翻车**：大模型口算“21:00 结束活动，能不能赶上 21:35 的高铁”时，经常忘记把“20 分钟地铁 + 20 分钟进站安检与提前停检”加在一起，误以为赶得上，导致用户误车。
- **Skill 解法**：提供零依赖 Python 脚本 [time_budget.py](skills/china-rail-trip-planner/scripts/time_budget.py)，区分大型枢纽（如虹桥/北京南/广州南：出站 18 min、进站 28 min）与中型枢纽（如上海南/杭州西/福田：出站 12 min、进站 20 min），结合星期几与出行方式（地铁/打车）自动识别早晚高峰与周五晚高峰拥堵，精准输出：
  - 去程：`宽裕到站 / 紧凑到站 / 极限截止到站` 与 `建议出门时间`
  - 回程：`是否能待到活动结束`、`最晚离场时刻`、`需要提前离场几分钟`、`深夜落地无地铁预警`

### 4. 渐进式上下文设计（Progressive Disclosure）
遵循 Agent Skills 开源规范：
- `SKILL.md` 保持极简高信噪比（仅 5 步核心工作流，不占上下文窗口）；
- 只有在涉及多站枢纽、12306 查询细节、报告排版时，Agent 才按需加载 `references/` 下的对应文档；
- 时间计算直接命令行调用 `scripts/time_budget.py`，既省 Token 又零误差。

```mermaid
flowchart LR
    A["输入解析<br/>文字提问 / 活动海报截图"] --> B["四维选站评估<br/>距离 + 地铁 + 高峰路况 + 枢纽手册"]
    B --> C["确定性时间预算<br/>scripts/time_budget.py"]
    C --> D["12306 公开页实查<br/>城市级检索 + 实时余票/票价 + 兜底检查"]
    D --> E["结构化决策输出<br/>选站对比 + 去/回程分级表 + 最佳组合 + 避坑提醒"]
```

---

## 三、真实实战效果示例

以一次真实场景为例：用户上传一张 **周五 18:00–21:00、地点为「上海市徐汇区华亭路72号」** 的活动邀请函，问 Agent：*“离上海哪个高铁站最近？从杭州西出发，帮我看看去程和回程买什么票。”*

Agent 启用本 Skill 后，会自动产出如下决策闭环：

1. **选站结论**：锁定 **上海南站**（距华亭路 72 号仅 7–8 公里，**地铁 1 号线直达常熟路站 5 站 12 分钟**，且杭州西经沪苏湖高铁有大量直达车）；明确排除“距离虽近但杭州西无直达车”的**上海站**，以及“远 16–18 公里且周五晚高峰延安高架极易堵车”的**上海虹桥站**（仅作备选）。
2. **去程筛选（杭州西 → 上海南）**：自动剔除过早、过晚或绕路车次，精选出 **C3056**（宽裕）、**C3088**（最推荐，时间与票价均衡）、**C3634**、**G3068**（最紧凑，下车坐 1 号线卡点 17:45 到会场），附带各席别实时余票与票价。
3. **回程筛选（上海南 → 杭州西）**：
   - 精准预警 **C3061（21:35 发）**：脚本算出最晚需 `20:55` 前离场，21:00 散场再走极其极限，提示“若选此趟须提前至 20:45 离场”；
   - 强烈推荐 **C3059（22:24 发 → 23:35 到杭州西，二等座 ¥76，当日末班）**：完整参加完晚宴还能多出约 44 分钟从容赶车；
   - 自动追加**深夜落地提醒**：23:35 抵达杭州西站时杭州地铁已停运，建议提前预约网约车。

---

## 四、你可以怎么问你的 Agent？（高频提问话术库）

安装好本 Skill 后，你可以直接用最自然的大白话问你的 AI Agent：

### 场景 1：直接发一张活动海报 / 邀请函截图
> “帮我看看图片里这个位置离哪个高铁站最近？最好地铁或打车都方便。我要从 **杭州西** 出发过去，帮我查一下去程和回程买什么票、几点走合适。”

### 场景 2：跨城开会 / 拜访客户当日往返
> “这周五上午 **10:00** 在 **上海静安嘉里中心** 开会，下午 **16:30** 结束。我从 **南京南** 出发，想当日往返，帮我看看坐到哪个站最近、买哪两趟高铁、大概几点出门？”

### 场景 3：多站大城市纠结选站
> “明天要去 **北京中关村软件园**，从 **天津**（或 **上海**）过去，坐到北京南站、北京西站还是清河站更省时间？帮我把地铁、打车和实时车票一起算清楚。”

### 场景 4：晚间演唱会 / 饭局，评估能否当天回还是住一晚
> “周六晚上 **21:30** **南京奥体中心** 演唱会散场，我回 **杭州西** 还能赶上高铁吗？如果赶不上，帮我看看回 **杭州东** 的晚班车，或者周日早上的头班高铁。”

### 场景 5：精确到“几点从家里/公司出门”
> “我从 **杭州未来科技城** 打车去杭州西站大概要 **25 分钟**，明天下午 **15:00** 要到 **苏州工业园区金鸡湖** 见客户，帮我按‘稳妥’和‘极限’两套方案算出几点出门、买哪趟票。”

### 场景 6：带大行李 / 怕堵车 / 特定席别偏好
> “带大件行李去 **广州珠江新城**，从 **深圳** 出发，优先不用换乘地铁且出站方便的高铁站（福田/深圳北 → 广州东/广州南哪个好？），只要一等座或二等座有票的车次，帮我查一下明天下午的。”

---

## 五、安装与使用指南

本仓库同时提供**标准 Skill 目录**与**一键分发包（`.skill`）**，兼容 Antigravity、Claude Code、Codex、Cursor、OpenClaw 等支持 Agent Skills 标准的工具。

### 方式 1：直接下载 `.skill` 打包文件
直接下载仓库中的 [`dist/china-rail-trip-planner.skill`](dist/china-rail-trip-planner.skill)（标准 `.skill` 压缩包，可直接导入支持 `.skill` 导入的 Agent 客户端，或解压到你的 Skills 目录）。

### 方式 2：克隆仓库并复制到本地 Skills 目录

```bash
git clone https://github.com/xubocheng/china-rail-trip-planner.git
```

将 `skills/china-rail-trip-planner` 目录复制到你对应 Agent 的全局 Skills 目录：

| Agent 平台 | 常见全局 Skills 目录 |
| :--- | :--- |
| **Antigravity / 通用 `.agents`** | `~/.agents/skills/china-rail-trip-planner/` |
| **Claude Code** | `~/.claude/skills/china-rail-trip-planner/` |
| **Codex** | `~/.codex/skills/china-rail-trip-planner/` |
| **项目级 Skills（通用）** | `<你的项目>/.agents/skills/china-rail-trip-planner/` |

### 方式 3：直接运行内置时间预算脚本（开发者/CLI 独立体验）

即使不通过 Agent，你也可以用 Python 3 直接体验时间反推计算器（零第三方依赖）：

```bash
python skills/china-rail-trip-planner/scripts/time_budget.py \
  --event-start 18:00 \
  --event-end 21:00 \
  --last-mile-min 20 \
  --station-size medium \
  --mode metro \
  --day-of-week fri \
  --rail-duration-min 79 \
  --home-to-origin-min 30 \
  --check-return-train 21:35
```

示例输出（节选）：
```json
{
  "outbound": {
    "comfortable_station_arrival_by": "16:53",
    "tight_station_arrival_by": "17:13",
    "hard_cutoff_station_arrival_by": "17:23",
    "recommended_origin_departure": {
      "comfortable_by": "15:34",
      "tight_by": "15:54"
    },
    "leave_origin_address_by": {
      "comfortable": "14:44",
      "tight": "15:04"
    }
  },
  "return": {
    "tight_return_departure_after": "21:40",
    "comfortable_return_departure_after": "22:00",
    "checked_return_train": {
      "train_departure": "21:35",
      "latest_leave_venue_time": "20:55",
      "can_stay_until_event_end": false,
      "early_leave_minutes_required": 5,
      "note": "Must leave venue ~5 min early (by 20:55).",
      "estimated_origin_station_arrival": "22:54"
    }
  },
  "warnings": [
    "Friday evening rush hour (17:00-19:30): severe road congestion expected; strongly prefer metro.",
    "Late-night return arrival (22:54): origin-city metro lines are likely closed; plan ride-hailing or taxi in advance."
  ]
}
```

---

## 六、仓库结构说明

```text
china-rail-trip-planner/
├── README.md                                  # 项目中文详尽介绍、原理解读与提问指南
├── LICENSE                                    # MIT 开源协议
├── dist/
│   └── china-rail-trip-planner.skill          # 经官方脚本校验通过的可分发 .skill 包
└── skills/
    └── china-rail-trip-planner/               # 纯净的 Agent Skill 目录（可直接安装）
        ├── SKILL.md                           # 5 步核心工作流与触发规则（遵循渐进式加载）
        ├── scripts/
        │   └── time_budget.py                 # 确定性时间预算计算脚本（Python 标准库）
        └── references/
            ├── 12306-query-guide.md           # 12306 无登录实查策略、过滤规则与兜底规范
            ├── major-hub-playbook.md          # 中国十大高铁多站枢纽与新线接驳手册
            └── output-template.md             # 标准化决策输出模板
```

---

## 七、前置能力要求与合规声明

- **Agent 能力要求**：要实现 12306 实时余票查询，你的 Agent 需要具备**内置浏览器自动化能力**（如 Antigravity Browser Subagent、Playwright MCP、Chrome DevTools 等）与联网检索能力；若你的 Agent 仅支持读取图文，本 Skill 仍可完成选站评估与时间预算计算。
- **合规与安全边界**：
  - 本 Skill 仅指导访问中国铁路 12306 官方**公开余票查询页**，不收集、不存储、不输入任何用户账号与密码；
  - 严格禁止绕过或破解任何验证码（CAPTCHA）及反爬校验，如遇站点验证或访问受限将直接停止并告知用户；
  - 高铁余票与票价实时动态变化，本 Skill 输出仅供行程决策参考，最终请以铁路 12306 官方 App / 官网购票页面为准。

---

## 八、贡献与开源协议

欢迎提交 Issue 或 Pull Request！特别是欢迎补充：
- 更多城市的多高铁站枢纽经验（`references/major-hub-playbook.md`），例如新开通高铁线路与新站接驳信息；
- 更多高频出行场景模板（如机场+高铁联运、多日多城串联出差）。

本项目基于 [MIT License](LICENSE) 开源，可自由使用、修改与分发。
