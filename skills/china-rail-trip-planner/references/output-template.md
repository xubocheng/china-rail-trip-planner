# Standard Trip Plan Output Template

Use this structure for the final response. Omit the return section for one-way trips. Keep tables concise (3-5 curated options per direction, never dump 30 raw rows).

```markdown
### 一、行程信息与最优高铁站结论

- **活动 / 行程**：<Event Name or Purpose>，**<YYYY年MM月DD日（周X）HH:MM–HH:MM>**
- **目的地**：<Exact Address>（近地铁 <Line/Station>，步行约 <N> 分钟）
- **最优车站结论**：**推荐【<Best Station>】**（理由：距离近 + 地铁直达/打车快 + <Origin> 有直达高铁）

| 火车站 | 距目的地 | 地铁方案 | 打车耗时 | <Origin> 直达情况 |
| :--- | :--- | :--- | :--- | :--- |
| **<Station A>（最推荐）** | 约 X 公里 | **X号线直达**（约 X 分钟） | 约 X 分钟 | **有直达**，车程约 X 时 X 分 |
| <Station B> | 约 X 公里 | ... | ... | 无直达 / 班次少 |
| <Station C>（备选） | 约 X 公里 | 需换乘（约 X 分钟） | 约 X 分钟（高峰易堵） | 直达车次多 |

> **市内接驳提示**：<Specific exit, metro direction, and peak-hour metro-vs-taxi advice>
> **距离核验方式**：<高德 API 实测路径规划 / 网页地图实测步行与地铁路线 / 地理坐标测距（绕行系数校准）+ 联网多源核验>

---

### 二、<Date> 实时车次与余票（12306查询结果）

#### 1. 去程：<Origin> → <Best Station>（<Arrival Target>）

| 车次 | 站点 | 发车–到达 | 历时 | 商务/特等座 | 一等座 | 二等座 | 建议 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **<Train 1>** | ... | HH:MM–HH:MM | X时X分 | ... | ... | **有 (¥XX)** | 宽裕方案 |
| **<Train 2>** | ... | HH:MM–HH:MM | X时X分 | ... | ... | **有 (¥XX)** | **最推荐**：时间均衡 |
| **<Train 3>** | ... | HH:MM–HH:MM | X时X分 | ... | ... | **有 (¥XX)** | 紧凑卡点方案 |

*(如有备选车站，补充 1-2 趟核心备选车次)*

#### 2. 回程：<Best Station> → <Origin>（<Return Target>）

| 车次 | 站点 | 发车–到达 | 历时 | 商务座 | 一等座 | 二等座 | 建议 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **<Train R1>** | ... | HH:MM–HH:MM | X时X分 | ... | ... | **有 (¥XX)** | 需提前至 HH:MM 离场 |
| **<Train R2>** | ... | HH:MM–HH:MM | X时X分 | ... | ... | **有 (¥XX)** | **最推荐（末班）**：散场从容赶车 |

*(若当晚无合适末班车，自动展示：备选同城车站晚班车 或 次日早班车)*

---

### 三、最省心组合与出发时间

- **几点出门 / 去程推荐**：建议乘坐 **<Best Outbound Train>**（<Origin> HH:MM 发 → <Best Station> HH:MM 到）；若从出发地到 <Origin> 约 X 分钟，建议 **HH:MM 前出门**。
- **回程推荐**：建议乘坐 **<Best Return Train>**（<Best Station> HH:MM 发 → <Origin> HH:MM 到）。
- **实用提醒**：
  1. <Rush-hour transit reminder>
  2. <Late-night return arrival ride-hailing reminder if arrival >= 22:45>
  3. 12306 余票实时变动，建议尽早在官方 App 锁定车票。
```
