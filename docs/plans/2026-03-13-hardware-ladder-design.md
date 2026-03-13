# 硬件天梯项目设计文档

## 项目概述

构建一个"硬件天梯 + 内容引流 + 京粉返利"的系统，第一阶段聚焦路由器Web版技术原型。

**核心目标：**
- 帮助用户快速选购路由器
- 支持榜单、筛选、详情页、对比页
- 预留后续小红书内容生产链路
- 支持京粉返利链接展示

**开发模式：** 技术原型（内部验证）
**时间框架：** 1-2周完整Phase 1交付
**团队偏好：** Vue 3 + Vite（前端）、Flask（后端固定）
**开发策略：** Contract-First并行开发（使用sub-agents）

---

## 1. 项目架构

### 1.1 技术栈

**后端：Flask API**
- Flask + Flask-SQLAlchemy + Flask-Migrate
- Flask-Admin（内部数据管理）
- SQLite数据库（单文件：routers.db）
- RESTful API设计
- CORS支持

**前端：Vue 3应用**
- Vite构建工具
- Vue Router（客户端路由）
- Pinia（状态管理）
- Tailwind CSS（样式）
- 单页应用，消费Flask API

### 1.2 系统架构

```
[SQLite] ↔ [SQLAlchemy] ↔ [Flask API] ↔ [Vue 3 Frontend]
                              ↓
                        [Flask-Admin UI]
```

### 1.3 开发环境

- 后端：`localhost:5000`（Flask dev server）
- 前端：`localhost:5173`（Vite dev server + proxy）
- 无需Docker（本地Python + Node环境）

### 1.4 开发策略

**Contract-First并行开发：**
1. Week 1, Day 1-2：设计完整OpenAPI规范 + mock服务器
2. Week 1, Day 3-5：
   - Agent A：后端实现（按规范）
   - Agent B：前端实现（连接mock API）
3. Week 2：集成、调试、数据填充

---

## 2. API设计

### 2.1 OpenAPI规范结构

**统一响应格式：**
```json
{
  "data": <响应数据>,
  "meta": {
    "total": 100,
    "page": 1,
    "per_page": 20
  }
}
```

**错误格式：**
```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "用户友好的错误描述"
  }
}
```

### 2.2 核心端点

| 端点 | 方法 | 说明 | 查询参数 |
|------|------|------|----------|
| `/api/routers` | GET | 路由器列表（支持筛选） | brand, wifi_generation, flashable, cpu_model, min_price, max_price, sort, page, per_page |
| `/api/routers/<slug>` | GET | 路由器详情 | - |
| `/api/rankings/general` | GET | 总榜排名 | limit |
| `/api/rankings/cpu` | GET | CPU天梯 | limit |
| `/api/rankings/signal` | GET | 信号天梯 | limit |
| `/api/compare` | GET | 路由器对比 | slugs（逗号分隔，最多3个） |
| `/api/meta/filters` | GET | 筛选元数据 | - |

**关键设计决策：**
- 所有API响应都包含`commerce`字段（商品链接）
- 优先返回返利链接（affiliate_url），fallback到普通链接（jd_url）
- 分页使用page/per_page参数

### 2.3 Commerce字段规范

```json
{
  "commerce": {
    "jd_url": "https://item.jd.com/123456.html",
    "affiliate_url": "https://union.jd.com/...",
    "price_range": "500-600元"
  }
}
```

**前端使用策略：**
- 优先使用`affiliate_url`（返利链接）
- Fallback到`jd_url`（普通链接）
- 空值保护：返回空对象`{}`而非`null`

---

## 3. 数据库设计

### 3.1 核心设计理念

**字段分类策略：**
- **必需字段**：每个路由器都有（id, slug, brand, model）
- **索引字段**：用于筛选和排序（price_cny, wifi_generation, flashable, cpu_model, cpu_score, signal_score）
- **扩展字段**：JSON存储，方便随时调整结构（specs, features, content, commerce, sources）

**优势：**
- 新增字段无需数据库迁移
- 查询字段保持独立，性能不受影响
- 快速迭代原型

### 3.2 表结构

**routers主表：**

