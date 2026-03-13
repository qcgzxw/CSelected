# 硬件天梯 - 路由器选购指南

专业的路由器性能对比平台，基于CPU算力、WiFi信号、性价比等多维度数据，帮助你做出明智的购买决策。

## 🎯 项目简介

硬件天梯是一个**技术原型**项目，用于验证"硬件天梯 + 内容引流 + 京粉返利"的系统架构。第一阶段聚焦路由器Web版，提供以下核心功能：

- 📊 **多维度榜单**：总榜、CPU天梯、信号天梯
- 🔍 **智能筛选**：品牌、WiFi代际、刷机能力、价格区间
- 📱 **详情对比**：支持2-3款路由器参数对比
- 🛒 **返利链接**：集成京粉返利，引导用户购买

## 🛠 技术栈

### 后端
- **Flask 3.0** - Web框架
- **Flask-SQLAlchemy** - ORM
- **Flask-Migrate** - 数据库迁移
- **Flask-Admin** - 后台管理
- **SQLite** - 数据库

### 前端
- **Vue 3** - 前端框架
- **Vite** - 构建工具
- **TypeScript** - 类型安全
- **Pinia** - 状态管理
- **Vue Router** - 路由
- **Tailwind CSS v4** - 样式框架

### 工具
- **OpenAPI 3.0** - API规范
- **json-server** - Mock API服务器

## 📦 安装与运行

### 前置要求
- Python 3.13+
- Node.js 18+
- Conda (可选，推荐使用CSelected环境)

### 1. 克隆项目

```bash
git clone <repository-url>
cd CSelected
```

### 2. 后端设置

```bash
# 创建并激活conda环境（如果还没有）
conda create -n CSelected python=3.13
conda activate CSelected

# 安装后端依赖
cd backend
pip install -r requirements.txt

# 创建数据库
python -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all()"

# 填充示例数据
python seeds/seed_db.py

# 启动后端服务器
python run.py
```

后端将运行在 `http://localhost:5000`

### 3. 前端设置

```bash
# 新开终端窗口
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端将运行在 `http://localhost:5173`

### 4. Mock API服务器（可选）

如果后端API还未完成，可以运行Mock服务器：

```bash
cd mock-server
npm install
npm start
```

Mock API将运行在 `http://localhost:3001`

## 📚 API文档

完整的API规范请查看：[OpenAPI规范](docs/api-spec.yaml)

### 核心端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/routers` | GET | 路由器列表（支持筛选、排序、分页） |
| `/api/routers/<slug>` | GET | 路由器详情 |
| `/api/rankings/general` | GET | 总榜排名 |
| `/api/rankings/cpu` | GET | CPU天梯 |
| `/api/rankings/signal` | GET | 信号天梯 |
| `/api/compare` | GET | 路由器对比 |
| `/api/meta/filters` | GET | 筛选元数据 |

### 示例请求

```bash
# 获取所有路由器
curl http://localhost:5000/api/routers

# 筛选WiFi7路由器
curl "http://localhost:5000/api/routers?wifi_generation=WiFi7"

# 获取CPU天梯前5名
curl "http://localhost:5000/api/rankings/cpu?limit=5"

# 对比两款路由器
curl "http://localhost:5000/api/compare?slugs=xiaomi-ax9000,asus-rt-ax86u"
```

## 🗂 项目结构

```
CSelected/
├── backend/                 # Flask后端
│   ├── app/
│   │   ├── models/         # 数据模型
│   │   ├── api/            # API端点
│   │   ├── admin/          # Flask-Admin配置
│   │   └── utils/          # 工具函数
│   ├── migrations/         # 数据库迁移
│   ├── seeds/              # 种子数据
│   ├── tests/              # 测试
│   └── instance/           # SQLite数据库文件
│
├── frontend/               # Vue 3前端
│   ├── src/
│   │   ├── api/           # API客户端
│   │   ├── router/        # 路由配置
│   │   ├── stores/        # Pinia状态管理
│   │   ├── views/         # 页面组件
│   │   └── components/    # 通用组件
│   └── vite.config.ts     # Vite配置
│
├── mock-server/            # Mock API服务器
│   ├── data/              # 模拟数据
│   └── server.js          # 服务器脚本
│
└── docs/                   # 文档
    ├── api-spec.yaml      # OpenAPI规范
    ├── plans/             # 设计文档
    └── hardware-ladder-codex-brief.md  # 项目简报
```

