# 数据文件说明

此目录包含路由器平台的基础数据，以独立 CSV 文件形式存储。

## 文件结构

- **brands.csv** - 品牌数据
- **cpus.csv** - CPU 芯片数据
- **routers.csv** - 路由器主数据 + RouterSpec 规格字段
- **router_prices.csv** - 价格数据
- **router_highlights.csv** - 产品亮点标签

## 导入方式

### 从整个目录导入（推荐）

```bash
flask --app run.py import-catalog-dir data/
```

### 导入单个文件

```bash
flask --app run.py import-catalog data/brands.csv
flask --app run.py import-catalog data/cpus.csv
flask --app run.py import-catalog data/routers.csv
flask --app run.py import-catalog data/router_prices.csv
flask --app run.py import-catalog data/router_highlights.csv
```

## 字段说明

每个 CSV 文件的表头对应数据库模型的字段名。必填字段：

- **brands.csv**: `slug`, `name_cn`, `display_name`
- **cpus.csv**: `slug`, `vendor`, `model_name`, `display_name`, `single_core_score`, `multi_core_score`
- **routers.csv**: `slug`, `brand_slug`, `cpu_slug`, `model_name`, `display_name`
- **router_prices.csv**: `router_slug`, `price_type`, `merchant`, `price_cny`, `is_current`
- **router_highlights.csv**: `router_slug`, `key`, `label`

## 数据格式

- **日期字段**: ISO 8601 格式 (`YYYY-MM-DD`)
- **日期时间字段**: ISO 8601 格式 (`YYYY-MM-DDTHH:MM:SSZ`)
- **布尔字段**: `true`/`false` 或 `1`/`0`
- **JSON字段**: JSON 字符串（如 `gallery_json`）
- **外键**: 使用 slug 关联（如 `brand_slug` 关联到 `brands.slug`）

## 注意事项

1. 导入顺序：brands → cpus → routers → router_prices → router_highlights（外键依赖）
2. 使用 `import-catalog-dir` 会自动按正确顺序导入
3. 现有数据会使用 upsert 策略（存在则更新，不存在则创建）
4. 价格数据的 `is_current=true` 会自动将同路由器同类型的旧价格标记为非当前价格