| 字段 | 类型 | 说明 | 索引 |
|------|------|------|------|
| id | String(64) | 唯一标识（brand-model-hash） | PK |
| slug | String(128) | URL友好标识 | UNIQUE |
| brand | String(64) | 品牌 | YES |
| model | String(128) | 型号 | - |
| price_cny | Integer | 京东价格（元） | YES |
| wifi_generation | String(16) | WiFi代际 | YES |
| cpu_model | String(64) | CPU型号 | YES |
| flashable | String(16) | 是否可刷机（yes/no/unknown） | YES |
| cpu_score | Integer | CPU评分（0-100） | YES |
| signal_score | Integer | 信号评分（0-100） | YES |
| specs | JSON | 规格参数 | - |
| features | JSON | 功能特性 | - |
| content | JSON | 内容推荐 | - |
| commerce | JSON | 电商信息 | - |
| sources | JSON | 来源链接 | - |
| series | String(64) | 产品系列 | - |
| created_at | DateTime | 创建时间 | - |
| updated_at | DateTime | 更新时间 | - |

### 3.3 JSON字段内容示例

**specs（规格参数）：**
```json
{
  "cpu": {
    "vendor": "MediaTek",
    "arch": "ARM",
    "cores": 4,
    "freq_ghz": 2.0
  },
  "ram_mb": 512,
  "flash_mb": 256,
  "wifi": {
    "bands": ["2.4GHz", "5GHz", "6GHz"],
    "mimo": {"2.4": "4x4", "5": "4x4", "6": "2x2"},
    "max_rate": {"2.4": 1148, "5": 4804, "6": 2402},
    "antenna_count": 8
  },
  "ports": {
    "wan": 1,
    "lan": 4,
    "port_25g": 1,
    "port_10g": 0,
    "usb": 0
  }
}
```

**features（功能特性）：**
```json
{
  "flashable": {
    "status": "yes",
    "note": "已有OpenWrt社区方案"
  },
  "mesh": true,
  "recommended_area": "120-150㎡",
  "recommended_devices": 50,
  "scenes": ["大户型", "NAS", "玩家"]
}
```

**content（内容推荐）：**
```json
{
  "pros": ["性能强劲", "可刷OpenWrt", "性价比高"],
  "cons": ["发热较大", "体积偏大"],
  "fit_for": ["极客用户", "NAS玩家", "大户型家庭"],
  "not_fit_for": ["追求极致静音的用户"],
  "recommendation": "中端全能选手，适合想要折腾的用户",
  "risk_notes": ["需要一定技术能力刷机"]
}
```

**commerce（电商）：**
```json
{
  "jd_url": "https://item.jd.com/123456.html",
  "affiliate_url": "https://union.jd.com/...",
  "price_range": "500-600元"
}
```

**sources（来源）：**
```json
{
  "official": ["https://www.mi.com/router/ax9000"],
  "jd": ["https://item.jd.com/123456.html"],
  "forums": ["https://www.right.com.cn/forum/..."],
  "reviews": ["https://post.smzdm.com/..."]
}
```

### 3.4 默认值策略

- `flashable`: 默认`'unknown'` - 避免误判
- `cpu_score` / `signal_score`: 默认`0` - 未评分不参与排名
- JSON字段：默认空字典`{}`
- `content`: 默认`{'pros': [], 'cons': []}` - 必填字段

---

## 4. 前端页面设计

### 4.1 页面模块规划

**1. 首页（Home）**
- Hero区域：网站定位、一句话介绍
- 快捷入口：总榜、CPU天梯、信号天梯卡片
- 推荐型号：6个精选路由器卡片
- 快速筛选：价格区间、WiFi7、可刷机快捷标签

**2. 路由器总榜页（RouterList）**
- 筛选面板：品牌、WiFi代际、刷机、CPU、价格区间
- 排序选项：价格、CPU分数、信号分数、综合推荐
- 路由器列表：卡片展示
  - 品牌 + 型号
  - 价格
  - WiFi代际标签
  - 关键参数（CPU、评分）
  - 一句推荐语
  - 查看详情 / 立即购买按钮
- 分页控制

**3. CPU天梯页（CPURanking）**
- 说明文字：排序逻辑解释
- 路由器列表：按cpu_score降序，显示分数进度条
- 快捷跳转：总榜、信号天梯