## 🔧 数据库管理

### 使用Flask-Admin

访问 `http://localhost:5000/admin` 进行可视化管理：

- 添加/编辑/删除路由器
- 管理路由器规格参数
- 更新购买链接和返利链接
- 维护内容（优点、缺点、推荐理由）

### 数据库迁移

```bash
# 创建迁移
cd backend
flask db migrate -m "描述变更"

# 应用迁移
flask db upgrade

# 回滚迁移
flask db downgrade
```

### 重新填充数据

```bash
# 清空现有数据并重新填充
cd backend
python seeds/seed_db.py --clear
```

## 📝 数据维护指南

### 添加新路由器

1. **通过Flask-Admin**（推荐）：
   - 访问 `/admin`
   - 点击"添加路由器"
   - 填写基本信息、规格参数、内容推荐

2. **通过JSON文件**：
   - 编辑 `backend/seeds/routers_basic.json`
   - 添加新的路由器对象
   - 运行 `python seeds/seed_db.py`

### 更新返利链接

在Flask-Admin中编辑路由器的 `commerce` 字段：

```json
{
  "jd_url": "https://item.jd.com/xxx.html",
  "affiliate_url": "https://union.jd.com/...",
  "price_range": "500-600元"
}
```

### 必填字段

- `id`: 唯一标识（格式：brand-model-hash）
- `slug`: URL友好标识（如：xiaomi-ax9000）
- `brand`: 品牌名称
- `model`: 型号名称
- `content.pros`: 优点列表
- `content.cons`: 缺点列表

### 推荐字段

- `price_cny`: 京东价格
- `wifi_generation`: WiFi代际
- `flashable`: 是否可刷机
- `cpu_score`: CPU评分（0-100）
- `signal_score`: 信号评分（0-100）
- `recommendation`: 推荐理由

## 🧪 测试

### 后端测试

```bash
cd backend
pytest tests/ -v
pytest tests/ --cov=app  # 带覆盖率报告
```

### 前端类型检查

```bash
cd frontend
npm run type-check
```

## 🚀 部署说明

### 生产环境配置

1. **后端**：
   - 设置 `FLASK_DEBUG=false`
   - 配置 `SECRET_KEY` 环境变量
   - 考虑使用PostgreSQL/MySQL替代SQLite

2. **前端**：
   ```bash
   cd frontend
   npm run build
   ```
   生成的静态文件在 `frontend/dist/`

3. **Web服务器**：
   - 使用Nginx/Apache提供静态文件
   - 配置反向代理转发API请求

## 📋 开发进度

### ✅ 已完成（Phase 1）
- [x] 后端项目架构
- [x] 数据库模型设计
- [x] RESTful API实现
- [x] Flask-Admin后台
- [x] 前端项目架构
- [x] Vue Router路由配置
- [x] Pinia状态管理
- [x] 6个核心页面
- [x] OpenAPI规范文档
- [x] Mock API服务器
- [x] 示例数据填充

### 🔮 未来规划（Phase 2+）
- [ ] 小红书内容生产链路
- [ ] 用户评论系统
- [ ] 自动价格更新
- [ ] 充电宝/充电头品类扩展
- [ ] 小程序版本
- [ ] 后台管理系统完善

## 📄 许可证

本项目仅用于技术验证，暂未开源。

## 👥 贡献者

项目由Claude Code辅助开发完成。

---

**技术原型 | 内部使用 | 2026**