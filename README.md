# CS-API

CS-API 是一个纯后端项目，用来承载路由器选购平台的数据库、API、原始数据入库和规范化处理流程。

当前仓库只保留后端代码，重点范围是：
- 路由器目录数据模型
- 查询 API
- 原始数据入库
- 规范化写入 catalog 数据
- 数据迁移和测试

## 运行环境

- Python 3.11+
- Conda 环境 `CSelected`（推荐）

## 安装

```bash
conda activate CSelected
pip install -e .
```

## 启动

```bash
conda activate CSelected
python run.py
```

服务默认运行在 `http://localhost:5000`。

## 主要接口

- `GET /api/health`
- `GET /api/routers`
- `GET /api/routers/<slug>`
- `GET /api/routers/compare`
- `GET /api/brands`
- `GET /api/brands/<slug>`
- `GET /api/cpus`
- `GET /api/cpus/<slug>`
- `GET /api/cpus/<slug>/routers`
- `GET /api/rankings/routers`
- `GET /api/meta/filters`
- `POST /api/ingestion/source-pages`
- `POST /api/ingestion/raw-router-records`
- `POST /api/ingestion/normalize`
- `GET /api/openapi.json`
- `GET /api/apidocs`

## 数据库迁移

```bash
conda activate CSelected
alembic upgrade head
```

## 测试

```bash
conda activate CSelected
pytest tests -q
```

## 项目结构

```text
app/          application code
migrations/   alembic migrations
tests/        test suite
run.py        development entrypoint
```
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