**4. 信号天梯页（SignalRanking）**
- 说明文字：排序逻辑解释
- 路由器列表：按signal_score降序，显示分数进度条
- 快捷跳转：总榜、CPU天梯

**5. 型号详情页（RouterDetail）**
- 基本信息：品牌、型号、系列、价格、购买按钮
- 核心卡片：
  - 优点（绿色背景）
  - 缺点（红色背景）
  - 适合谁 / 不适合谁（标签云）
- 推荐理由段落
- 详细参数表格：
  - CPU信息
  - WiFi信息
  - 端口配置
  - 刷机信息
- 购买建议
- 返利入口（醒目购买按钮）
- 参考来源

**6. 对比页（Compare）**
- 选择器：输入/选择2-3个型号
- 对比表格：并列展示
  - 基础信息
  - 性能参数
  - WiFi规格
  - 端口配置
  - 刷机支持
  - 购买链接
- 对比结论：
  - 性价比之王
  - 性能最强
  - 信号最佳
  - 综合推荐建议
- 快捷操作：跳转详情或直接购买

### 4.2 通用组件

1. **RouterCard** - 路由器卡片（列表页、首页、榜单页复用）
2. **FilterPanel** - 筛选面板（品牌、WiFi、刷机、价格）
3. **ScoreBar** - 评分进度条（CPU、信号分数可视化）
4. **ComparisonTable** - 对比表格（并列展示参数）
5. **BuyButton** - 购买按钮（返利链接优先）

### 4.3 状态管理

- **filter store**：管理筛选条件，同步到URL查询参数
- **router store**：缓存当前查看的路由器数据（可选优化）

### 4.4 数据获取策略

- 列表页：组件级fetch，带筛选参数
- 详情页：组件级fetch，slug参数
- 对比页：组件级fetch，slugs参数
- 首页推荐：组件级fetch，limit=6

### 4.5 交互设计

- 筛选实时响应（防抖300ms）
- 卡片hover效果
- 购买按钮醒目样式
- 加载状态loading
- 错误提示toast

**UI设计：** 使用design-taste-frontend skill进行设计和优化

---

## 5. 后端实现

### 5.1 项目结构

```
backend/
├── app/
│   ├── __init__.py          # Flask应用工厂
│   ├── config.py            # 配置
│   ├── models/
│   │   └── router.py        # SQLAlchemy模型
│   ├── api/
│   │   ├── routers.py       # 路由器端点
│   │   ├── rankings.py      # 榜单端点
│   │   ├── compare.py       # 对比端点
│   │   └── meta.py          # 元数据端点
│   ├── admin/
│   │   └── views.py         # Flask-Admin配置
│   └── utils/
│       └── filters.py       # 筛选逻辑
├── migrations/               # Flask-Migrate
├── seeds/
│   ├── routers_basic.json   # 基础数据
│   └── seed_db.py           # 填充脚本
├── tests/
├── requirements.txt
└── run.py
```

### 5.2 核心逻辑

**筛选逻辑：**
- 支持brand, wifi_generation, flashable, cpu_model筛选
- 价格区间：min_price, max_price
- 排序：price, cpu_score, signal_score

**榜单逻辑：**
- 总榜：性价比 + 功能完整性（cpu_score + signal_score + price）
- CPU天梯：cpu_score降序
- 信号天梯：signal_score降序

**对比逻辑：**
- 最多3个型号并列对比
- 自动生成结论：性价比、性能、信号对比

### 5.3 数据填充策略

**混合方式：**
1. **种子脚本**（seeds/routers_basic.json）：
   - 20-30个路由器基础数据
   - 必填字段：id, slug, brand, model, content.pros, content.cons
   - 推荐字段：price_cny, wifi_generation, flashable, cpu_score, signal_score

2. **Flask-Admin补充**：
   - 访问`http://localhost:5000/admin`
   - 手动完善细节（specs、features、commerce、sources）

---

## 6. 错误处理与验证

### 6.1 后端错误处理

**统一错误格式：**
```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "用户友好的错误描述"
  }
}
```

**错误码：**
- `NOT_FOUND` - 资源不存在（404）
- `INVALID_PARAMS` - 参数验证失败（400）
- `INTERNAL_ERROR` - 服务器内部错误（500）

### 6.2 验证策略

