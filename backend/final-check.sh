#!/bin/bash
echo "硬件天梯项目 - 最终验证"
echo "============================"
echo ""

# 1. 验证数据
echo "1. 验证数据库数据..."
python << 'PYTHON'
from app import create_app, db
from app.models.router import Router

app = create_app()
with app.app_context():
    count = Router.query.count()
    print(f"✅ 路由器数量: {count}")
    
    # 检查有评分的路由器
    cpu_scored = Router.query.filter(Router.cpu_score > 0).count()
    signal_scored = Router.query.filter(Router.signal_score > 0).count()
    print(f"✅ CPU评分路由器: {cpu_scored}")
    print(f"✅ 信号评分路由器: {signal_scored}")
    
    # 检查有返利链接的路由器
    with_links = Router.query.filter(Router.commerce.isnot(None)).count()
    print(f"✅ 有购买链接的路由器: {with_links}")
PYTHON

echo ""

# 2. 验证API端点
echo "2. 验证API端点..."
python << 'PYTHON'
from app import create_app

app = create_app()
with app.test_client() as client:
    # 测试路由器列表
    response = client.get('/api/routers?per_page=5')
    if response.status_code == 200:
        print("✅ /api/routers 端点正常")
    else:
        print(f"❌ /api/routers 端点异常: {response.status_code}")
    
    # 测试筛选元数据
    response = client.get('/api/meta/filters')
    if response.status_code == 200:
        print("✅ /api/meta/filters 端点正常")
    else:
        print(f"❌ /api/meta/filters 端点异常: {response.status_code}")
    
    # 测试CPU榜单
    response = client.get('/api/rankings/cpu?limit=5')
    if response.status_code == 200:
        print("✅ /api/rankings/cpu 端点正常")
    else:
        print(f"❌ /api/rankings/cpu 端点异常: {response.status_code}")
PYTHON

echo ""

# 3. 验证前端
echo "3. 验证前端文件..."
files=(
    "frontend/src/views/Home.vue"
    "frontend/src/views/RouterList.vue"
    "frontend/src/views/CPURanking.vue"
    "frontend/src/views/SignalRanking.vue"
    "frontend/src/views/RouterDetail.vue"
    "frontend/src/views/Compare.vue"
)

all_exist=true
for file in "${files[@]}"; do
    if [ -f "$file" ]; then
        echo "✅ $file 存在"
    else
        echo "❌ $file 不存在"
        all_exist=false
    fi
done

echo ""

# 4. 验证文档
echo "4. 验证项目文档..."
if [ -f "README.md" ]; then
    echo "✅ README.md 存在"
    lines=$(wc -l < README.md)
    echo "   文档行数: $lines"
fi

if [ -f "docs/data-maintenance.md" ]; then
    echo "✅ 数据维护指南存在"
fi

if [ -f "docs/api-spec.yaml" ]; then
    echo "✅ OpenAPI规范存在"
fi

echo ""
echo "============================"
echo "✅ 项目验证完成!"
echo ""
echo "启动命令:"
echo "  后端: python backend/run.py"
echo "  前端: cd frontend && npm run dev"
echo "  Mock: cd mock-server && npm start"
echo ""
