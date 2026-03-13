# 数据维护指南

本文档说明如何管理和维护路由器数据。

## 目录

- [数据模型概览](#数据模型概览)
- [添加路由器](#添加路由器)
- [更新路由器信息](#更新路由器信息)
- [管理返利链接](#管理返利链接)
- [数据备份与恢复](#数据备份与恢复)
- [常见问题](#常见问题)

---

## 数据模型概览

路由器数据包含以下主要部分：

### 核心字段（必填）
- `id`: 唯一标识符
- `slug`: URL友好标识
- `brand`: 品牌名称
- `model`: 型号名称

### 索引字段（用于筛选和排序）
- `price_cny`: 京东价格（人民币）
- `wifi_generation`: WiFi代际（WiFi5/WiFi6/WiFi6E/WiFi7）
- `cpu_model`: CPU型号
- `flashable`: 是否可刷机（yes/no/unknown）
- `cpu_score`: CPU评分（0-100）
- `signal_score`: 信号评分（0-100）

### JSON扩展字段
- `specs`: 规格参数（CPU、内存、端口等）
- `features`: 功能特性（Mesh、刷机、适用面积等）
- `content`: 内容推荐（优点、缺点、适合人群等）
- `commerce`: 电商信息（京东链接、返利链接等）
- `sources`: 参考来源

---

## 添加路由器

### 方法一：使用Flask-Admin（推荐）

1. **访问管理后台**
   ```
   http://localhost:5000/admin
   ```

2. **添加新路由器**
   - 点击左侧菜单"路由器"
   - 点击右上角"添加"按钮
   - 填写表单信息
   - 点击"保存"

3. **必填信息**
   - 基本信息：品牌、型号、系列
   - 价格：京东价格
   - WiFi代际：选择对应标准
   - 优缺点：至少各填写1条

4. **推荐信息**
   - CPU型号和评分
   - 信号评分
   - 刷机状态
   - 推荐理由
   - 购买链接

### 方法二：通过JSON文件

1. **编辑种子数据文件**
   ```bash
   vim backend/seeds/routers_basic.json
   ```

2. **添加路由器对象**
   ```json
   {
     "id": "brand-model-hash",
     "slug": "brand-model",
     "brand": "品牌",
     "model": "型号",
     "series": "系列",
     "price_cny": 599,
     "wifi_generation": "WiFi6",
     "cpu_model": "MT7986A",
     "flashable": "yes",
     "cpu_score": 85,
     "signal_score": 88,
     "specs": {
       "ram_mb": 512,
       "flash_mb": 256,
       "cpu_cores": 4,
       "cpu_freq_ghz": 2.0,
       "cpu_arch": "ARM",
       "wan_ports": 1,
       "lan_ports": 4,
       "port_25g": 1,
       "port_10g": 0,
       "usb_ports": 1
     },
     "features": {
       "mesh": true,
       "bands": ["2.4GHz", "5GHz", "6GHz"],
       "antenna_count": 8,
       "recommended_area": "120-150㎡",
       "recommended_devices": 60
     },
     "content": {
       "pros": ["优点1", "优点2", "优点3"],
       "cons": ["缺点1", "缺点2"],
       "fit_for": ["适合人群1", "适合人群2"],
       "not_fit_for": ["不适合人群1"],
       "recommendation": "综合推荐理由"
     },
     "commerce": {
       "jd_url": "https://item.jd.com/xxx.html",
       "affiliate_url": "https://union.jd.com/...",
       "price_range": "550-650元"
     },
     "sources": {
       "official": ["官方链接"],
       "jd": ["京东链接"],
       "forums": ["论坛链接"],
       "reviews": ["评测链接"]
     }
   }
   ```

3. **运行填充脚本**
   ```bash
   cd backend
   python seeds/seed_db.py
   ```

### 方法三：直接操作数据库

```python
from app import create_app, db
from app.models.router import Router

app = create_app()
with app.app_context():
    router = Router(
        id='xiaomi-new-model',
        slug='xiaomi-new-model',
        brand='小米',
        model='新型号',
        price_cny=799,
        wifi_generation='WiFi7',
        content={'pros': ['优点'], 'cons': ['缺点']}
    )
    db.session.add(router)
    db.session.commit()
```

---

## 更新路由器信息

### 更新基本信息

在Flask-Admin中找到对应路由器，点击编辑按钮修改字段。

### 更新价格

价格会随时间变动，建议：

1. **定期更新**：每周或每月检查一次京东价格
2. **记录价格区间**：`price_range`字段可以填写价格范围
3. **更新返利链接**：同步更新最新的返利链接

### 更新评分

评分字段（cpu_score, signal_score）影响榜单排名：

- **CPU评分**：基于跑分测试或社区评测
- **信号评分**：基于覆盖测试或用户反馈
- 评分范围：0-100
- 建议参考专业评测数据

### 更新刷机信息

刷机状态可能随固件发布而变化：

- `yes`: 已有成熟刷机方案（OpenWrt/Padavan等）
- `no`: 不可刷机或限制较多
- `unknown`: 待确认状态

在`features.flashable.note`字段添加备注：
```json
{
  "flashable": {
    "status": "yes",
    "note": "已有OpenWrt官方支持"
  }
}
```

---

## 管理返利链接

### 获取京粉返利链接

1. **注册京粉账号**
   - 访问 https://union.jd.com/
   - 完成实名认证

2. **生成返利链接**
   - 在京粉后台搜索商品
   - 获取推广链接
   - 复制到`affiliate_url`字段

3. **更新返利链接**
   在Flask-Admin中编辑路由器的`commerce`字段：
   ```json
   {
     "jd_url": "https://item.jd.com/100012345.html",
     "affiliate_url": "https://union.jd.com/...",
     "price_range": "500-600元"
   }
   ```

### 返利链接优先级

前端展示逻辑：
1. 优先展示`affiliate_url`（返利链接）
2. 如果没有返利链接，展示`jd_url`（普通链接）
3. 两者都没有则不显示购买按钮

### 返利链接维护建议

- **定期检查**：返利链接可能过期，建议每月检查一次
- **批量更新**：使用脚本批量更新返利链接
- **记录转化**：跟踪返利链接的点击和转化数据

---

## 数据备份与恢复

### 备份数据库

```bash
# SQLite数据库备份
cp instance/routers.db instance/routers.db.backup

# 或导出为SQL
sqlite3 instance/routers.db .dump > backup.sql
```

### 导出JSON数据

```python
import json
from app import create_app, db
from app.models.router import Router

app = create_app()
with app.app_context():
    routers = Router.query.all()
    data = [router.to_dict() for router in routers]

    with open('routers_export.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
```

### 恢复数据

```bash
# 从备份恢复
cp instance/routers.db.backup instance/routers.db

# 或从SQL恢复
sqlite3 instance/routers.db < backup.sql
```

### 定期备份建议

- **每日备份**：自动脚本备份SQLite文件
- **版本控制**：将JSON导出提交到Git
- **云端备份**：定期上传到云存储

---

## 常见问题

### Q: 如何批量更新价格？

A: 可以编写脚本从京东API或爬虫获取最新价格：

```python
import requests
from app import create_app, db
from app.models.router import Router

app = create_app()
with app.app_context():
    routers = Router.query.filter(Router.commerce['jd_url'] != None).all()
    for router in routers:
        jd_url = router.commerce.get('jd_url')
        # 获取京东价格逻辑
        # new_price = fetch_jd_price(jd_url)
        # router.price_cny = new_price
    db.session.commit()
```

### Q: 如何删除重复的路由器？

A: 使用Flask-Admin或直接操作数据库：

```python
from app import create_app, db
from app.models.router import Router

app = create_app()
with app.app_context():
    # 查找重复的slug
    duplicates = db.session.query(Router.slug, db.func.count(Router.id))\
        .group_by(Router.slug)\
        .having(db.func.count(Router.id) > 1)\
        .all()

    for slug, count in duplicates:
        routers = Router.query.filter_by(slug=slug).all()
        # 保留第一个，删除其他
        for router in routers[1:]:
            db.session.delete(router)

    db.session.commit()
```

### Q: 如何导入外部数据？

A: 从CSV或Excel导入：

```python
import pandas as pd
from app import create_app, db
from app.models.router import Router

app = create_app()
with app.app_context():
    df = pd.read_csv('routers.csv')

    for _, row in df.iterrows():
        router = Router(
            id=row['id'],
            slug=row['slug'],
            brand=row['brand'],
            model=row['model'],
            # ... 其他字段
        )
        db.session.add(router)

    db.session.commit()
```

### Q: 数据库迁移失败怎么办？

A: 回滚到上一个版本：

```bash
cd backend
flask db downgrade
flask db upgrade
```

或重新初始化：
```bash
rm instance/routers.db
flask db upgrade
python seeds/seed_db.py
```

### Q: 如何优化榜单排序？

A: 修改API端点的排序逻辑：

```python
# app/api/rankings.py
@rankings_bp.route('/rankings/general', methods=['GET'])
def get_general_ranking():
    limit = request.args.get('limit', 20, type=int)

    # 自定义排序权重
    routers = Router.query.filter(
        Router.price_cny.isnot(None)
    ).order_by(
        # 综合评分 = CPU分数*0.4 + 信号分数*0.4 + 性价比*0.2
        (Router.cpu_score * 0.4 + Router.signal_score * 0.4).desc(),
        Router.price_cny.asc()
    ).limit(limit).all()

    return jsonify({
        'data': [router.to_dict() for router in routers]
    })
```

---

## 联系与支持

如有数据维护相关问题，请：
1. 查看项目README
2. 检查本文档的常见问题部分
3. 查看代码注释和API文档

**最后更新**: 2026-03-13