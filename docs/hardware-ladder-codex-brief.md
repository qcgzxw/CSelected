# 硬件天梯项目开发简报（给 Codex）

## 目标
构建一个“硬件天梯 + 内容引流 + 京粉返利”的系统，第一阶段只做**路由器 Web 版**。

核心目标：
- 帮助用户快速选购路由器
- 支持榜单、筛选、详情页、对比页
- 预留后续小红书内容生产链路
- 支持京粉返利链接展示

---

## 第一阶段必须完成的范围
- Web 站点骨架
- 路由器统一数据 schema
- 首页
- 路由器总榜页
- CPU 天梯页
- 信号天梯页
- 型号详情页
- 对比页
- 筛选能力：Wi‑Fi 代际 / 品牌 / CPU / 是否可刷机
- 京粉返利链接字段接入

---

## 第一阶段明确不做
- 不做后台管理系统（但可以保留极轻量内部管理能力）
- 不做用户系统、评论系统
- 不做小程序
- 不做充电宝/充电头
- 不做复杂自动发布流程
- 不做全自动爬虫平台

---

## 推荐技术路线
### 后端
- Python
- Flask
- Flask-SQLAlchemy
- Flask-Migrate
- Flask-Admin
- SQLite（第一阶段）

### 前端
- Next.js
- TypeScript
- Tailwind CSS

### 架构方式
- 前后端分离
- Flask 提供 API
- Next.js 消费 API
- SQLite 存数据
- Flask-Admin 仅作为内部维护工具

---

## 参考产品
参考：<https://mao.fan/select>

要借鉴的点：
- 强筛选导向
- 价格 / 品牌 / CPU / Wi‑Fi / 接口 / 可刷机等维度清晰

要增强的点：
- 不只是筛选器，还要有结论性内容
- 每个型号要有推荐理由、优缺点、适合谁、不适合谁
- 要有返利入口

---

## 信息架构（IA）
- `/` 首页
- `/routers` 路由器总榜
- `/routers/cpu` CPU 天梯
- `/routers/signal` 信号天梯
- `/routers/[slug]` 型号详情页
- `/compare?slugs=a,b,c` 对比页

---

## 后端 API 设计（v1）
- `GET /api/routers`
- `GET /api/rankings/general`
- `GET /api/rankings/cpu`
- `GET /api/rankings/signal`
- `GET /api/routers/<slug>`
- `GET /api/compare?slugs=a,b,c`
- `GET /api/meta/filters`

`/api/routers` 至少支持以下筛选参数：
- `brand`
- `wifi_generation`
- `flashable`
- `cpu_model`
- `min_price`
- `max_price`
- `sort`

---

## Router Schema（v1）
```ts
type Router = {
  id: string
  slug: string
  brand: string
  model: string
  series?: string

  priceCny?: number
  priceRange?: string

  cpuModel?: string
  cpuVendor?: string
  cpuArch?: string
  cpuCores?: number
  cpuFreqGHz?: number
  cpuScore?: number

  ramMb?: number
  flashMb?: number

  wifiGeneration?: 'WiFi5' | 'WiFi6' | 'WiFi6E' | 'WiFi7'
  bands?: string[]
  mimo24?: string
  mimo5?: string
  mimo6?: string
  maxRate24?: number
  maxRate5?: number
  maxRate6?: number
  antennaCount?: number
  signalScore?: number

  wanPorts?: number
  lanPorts?: number
  port25g?: number
  port10g?: number
  usbPorts?: number
  mesh?: boolean

  recommendedArea?: string
  recommendedDevices?: number
  scenes?: string[]

  flashable?: 'yes' | 'no' | 'unknown'
  flashNote?: string

  pros: string[]
  cons: string[]
  fitFor?: string[]
  notFitFor?: string[]
  recommendation?: string
  riskNotes?: string[]

  jdUrl?: string
  affiliateUrl?: string

  sources?: {
    official?: string[]
    jd?: string[]
    forums?: string[]
    reviews?: string[]
  }
}
```

### 最小必填集合（v1）
- `id`
- `slug`
- `brand`
- `model`
- `pros`
- `cons`

### 如果要进入榜单推荐，建议至少再补齐
- `priceCny`
- `wifiGeneration`
- `flashable`
- `recommendation`

---

## 数据库设计（v1）
建议至少包含以下表：

### 1. routers
主表，存核心字段：
- slug, brand, model, series
- price_cny, price_range
- cpu_model, cpu_vendor, cpu_arch, cpu_cores, cpu_freq_ghz, cpu_score
- ram_mb, flash_mb
- wifi_generation, bands, antenna_count, signal_score
- wan_ports, lan_ports, port_25g_count, port_10g_count, usb_ports
- mesh, flashable, recommended_area, recommended_devices
- recommendation, jd_url, affiliate_url

