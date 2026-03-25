# CSelected API

CSelected API 是一个面向路由器对比与挑选平台的纯后端项目。

它的目标不是保存网页原文或证据链，而是维护一套固定字段的正式目录库，并对外提供品牌、路由器、CPU、筛选和对比接口。原始采集、信息提纯、LLM 清洗都放在库外完成，应用只负责导入标准化数据并提供稳定查询能力。

## 当前能力

- 路由器目录数据模型
- 品牌、路由器、CPU 查询接口
- 路由器筛选和横向对比接口
- 标准化 `JSON/CSV` 导入命令
- Demo Seeder
- Alembic 数据库迁移
- OpenAPI 与 Swagger 文档页
- 完整测试集

## 技术栈

- Python 3.11+
- Flask
- Flask-SQLAlchemy
- Alembic
- pytest
- SQLite 作为默认本地开发数据库

推荐使用 Conda 环境 `CSelected`。

## 安装

```bash
conda activate CSelected
pip install -e .
```

## 启动服务

```bash
conda activate CSelected
python run.py
```

默认地址：

- API: `http://localhost:5000`
- OpenAPI: `http://localhost:5000/api/openapi.json`
- Swagger UI: `http://localhost:5000/api/apidocs`

## 数据库迁移

```bash
conda activate CSelected
alembic upgrade head
```

## 常用命令

导入标准化目录数据：

**方式一：从目录导入（推荐）**

```bash
conda activate CSelected
flask --app run.py import-catalog-dir data/
```

将导入 `data/` 目录下的独立 CSV 文件：
- `brands.csv` - 品牌数据
- `cpus.csv` - CPU 数据
- `routers.csv` - 路由器数据（包含 RouterSpec 字段）
- `router_prices.csv` - 价格数据
- `router_highlights.csv` - 亮点数据

**方式二：从单个文件导入**

```bash
conda activate CSelected
flask --app run.py import-catalog path/to/catalog.json
flask --app run.py import-catalog path/to/catalog.csv
```

填充演示数据：

```bash
conda activate CSelected
flask --app run.py seed-demo --reset
```

说明：

- `import-catalog-dir` 从独立 CSV 文件目录导入，每个文件对应一个实体类型（推荐）
- `import-catalog` 从单个 JSON 或 CSV 文件导入，适合数据迁移场景
- `seed-demo` 用于本地开发和接口调试
- 旧的原始采集/规范化命令已经退出当前架构，不再作为正式命令暴露

## 标准化导入数据

当前后端支持导入以下正式实体：

- `brands`
- `cpus`
- `routers`
- `router_prices`
- `router_highlights`

核心原则：

- 数据必须先在库外完成清洗和定型
- 应用内只接受固定字段输入
- 非法字段、缺失字段、无效外键会直接报错
- 当前价格会按 `router + price_type` 维度更新

## 主要接口

### 基础

- `GET /api/health`
- `GET /api/openapi.json`
- `GET /api/apidocs`

### 路由器

- `GET /api/routers`
- `GET /api/routers/<slug>`
- `GET /api/routers/compare`
- `GET /api/router-filters`
- `GET /api/meta/filters`

### 品牌

- `GET /api/brands`
- `GET /api/brands/<slug>`
- `GET /api/brands/<slug>/routers`

### CPU

- `GET /api/cpus`
- `GET /api/cpus/rankings`
- `GET /api/cpus/<slug>`
- `GET /api/cpus/<slug>/routers`

### 排行

- `GET /api/rankings/routers`

## 项目结构

```text
app/
  api/                 API blueprints
  commands/            Flask CLI commands
  models/              Formal catalog models
  seeds/               Demo seed data
  services/importers/  Standardized catalog importer
  services/query/      Query and serializer logic
migrations/            Alembic migrations
tests/                 Test suite
run.py                 Local entrypoint
```

## 测试

运行完整测试：

```bash
conda activate CSelected
pytest tests -q
```

当前完整测试状态：

- `39 passed`

## 当前正式数据模型

正式目录库只保留以下核心实体：

- `Brand`
- `Cpu`
- `Router`
- `RouterSpec`
- `RouterPrice`
- `RouterHighlight`

已经退出正式产品架构的内容：

- 原始抓取页
- 字段证据链
- 原始规范化链路
- 在线原始入库接口

## 开发说明

- 新功能默认围绕固定字段目录库扩展
- 不要重新引入 raw/evidence/source 那套线上主链
- 如果要增加采集能力，应优先在库外脚本里完成，再通过 `import-catalog` 入库

## 许可证

本项目仅用于技术验证，暂未开源。