**后端：**
- Slug验证：只允许字母、数字、连字符
- 分页：page >= 1, per_page 1-100
- 对比：slugs最多3个
- 价格：min_price <= max_price
- 使用Marshmallow或Pydantic验证

**前端：**
- TypeScript类型检查
- 可选字段默认值处理
- 空状态友好提示

### 6.3 日志记录

**后端：**
- Flask logger记录API请求和错误
- 数据库操作异常记录

**前端：**
- 开发环境console输出API错误
- 生产环境可选错误追踪（Sentry）

---

## 7. 测试策略

### 7.1 后端测试

**单元测试：**
- 模型方法（to_dict序列化）
- 筛选逻辑
- 排序逻辑
- 对比结论生成

**API集成测试：**
- 所有端点正常响应
- 筛选参数组合
- 分页功能
- 错误情况（404、400、500）

**覆盖率目标：** >80%

### 7.2 前端测试

**组件测试：**
- RouterCard渲染
- FilterPanel交互
- ScoreBar显示

**页面集成测试：**
- 列表页数据加载和筛选
- 详情页数据展示
- 对比页功能

**覆盖率目标：** >70%

### 7.3 端到端测试（可选）

- 使用Playwright或Cypress
- 测试关键用户流程

---

## 8. 开发工作流

### 8.1 并行开发策略

**Phase 1：OpenAPI规范定义（2天）**

Agent A：
- 编写完整OpenAPI 3.0规范
- 定义所有端点schema
- 创建mock服务器
- 编写API文档

Agent B：
- 研究Vue 3 + Vite最佳实践
- 设计前端项目结构
- 准备Tailwind配置
- 创建通用组件骨架

**Phase 2：并行开发（3-5天）**

Agent A（后端）：
- Flask项目初始化
- 数据库模型实现
- Flask-Migrate迁移
- Flask-Admin配置
- 所有API端点实现
- 单元测试和API测试

Agent B（前端）：
- Vue 3项目初始化
- 路由配置
- API客户端（连接mock server）
- 页面组件实现
- 状态管理
- 使用design-taste-frontend skill优化UI
- 组件测试

**Phase 3：集成和调试（2-3天）**

Agent A + Agent B：
- 前端切换到真实API
- 端到端测试
- 修复集成问题
- 性能优化

### 8.2 数据填充

Agent C（或Agent A兼任）：
- 准备seeds/routers_basic.json
- 编写seed_db.py脚本
- 填充20-30个路由器
- 通过Flask-Admin补充细节

### 8.3 协作机制

**共享文档：**
- OpenAPI规范：`docs/api-spec.yaml`
- 数据模型文档：`docs/data-model.md`
- 开发日志：`docs/dev-log.md`

**Git分支策略：**
- 后端：`backend/*` 分支
- 前端：`frontend/*` 分支
- 集成：`integration/*` 分支

**质量检查点：**
- API实现完成后：后端自测所有端点
- 前端页面完成后：使用mock数据验证UI
- 集成前：代码review
- 集成后：端到端功能测试

---

## 9. 技术决策总结

| 决策点 | 选择 | 原因 |
|--------|------|------|
| 开发模式 | 技术原型 | 内部验证，快速迭代 |
| 前端框架 | Vue 3 + Vite | 团队熟悉，快速开发 |
| 后端框架 | Flask | 团队固定选择 |
| 数据库 | SQLite | 简单易用，无需额外服务 |
| 数据模型 | JSON扩展字段 | 灵活扩展，无需频繁迁移 |
| 开发策略 | Contract-First并行 | Sub-agents并行开发，提高效率 |
| 数据填充 | 混合方式 | 种子脚本 + Flask-Admin |
| 商品链接 | 所有API返回commerce | 业务关键，引导用户购买 |

---

## 10. 交付物清单

- [x] 可运行的前后端项目
- [x] 完整的OpenAPI规范文档
- [x] Router数据模型（含JSON扩展）
- [x] 首批20-30个路由器数据
- [x] 首页、总榜、CPU天梯、信号天梯、详情页、对比页
- [x] Flask-Admin后台管理
- [x] 筛选、排序、分页功能
- [x] 京粉返利链接集成
- [x] 单元测试和API测试
- [x] README和运行说明
- [x] 数据维护文档