### 2. router_tags
用于表达标签：
- 大户型
- 可刷机
- 高性价比
- NAS
- WiFi7
- 家用 / 玩家 / 办公等

### 3. router_pros_cons
结构化存储优缺点：
- router_id
- type (`pro` / `con`)
- content
- order_index

### 4. router_sources
来源链接：
- router_id
- source_type (`official` / `jd` / `forum` / `review`)
- title
- url
- note

---

## 榜单逻辑要求
### 总榜
- 可以先用规则分或手工推荐顺序
- 但排序逻辑必须可解释

### CPU 天梯
- 以 `cpuScore` 为主要排序依据

### 信号天梯
- 以 `signalScore` 为主要排序依据

### 筛选要求
至少支持：
- Wi‑Fi 代际
- 品牌
- CPU
- 是否可刷机

---

## 页面要求
### 首页
- 一句话定位
- 快捷筛选入口（价格 / WiFi7 / 可刷机 / 多 2.5G 等）
- 热门榜单入口
- 推荐型号卡片

### 列表页 / 榜单页
- 不只是参数堆叠
- 每张卡片需要一句结论性推荐语

### 详情页
必须包含：
- 基础参数
- 优点 / 缺点
- 适合谁 / 不适合谁
- 是否可刷机
- 购买建议
- 京粉返利入口
- 来源链接

### 对比页
- 支持 2~3 个型号并排对比
- 重点展示 CPU / Wi‑Fi / 端口 / 可刷机 / 价格 / 购买建议
- 需要有结论，不只是表格

---

## 刷机信息设计（v1）
第一阶段只区分：
- `yes`
- `no`
- `unknown`

并增加：
- `flashNote`

例如：
- 已有 OpenWrt 社区方案
- 待确认
- 闭源限制较多

不要第一阶段就做复杂固件兼容矩阵。

---

## 数据来源优先级
1. 官方详情页 / 官方规格页：标准参数
2. 京东商品页：价格、购买入口、返利链接
3. 论坛 / 社区 / 评测：风评、刷机能力、购买建议

第一阶段重点是结构可用，不要求一开始就做自动采集系统。

---

## 首批型号池建议
### 高优先品牌
- 小米
- 华硕
- 中兴
- TP-Link / 普联

### 第二梯队
- 锐捷 / 睿易
- 华为

### 建议录入顺序
1. 小米 2~3 个代表型号（入门 + 中端 + WiFi7）
2. 中兴 2~3 个代表型号（性价比 / 热议款）
3. 华硕 1~2 个代表型号（高端 / 品牌差异）
4. TP-Link / 普联 2~3 个型号（大众盘）
5. 锐捷 / 睿易、华为各 1~2 个型号（补多样性）

### 首批目标数量
- 建议先录入 20~30 个代表型号

---

## 与后续内容系统的衔接
后续会有独立的小红书内容生产链路：
- Claude Code / OpenClaw skills 生成文案
- Python 模板生成图片
- Google Sheet 做内容队列
- 再从 Sheet 读取待发布内容

本阶段不要求实现这部分，但 schema 和数据结构必须能支撑未来内容生成。

---

## 推荐开发顺序
### Phase 1：后端骨架
- Flask 项目初始化
- SQLite + SQLAlchemy
- Router model
- Migrate
- Flask-Admin 基础可用

### Phase 2：API
- 路由器列表
- 榜单接口
- 详情接口
- 对比接口
- 筛选元数据接口

### Phase 3：前端
- 首页
- 总榜
- CPU 天梯
- 信号天梯
- 详情页
- 对比页

### Phase 4：样例数据
- 首批 20~30 个型号
- 保证可支撑筛选、榜单、对比展示

### Phase 5：文档和交付
- README
- 数据维护说明
- 后续内容系统接口预留说明

---

## 对 Codex 的明确要求
1. 优先做清晰、可扩展、易维护的架构，不要过度工程化
2. 先把后端和页面跑通，再考虑复杂自动化
3. 排行和推荐逻辑必须可解释
4. 保证后续能扩展内容系统，但不要把内容系统混进第一阶段强交付
5. 如果技术栈需要调整，必须明确说明为什么调整、影响什么

---

## 期望交付物
- 可运行的前后端项目
- 明确的 Router schema
- 首批样例数据
- 首页 / 榜单 / 详情 / 对比页
- README / 运行说明 / 数据维护说明

---

## 备注
如果需要进一步降低实现不确定性，可以再补一份：
- 字段级数据库建模说明
- API 返回结构样例
- 首批型号的更具体名单
```
