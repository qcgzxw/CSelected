# Hardware Ladder Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a hardware ladder web application for router comparison and recommendation with affiliate integration.

**Architecture:** Flask REST API backend with SQLite, Vue 3 frontend with Vite, Contract-First parallel development using OpenAPI specification as the contract between frontend and backend.

**Tech Stack:** Flask, Flask-SQLAlchemy, Flask-Migrate, Flask-Admin, SQLite, Vue 3, Vite, Pinia, Vue Router, Tailwind CSS

---

## Phase 0: Project Setup & OpenAPI Specification

### Task 0.1: Create Backend Project Structure

**Files:**
- Create: `backend/requirements.txt`
- Create: `backend/run.py`
- Create: `backend/app/__init__.py`
- Create: `backend/app/config.py`

**Step 1: Create backend directory structure**

```bash
mkdir -p backend/app/{models,api,admin,utils}
mkdir -p backend/{migrations,seeds,tests}
```

**Step 2: Create requirements.txt**

```txt
Flask==3.0.0
Flask-SQLAlchemy==3.1.1
Flask-Migrate==4.0.5
Flask-Admin==1.6.1
Flask-CORS==4.0.0
SQLAlchemy==2.0.23
python-dotenv==1.0.0
pytest==7.4.3
pytest-cov==4.1.0
```

**Step 3: Create app/__init__.py (Flask application factory)**

```python
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_admin import Admin
from flask_cors import CORS

db = SQLAlchemy()
migrate = Migrate()
admin = Admin(name='Hardware Ladder', template_mode='bootstrap3')

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    db.init_app(app)
    migrate.init_app(app, db)
    admin.init_app(app)
    CORS(app)

    return app

class Config:
    SECRET_KEY = 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///routers.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

config = {
    'default': Config,
    'testing': Config
}
```

**Step 4: Create config.py**

```python
import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///routers.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
```

**Step 5: Create run.py**

```python
from app import create_app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
```

**Step 6: Install dependencies and verify setup**

Run: `cd backend && pip install -r requirements.txt`
Expected: All packages install successfully

**Step 7: Test Flask app can run**

Run: `cd backend && python run.py`
Expected: Flask development server starts on http://localhost:5000

**Step 8: Commit**

```bash
git add backend/
git commit -m ":sparkles: (backend project structure)"
```

---

### Task 0.2: Create OpenAPI Specification

**Files:**
- Create: `docs/api-spec.yaml`

**Step 1: Create OpenAPI specification file**

Create complete OpenAPI 3.0 spec with all endpoints, schemas, and examples (see design doc section 2).

Full specification content (abbreviated for plan, but include complete in actual file):
- All 7 API endpoints
- Router schema with JSON fields
- Pagination schema
- Error schema
- Examples for each endpoint

**Step 2: Validate OpenAPI spec**

Use online validator: https://editor.swagger.io/
Expected: No validation errors

**Step 3: Commit**

```bash
git add docs/api-spec.yaml
git commit -m ":pencil: (openapi specification)"
```

---

### Task 0.3: Create Mock API Server

**Files:**
- Create: `mock-server/package.json`
- Create: `mock-server/server.js`
- Create: `mock-server/data/routers.json`

**Step 1: Create mock-server directory**

```bash
mkdir -p mock-server/data
```

**Step 2: Create package.json**

```json
{
  "name": "hardware-ladder-mock-server",
  "version": "1.0.0",
  "scripts": {
    "start": "node server.js"
  },
  "dependencies": {
    "json-server": "^0.17.4"
  }
}
```

**Step 3: Create sample router data**

Create `mock-server/data/routers.json` with 3-5 sample routers matching the schema.

**Step 4: Create server.js**

```javascript
const jsonServer = require('json-server')
const server = jsonServer.create()
const router = jsonServer.router('data/routers.json')
const middlewares = jsonServer.defaults()

server.use(middlewares)
server.use(router)
server.listen(3001, () => {
  console.log('Mock API Server is running on http://localhost:3001')
})
```

**Step 5: Install and test mock server**

Run: `cd mock-server && npm install && npm start`
Expected: Mock server runs on port 3001

**Step 6: Test endpoints**

Run: `curl http://localhost:3001/routers`
Expected: Returns sample router data

**Step 7: Commit**

```bash
git add mock-server/
git commit -m ":sparkles: (mock api server)"
```

---

### Task 0.4: Create Frontend Project Structure

**Files:**
- Create: `frontend/` (Vite project)

**Step 1: Initialize Vite project**

Run: `npm create vite@latest frontend -- --template vue-ts`
Expected: Vue 3 + TypeScript + Vite project created

**Step 2: Install dependencies**

Run: `cd frontend && npm install`
Run: `cd frontend && npm install vue-router@4 pinia axios tailwindcss postcss autoprefixer`

**Step 3: Initialize Tailwind CSS**

Run: `cd frontend && npx tailwindcss init -p`
Expected: `tailwind.config.js` and `postcss.config.js` created

**Step 4: Configure Tailwind**

Edit `tailwind.config.js`:
```javascript
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
```

**Step 5: Add Tailwind directives to CSS**

Edit `src/style.css`:
```css
@tailwind base;
@tailwind components;
@tailwind utilities;
```

**Step 6: Verify frontend runs**

Run: `cd frontend && npm run dev`
Expected: Vite dev server starts on http://localhost:5173

**Step 7: Commit**

```bash
git add frontend/
git commit -m ":sparkles: (frontend project structure)"
```

---

## Phase 1: Backend Implementation (Agent A)

### Task 1.1: Create Router Model

**Files:**
- Create: `backend/app/models/router.py`
- Create: `backend/tests/conftest.py`
- Create: `backend/tests/test_models.py`

**Step 1: Write the failing test**

```python
# tests/test_models.py
import pytest
from app.models.router import Router

def test_router_to_dict():
    router = Router(
        id='xiaomi-ax9000',
        slug='xiaomi-ax9000',
        brand='小米',
        model='AX9000',
        price_cny=999
    )
    result = router.to_dict()
    assert result['id'] == 'xiaomi-ax9000'
    assert result['brand'] == '小米'
    assert result['model'] == 'AX9000'
    assert result['price_cny'] == 999
    assert 'commerce' in result
```

**Step 2: Run test to verify it fails**

Run: `cd backend && pytest tests/test_models.py::test_router_to_dict -v`
Expected: FAIL - Router model doesn't exist

**Step 3: Create Router model**

```python
# app/models/router.py
from datetime import datetime
from app import db
from sqlalchemy import Index

class Router(db.Model):
    __tablename__ = 'routers'

    id = db.Column(db.String(64), primary_key=True, comment='路由器唯一标识')
    slug = db.Column(db.String(128), unique=True, nullable=False, comment='URL友好标识')
    brand = db.Column(db.String(64), nullable=False, comment='品牌名称')
    model = db.Column(db.String(128), nullable=False, comment='型号名称')

    price_cny = db.Column(db.Integer, comment='京东价格')
    wifi_generation = db.Column(db.String(16), comment='WiFi代际')
    cpu_model = db.Column(db.String(64), comment='CPU型号')
    flashable = db.Column(db.String(16), default='unknown', comment='是否可刷机')
    cpu_score = db.Column(db.Integer, default=0, comment='CPU性能评分')
    signal_score = db.Column(db.Integer, default=0, comment='信号性能评分')

    specs = db.Column(db.JSON, default=dict, comment='规格参数JSON')
    features = db.Column(db.JSON, default=dict, comment='功能特性JSON')
    content = db.Column(db.JSON, default=lambda: {'pros': [], 'cons': []}, comment='内容推荐JSON')
    commerce = db.Column(db.JSON, default=dict, comment='电商信息JSON')
    sources = db.Column(db.JSON, default=dict, comment='来源链接JSON')

    series = db.Column(db.String(64), comment='产品系列')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='更新时间')

    __table_args__ = (
        Index('idx_routers_brand', 'brand'),
        Index('idx_routers_wifi_generation', 'wifi_generation'),
        Index('idx_routers_flashable', 'flashable'),
        Index('idx_routers_cpu_model', 'cpu_model'),
        Index('idx_routers_cpu_score', 'cpu_score'),
        Index('idx_routers_signal_score', 'signal_score'),
    )

    def to_dict(self):
        commerce_data = self.commerce or {}
        if not commerce_data:
            commerce_data = {
                'jd_url': None,
                'affiliate_url': None,
                'price_range': None
            }

        return {
            'id': self.id,
            'slug': self.slug,
            'brand': self.brand,
            'model': self.model,
            'price_cny': self.price_cny,
            'wifi_generation': self.wifi_generation,
            'cpu_model': self.cpu_model,
            'flashable': self.flashable,
            'cpu_score': self.cpu_score,
            'signal_score': self.signal_score,
            'specs': self.specs or {},
            'features': self.features or {},
            'content': self.content or {},
            'commerce': commerce_data,
            'sources': self.sources or {},
            'series': self.series,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
```

**Step 4: Update app/__init__.py to import model**

Add at end of file:
```python
from app.models.router import Router
```

**Step 5: Create test configuration**

```python
# tests/conftest.py
import pytest
from app import create_app, db

@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()
```

**Step 6: Run test to verify it passes**

Run: `cd backend && pytest tests/test_models.py::test_router_to_dict -v`
Expected: PASS

**Step 7: Commit**

```bash
git add backend/app/models/ backend/tests/
git commit -m ":sparkles: (router model with json fields)"
```

---

### Task 1.2: Initialize Database Migrations

**Files:**
- Generate: `backend/migrations/` (auto-generated by Flask-Migrate)

**Step 1: Initialize migrations**

Run: `cd backend && flask db init`
Expected: Creates `migrations/` directory

**Step 2: Create initial migration**

Run: `cd backend && flask db migrate -m "Initial migration"`
Expected: Creates migration file with routers table

**Step 3: Apply migration**

Run: `cd backend && flask db upgrade`
Expected: Creates `instance/routers.db` SQLite file

**Step 4: Verify database structure**

Run: `cd backend && sqlite3 instance/routers.db ".schema routers"`
Expected: Shows complete table schema with indexes

**Step 5: Commit**

```bash
git add backend/migrations/
git commit -m ":sparkles: (database migrations)"
```

---

### Task 1.3: Implement Router List API with Filtering

**Files:**
- Create: `backend/app/api/routers.py`
- Create: `backend/app/utils/filters.py`
- Create: `backend/tests/test_api_routers.py`

**Step 1: Write the failing test**

```python
# tests/test_api_routers.py
def test_get_routers_list(client):
    response = client.get('/api/routers')
    assert response.status_code == 200
    data = response.get_json()
    assert 'data' in data
    assert 'meta' in data
    assert isinstance(data['data'], list)
```

**Step 2: Run test to verify it fails**

Run: `cd backend && pytest tests/test_api_routers.py::test_get_routers_list -v`
Expected: FAIL - endpoint doesn't exist

**Step 3: Create filter utilities**

```python
# app/utils/filters.py
from flask import request
from app.models.router import Router

def apply_router_filters(query):
    brand = request.args.get('brand')
    if brand:
        query = query.filter(Router.brand == brand)

    wifi_gen = request.args.get('wifi_generation')
    if wifi_gen:
        query = query.filter(Router.wifi_generation == wifi_gen)

    flashable = request.args.get('flashable')
    if flashable:
        query = query.filter(Router.flashable == flashable)

    cpu_model = request.args.get('cpu_model')
    if cpu_model:
        query = query.filter(Router.cpu_model == cpu_model)

    min_price = request.args.get('min_price', type=int)
    max_price = request.args.get('max_price', type=int)
    if min_price:
        query = query.filter(Router.price_cny >= min_price)
    if max_price:
        query = query.filter(Router.price_cny <= max_price)

    return query

def apply_sorting(query):
    sort = request.args.get('sort', 'price_cny')

    sort_mapping = {
        'price': Router.price_cny.asc(),
        'price_desc': Router.price_cny.desc(),
        'cpu_score': Router.cpu_score.desc(),
        'signal_score': Router.signal_score.desc(),
    }

    return query.order_by(sort_mapping.get(sort, Router.price_cny.asc()))
```

**Step 4: Create API blueprint**

```python
# app/api/routers.py
from flask import Blueprint, jsonify, request
from app.models.router import Router
from app.utils.filters import apply_router_filters, apply_sorting

routers_bp = Blueprint('routers', __name__)

@routers_bp.route('/routers', methods=['GET'])
def get_routers():
    query = Router.query
    query = apply_router_filters(query)
    query = apply_sorting(query)

    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'data': [router.to_dict() for router in pagination.items],
        'meta': {
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }
    })
```

**Step 5: Register blueprint in app/__init__.py**

Add before `return app`:
```python
    from app.api.routers import routers_bp
    app.register_blueprint(routers_bp, url_prefix='/api')
```

**Step 6: Run test to verify it passes**

Run: `cd backend && pytest tests/test_api_routers.py::test_get_routers_list -v`
Expected: PASS

**Step 7: Write test for filtering**

```python
def test_get_routers_with_brand_filter(client):
    # Create test data
    from app import db
    from app.models.router import Router

    router1 = Router(id='test1', slug='test1', brand='小米', model='AX3')
    router2 = Router(id='test2', slug='test2', brand='华硕', model='AX86U')

    with client.application.app_context():
        db.session.add(router1)
        db.session.add(router2)
        db.session.commit()

    response = client.get('/api/routers?brand=小米')
    assert response.status_code == 200
    data = response.get_json()
    assert len(data['data']) == 1
    assert data['data'][0]['brand'] == '小米'
```

**Step 8: Run filter test**

Run: `cd backend && pytest tests/test_api_routers.py::test_get_routers_with_brand_filter -v`
Expected: PASS

**Step 9: Commit**

```bash
git add backend/app/api/ backend/app/utils/ backend/tests/
git commit -m ":sparkles: (routers list api with filtering)"
```

---

### Task 1.4: Implement Router Detail API

**Files:**
- Modify: `backend/app/api/routers.py`
- Create: `backend/tests/test_api_detail.py`

**Step 1: Write the failing test**

```python
# tests/test_api_detail.py
def test_get_router_detail(client):
    from app import db
    from app.models.router import Router

    router = Router(
        id='xiaomi-ax9000',
        slug='xiaomi-ax9000',
        brand='小米',
        model='AX9000',
        content={'pros': ['性能强'], 'cons': ['发热']}
    )

    with client.application.app_context():
        db.session.add(router)
        db.session.commit()

    response = client.get('/api/routers/xiaomi-ax9000')
    assert response.status_code == 200
    data = response.get_json()
    assert data['data']['slug'] == 'xiaomi-ax9000'
    assert 'commerce' in data['data']
```

**Step 2: Run test to verify it fails**

Run: `cd backend && pytest tests/test_api_detail.py::test_get_router_detail -v`
Expected: FAIL - endpoint doesn't exist

**Step 3: Add detail endpoint**

Add to `backend/app/api/routers.py`:
```python
@routers_bp.route('/routers/<slug>', methods=['GET'])
def get_router_detail(slug):
    router = Router.query.filter_by(slug=slug).first_or_404()
    return jsonify({
        'data': router.to_dict()
    })
```

**Step 4: Run test to verify it passes**

Run: `cd backend && pytest tests/test_api_detail.py::test_get_router_detail -v`
Expected: PASS

**Step 5: Write test for 404**

```python
def test_get_router_detail_not_found(client):
    response = client.get('/api/routers/nonexistent')
    assert response.status_code == 404
```

**Step 6: Run 404 test**

Run: `cd backend && pytest tests/test_api_detail.py::test_get_router_detail_not_found -v`
Expected: PASS

**Step 7: Commit**

```bash
git add backend/app/api/ backend/tests/
git commit -m ":sparkles: (router detail api)"
```

---

### Task 1.5: Implement Rankings APIs

**Files:**
- Create: `backend/app/api/rankings.py`
- Create: `backend/tests/test_api_rankings.py`

**Step 1: Write failing tests for all three rankings**

```python
# tests/test_api_rankings.py
def test_get_general_ranking(client):
    from app import db
    from app.models.router import Router

    router = Router(id='test', slug='test', brand='小米', model='AX3',
                   cpu_score=80, signal_score=75, price_cny=200)

    with client.application.app_context():
        db.session.add(router)
        db.session.commit()

    response = client.get('/api/rankings/general')
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data['data'], list)

def test_get_cpu_ranking(client):
    response = client.get('/api/rankings/cpu')
    assert response.status_code == 200

def test_get_signal_ranking(client):
    response = client.get('/api/rankings/signal')
    assert response.status_code == 200
```

**Step 2: Run tests to verify they fail**

Run: `cd backend && pytest tests/test_api_rankings.py -v`
Expected: FAIL - endpoints don't exist

**Step 3: Create rankings blueprint**

```python
# app/api/rankings.py
from flask import Blueprint, jsonify, request
from app.models.router import Router

rankings_bp = Blueprint('rankings', __name__)

@rankings_bp.route('/rankings/general', methods=['GET'])
def get_general_ranking():
    limit = request.args.get('limit', 20, type=int)

    routers = Router.query.filter(
        Router.price_cny.isnot(None)
    ).order_by(
        Router.cpu_score.desc(),
        Router.signal_score.desc(),
        Router.price_cny.asc()
    ).limit(limit).all()

    return jsonify({
        'data': [router.to_dict() for router in routers]
    })

@rankings_bp.route('/rankings/cpu', methods=['GET'])
def get_cpu_ranking():
    limit = request.args.get('limit', 20, type=int)

    routers = Router.query.filter(
        Router.cpu_score > 0
    ).order_by(
        Router.cpu_score.desc()
    ).limit(limit).all()

    return jsonify({
        'data': [router.to_dict() for router in routers]
    })

@rankings_bp.route('/rankings/signal', methods=['GET'])
def get_signal_ranking():
    limit = request.args.get('limit', 20, type=int)

    routers = Router.query.filter(
        Router.signal_score > 0
    ).order_by(
        Router.signal_score.desc()
    ).limit(limit).all()

    return jsonify({
        'data': [router.to_dict() for router in routers]
    })
```

**Step 4: Register blueprint in app/__init__.py**

Add before `return app`:
```python
    from app.api.rankings import rankings_bp
    app.register_blueprint(rankings_bp, url_prefix='/api')
```

**Step 5: Run tests to verify they pass**

Run: `cd backend && pytest tests/test_api_rankings.py -v`
Expected: All tests PASS

**Step 6: Commit**

```bash
git add backend/app/api/ backend/tests/
git commit -m ":sparkles: (rankings apis)"
```

---

### Task 1.6: Implement Compare API

**Files:**
- Create: `backend/app/api/compare.py`
- Create: `backend/tests/test_api_compare.py`

**Step 1: Write failing test**

```python
# tests/test_api_compare.py
def test_compare_routers(client):
    from app import db
    from app.models.router import Router

    router1 = Router(id='r1', slug='router1', brand='小米', model='AX3',
                    cpu_score=80, signal_score=75, price_cny=200)
    router2 = Router(id='r2', slug='router2', brand='华硕', model='AX86U',
                    cpu_score=90, signal_score=85, price_cny=500)

    with client.application.app_context():
        db.session.add(router1)
        db.session.add(router2)
        db.session.commit()

    response = client.get('/api/compare?slugs=router1,router2')
    assert response.status_code == 200
    data = response.get_json()
    assert 'routers' in data['data']
    assert 'conclusion' in data['data']
    assert len(data['data']['routers']) == 2
```

**Step 2: Run test to verify it fails**

Run: `cd backend && pytest tests/test_api_compare.py::test_compare_routers -v`
Expected: FAIL

**Step 3: Create compare blueprint**

```python
# app/api/compare.py
from flask import Blueprint, jsonify, request
from app.models.router import Router

compare_bp = Blueprint('compare', __name__)

@compare_bp.route('/compare', methods=['GET'])
def compare_routers():
    slugs = request.args.get('slugs', '').split(',')
    slugs = [s.strip() for s in slugs if s.strip()][:3]

    if not slugs:
        return jsonify({
            'error': {
                'code': 'INVALID_PARAMS',
                'message': '请提供对比型号'
            }
        }), 400

    routers = Router.query.filter(Router.slug.in_(slugs)).all()

    if len(routers) != len(slugs):
        return jsonify({
            'error': {
                'code': 'NOT_FOUND',
                'message': '部分型号不存在'
            }
        }), 404

    conclusion = generate_comparison_conclusion(routers)

    return jsonify({
        'data': {
            'routers': [router.to_dict() for router in routers],
            'conclusion': conclusion
        }
    })

def generate_comparison_conclusion(routers):
    if len(routers) < 2:
        return None

    winner_by_price = min(routers, key=lambda r: r.price_cny or 999999)
    winner_by_cpu = max(routers, key=lambda r: r.cpu_score or 0)
    winner_by_signal = max(routers, key=lambda r: r.signal_score or 0)

    return {
        'best_value': winner_by_price.slug,
        'best_performance': winner_by_cpu.slug,
        'best_signal': winner_by_signal.slug,
        'summary': f"性价比推荐：{winner_by_price.model}，性能最强：{winner_by_cpu.model}，信号最佳：{winner_by_signal.model}"
    }
```

**Step 4: Register blueprint**

Add to `app/__init__.py`:
```python
    from app.api.compare import compare_bp
    app.register_blueprint(compare_bp, url_prefix='/api')
```

**Step 5: Run test to verify it passes**

Run: `cd backend && pytest tests/test_api_compare.py::test_compare_routers -v`
Expected: PASS

**Step 6: Commit**

```bash
git add backend/app/api/ backend/tests/
git commit -m ":sparkles: (compare api)"
```

---

### Task 1.7: Implement Meta Filters API

**Files:**
- Create: `backend/app/api/meta.py`
- Create: `backend/tests/test_api_meta.py`

**Step 1: Write failing test**

```python
# tests/test_api_meta.py
def test_get_filter_options(client):
    from app import db
    from app.models.router import Router

    router = Router(id='test', slug='test', brand='小米', model='AX3',
                   wifi_generation='WiFi6', cpu_model='IPQ6000')

    with client.application.app_context():
        db.session.add(router)
        db.session.commit()

    response = client.get('/api/meta/filters')
    assert response.status_code == 200
    data = response.get_json()
    assert 'brands' in data['data']
    assert '小米' in data['data']['brands']
```

**Step 2: Run test to verify it fails**

Run: `cd backend && pytest tests/test_api_meta.py::test_get_filter_options -v`
Expected: FAIL

**Step 3: Create meta blueprint**

```python
# app/api/meta.py
from flask import Blueprint, jsonify
from app.models.router import Router
from sqlalchemy import func

meta_bp = Blueprint('meta', __name__)

@meta_bp.route('/meta/filters', methods=['GET'])
def get_filter_options():
    brands = [row[0] for row in Router.query.with_entities(Router.brand).distinct().all()]
    cpu_models = [row[0] for row in Router.query.with_entities(Router.cpu_model).filter(
        Router.cpu_model.isnot(None)
    ).distinct().all()]

    price_range = Router.query.with_entities(
        func.min(Router.price_cny),
        func.max(Router.price_cny)
    ).first()

    return jsonify({
        'data': {
            'brands': sorted(brands),
            'cpu_models': sorted(cpu_models),
            'wifi_generations': ['WiFi5', 'WiFi6', 'WiFi6E', 'WiFi7'],
            'flashable_options': ['yes', 'no', 'unknown'],
            'price_range': {
                'min': price_range[0],
                'max': price_range[1]
            }
        }
    })
```

**Step 4: Register blueprint**

Add to `app/__init__.py`:
```python
    from app.api.meta import meta_bp
    app.register_blueprint(meta_bp, url_prefix='/api')
```

**Step 5: Run test to verify it passes**

Run: `cd backend && pytest tests/test_api_meta.py::test_get_filter_options -v`
Expected: PASS

**Step 6: Commit**

```bash
git add backend/app/api/ backend/tests/
git commit -m ":sparkles: (meta filters api)"
```

---

### Task 1.8: Configure Flask-Admin

**Files:**
- Create: `backend/app/admin/views.py`

**Step 1: Create admin view**

```python
# app/admin/views.py
from flask_admin.contrib.sqla import ModelView
from app.models.router import Router

class RouterView(ModelView):
    column_list = ['slug', 'brand', 'model', 'price_cny', 'wifi_generation', 'cpu_model', 'flashable']
    column_filters = ['brand', 'wifi_generation', 'flashable', 'cpu_model']
    column_searchable_list = ['model', 'brand', 'cpu_model']

    form_widget_args = {
        'specs': {'rows': 10},
        'features': {'rows': 5},
        'content': {'rows': 10},
        'commerce': {'rows': 5},
        'sources': {'rows': 5}
    }
```

**Step 2: Register admin view in app/__init__.py**

Add before `return app`:
```python
    from app.admin.views import RouterView
    from app.models.router import Router
    admin.add_view(RouterView(Router, db.session, name='路由器'))
```

**Step 3: Test admin interface**

Run: `cd backend && python run.py`
Visit: http://localhost:5000/admin
Expected: Flask-Admin interface with Router model

**Step 4: Commit**

```bash
git add backend/app/admin/
git commit -m ":sparkles: (flask-admin configuration)"
```

---

## Phase 2: Frontend Implementation (Agent B)

### Task 2.1: Setup Frontend Project Structure

**Files:**
- Create: `frontend/src/api/`
- Create: `frontend/src/components/`
- Create: `frontend/src/views/`
- Create: `frontend/src/stores/`
- Create: `frontend/src/router/`

**Step 1: Create directory structure**

```bash
cd frontend
mkdir -p src/{api,components,views,stores,router,composables}
```

**Step 2: Commit**

```bash
git add frontend/src/
git commit -m ":sparkles: (frontend directory structure)"
```

---

### Task 2.2: Create API Client

**Files:**
- Create: `frontend/src/api/client.ts`
- Create: `frontend/src/api/routers.ts`
- Create: `frontend/src/api/types.ts`

**Step 1: Create types**

```typescript
// src/api/types.ts
export interface Router {
  id: string
  slug: string
  brand: string
  model: string
  price_cny?: number
  wifi_generation?: string
  cpu_model?: string
  flashable?: string
  cpu_score?: number
  signal_score?: number
  specs?: any
  features?: any
  content?: {
    pros?: string[]
    cons?: string[]
    fit_for?: string[]
    not_fit_for?: string[]
    recommendation?: string
    risk_notes?: string[]
  }
  commerce?: {
    jd_url?: string
    affiliate_url?: string
    price_range?: string
  }
  sources?: any
  series?: string
  updated_at?: string
}

export interface PaginatedResponse<T> {
  data: T[]
  meta: {
    total: number
    page: number
    per_page: number
    pages: number
  }
}

export interface CompareResponse {
  data: {
    routers: Router[]
    conclusion: {
      best_value: string
      best_performance: string
      best_signal: string
      summary: string
    }
  }
}
```

**Step 2: Create API client**

```typescript
// src/api/client.ts
import axios from 'axios'

const apiClient = axios.create({
  baseURL: '/api',
  timeout: 5000
})

apiClient.interceptors.response.use(
  response => response.data,
  error => {
    const message = error.response?.data?.error?.message || '请求失败'
    return Promise.reject(new Error(message))
  }
)

export default apiClient
```

**Step 3: Create router API functions**

```typescript
// src/api/routers.ts
import apiClient from './client'
import type { Router, PaginatedResponse, CompareResponse } from './types'

export function getRouters(params?: any): Promise<PaginatedResponse<Router>> {
  return apiClient.get('/routers', { params })
}

export function getRouterDetail(slug: string): Promise<{ data: Router }> {
  return apiClient.get(`/routers/${slug}`)
}

export function getGeneralRanking(params?: { limit?: number }): Promise<{ data: Router[] }> {
  return apiClient.get('/rankings/general', { params })
}

export function getCPURanking(params?: { limit?: number }): Promise<{ data: Router[] }> {
  return apiClient.get('/rankings/cpu', { params })
}

export function getSignalRanking(params?: { limit?: number }): Promise<{ data: Router[] }> {
  return apiClient.get('/rankings/signal', { params })
}

export function compareRouters(slugs: string[]): Promise<CompareResponse> {
  return apiClient.get('/compare', { params: { slugs: slugs.join(',') } })
}

export function getFilterOptions(): Promise<{ data: any }> {
  return apiClient.get('/meta/filters')
}
```

**Step 4: Commit**

```bash
git add frontend/src/api/
git commit -m ":sparkles: (api client and types)"
```

---

### Task 2.3: Setup Vue Router

**Files:**
- Create: `frontend/src/router/index.ts`
- Modify: `frontend/src/main.ts`

**Step 1: Create router configuration**

```typescript
// src/router/index.ts
import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('../views/Home.vue')
  },
  {
    path: '/routers',
    name: 'RouterList',
    component: () => import('../views/RouterList.vue')
  },
  {
    path: '/routers/cpu',
    name: 'CPURanking',
    component: () => import('../views/CPURanking.vue')
  },
  {
    path: '/routers/signal',
    name: 'SignalRanking',
    component: () => import('../views/SignalRanking.vue')
  },
  {
    path: '/routers/:slug',
    name: 'RouterDetail',
    component: () => import('../views/RouterDetail.vue')
  },
  {
    path: '/compare',
    name: 'Compare',
    component: () => import('../views/Compare.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
```

**Step 2: Update main.ts**

```typescript
// src/main.ts
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import './style.css'

const app = createApp(App)
app.use(createPinia())
app.use(router)
app.mount('#app')
```

**Step 3: Update App.vue**

```vue
<!-- src/App.vue -->
<template>
  <div id="app">
    <router-view />
  </div>
</template>

<script setup lang="ts">
</script>
```

**Step 4: Commit**

```bash
git add frontend/src/
git commit -m ":sparkles: (vue router setup)"
```

---

### Task 2.4: Create Filter Store

**Files:**
- Create: `frontend/src/stores/filter.ts`

**Step 1: Create filter store**

```typescript
// src/stores/filter.ts
import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getFilterOptions } from '@/api/routers'

export const useFilterStore = defineStore('filter', () => {
  const filters = ref({
    brand: '',
    wifi_generation: '',
    flashable: '',
    cpu_model: '',
    min_price: null as number | null,
    max_price: null as number | null
  })

  const filterOptions = ref({
    brands: [] as string[],
    cpu_models: [] as string[],
    wifi_generations: ['WiFi5', 'WiFi6', 'WiFi6E', 'WiFi7'],
    flashable_options: ['yes', 'no', 'unknown'],
    price_range: {
      min: 0,
      max: 0
    }
  })

  async function loadFilterOptions() {
    try {
      const response = await getFilterOptions()
      filterOptions.value = { ...filterOptions.value, ...response.data }
    } catch (error) {
      console.error('Failed to load filter options:', error)
    }
  }

  function resetFilters() {
    filters.value = {
      brand: '',
      wifi_generation: '',
      flashable: '',
      cpu_model: '',
      min_price: null,
      max_price: null
    }
  }

  return {
    filters,
    filterOptions,
    loadFilterOptions,
    resetFilters
  }
})
```

**Step 2: Commit**

```bash
git add frontend/src/stores/
git commit -m ":sparkles: (filter store)"
```

---

### Task 2.5: Implement Pages with design-taste-frontend

**Note:** This task uses the @design-taste-frontend skill for UI/UX implementation.

**For each page (Home, RouterList, CPURanking, SignalRanking, RouterDetail, Compare):**

1. Create the view file
2. Use the design-taste-frontend skill to design the UI
3. Implement data fetching with API client
4. Handle loading and error states
5. Test the page in browser
6. Commit

**Example workflow for Home page:**

**Step 1: Create Home.vue skeleton**

```vue
<!-- src/views/Home.vue -->
<template>
  <div class="home">
    <!-- Use design-taste-frontend skill to design this -->
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getGeneralRanking } from '@/api/routers'
import type { Router } from '@/api/types'

const featuredRouters = ref<Router[]>([])

onMounted(async () => {
  const response = await getGeneralRanking({ limit: 6 })
  featuredRouters.value = response.data
})
</script>
```

**Step 2: Use design-taste-frontend skill**

Invoke: `@design-taste-frontend` with requirements from design doc

**Step 3: Test in browser**

Run: `cd frontend && npm run dev`
Visit: http://localhost:5173
Expected: Home page displays with featured routers

**Step 4: Commit**

```bash
git add frontend/src/views/Home.vue
git commit -m ":sparkles: (home page)"
```

**Repeat for all 6 pages.**

---

### Task 2.6: Create Reusable Components

**Files:**
- Create: `frontend/src/components/RouterCard.vue`
- Create: `frontend/src/components/FilterPanel.vue`
- Create: `frontend/src/components/ScoreBar.vue`
- Create: `frontend/src/components/BuyButton.vue`

**For each component:**

1. Create component file
2. Use design-taste-frontend skill for styling
3. Define props and emits
4. Test component
5. Commit

**Example RouterCard component:**

```vue
<!-- src/components/RouterCard.vue -->
<template>
  <div class="router-card">
    <h3>{{ router.brand }} {{ router.model }}</h3>
    <p class="price">¥{{ router.price_cny }}</p>
    <router-link :to="`/routers/${router.slug}`">查看详情</router-link>
    <BuyButton :commerce="router.commerce" />
  </div>
</template>

<script setup lang="ts">
import type { Router } from '@/api/types'
import BuyButton from './BuyButton.vue'

defineProps<{
  router: Router
}>()
</script>
```

**Use design-taste-frontend skill to style each component.**

---

## Phase 3: Integration & Testing

### Task 3.1: Configure Vite Proxy

**Files:**
- Modify: `frontend/vite.config.ts`

**Step 1: Add proxy configuration**

```typescript
// vite.config.ts
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true
      }
    }
  }
})
```

**Step 2: Test proxy**

Run: `cd backend && python run.py &`
Run: `cd frontend && npm run dev`
Visit: http://localhost:5173
Expected: Frontend can successfully call backend API

**Step 3: Commit**

```bash
git add frontend/vite.config.ts
git commit -m ":children_crossing: (vite proxy configuration)"
```

---

### Task 3.2: End-to-End Testing

**Files:**
- Test all user flows

**Step 1: Test home page**

- Visit home page
- Verify featured routers display
- Verify quick links work
- Verify buy buttons have correct links

**Step 2: Test router list**

- Visit /routers
- Test filter by brand
- Test filter by WiFi generation
- Test sorting
- Test pagination

**Step 3: Test rankings**

- Visit CPU ranking
- Verify sorted by cpu_score
- Visit Signal ranking
- Verify sorted by signal_score

**Step 4: Test detail page**

- Click router card
- Verify all sections display
- Verify buy button works
- Verify sources display

**Step 5: Test compare page**

- Select 2-3 routers
- Verify comparison table
- Verify conclusion displays
- Test buy links

**Step 6: Document issues**

Create `docs/integration-issues.md` if any issues found.

---

## Phase 4: Data Population

### Task 4.1: Create Seed Data

**Files:**
- Create: `backend/seeds/routers_basic.json`
- Create: `backend/seeds/seed_db.py`

**Step 1: Create seed data JSON**

Create JSON file with 20-30 router entries following the schema.

**Step 2: Create seed script**

```python
# seeds/seed_db.py
import json
from app import create_app, db
from app.models.router import Router

def seed_database():
    app = create_app()
    with app.app_context():
        with open('seeds/routers_basic.json', 'r', encoding='utf-8') as f:
            routers_data = json.load(f)

        for router_data in routers_data:
            router = Router(**router_data)
            db.session.add(router)

        db.session.commit()
        print(f"Seeded {len(routers_data)} routers")

if __name__ == '__main__':
    seed_database()
```

**Step 3: Run seed script**

Run: `cd backend && python seeds/seed_db.py`
Expected: Database populated with test data

**Step 4: Verify in admin**

Visit: http://localhost:5000/admin
Expected: All seeded routers visible

**Step 5: Commit**

```bash
git add backend/seeds/
git commit -m ":sparkles: (seed data and script)"
```

---

### Task 4.2: Enhance Data via Flask-Admin

**Manual Task:**

**Step 1: Access Flask-Admin**

Visit: http://localhost:5000/admin

**Step 2: Edit each router**

For each seeded router:
- Add detailed specs
- Add features (flashable, mesh, scenes)
- Add content (pros, cons, fit_for, recommendation)
- Add commerce links (jd_url, affiliate_url)
- Add sources

**Step 3: Verify frontend**

Refresh frontend pages and verify all data displays correctly.

---

## Phase 5: Documentation & Delivery

### Task 5.1: Create README

**Files:**
- Create: `README.md`

**Step 1: Write comprehensive README**

Include:
- Project overview
- Tech stack
- Installation instructions (backend + frontend)
- Running the application
- API documentation link
- Data maintenance instructions

**Step 2: Commit**

```bash
git add README.md
git commit -m ":pencil: (readme documentation)"
```

---

### Task 5.2: Create Data Maintenance Guide

**Files:**
- Create: `docs/data-maintenance.md`

**Step 1: Write maintenance guide**

Include:
- How to add new routers
- How to update router information
- How to manage affiliate links
- Database backup procedures

**Step 2: Commit**

```bash
git add docs/
git commit -m ":pencil: (data maintenance guide)"
```

---

### Task 5.3: Final Testing

**Step 1: Run all backend tests**

Run: `cd backend && pytest --cov=app tests/`
Expected: >80% coverage, all tests pass

**Step 2: Run frontend type check**

Run: `cd frontend && npm run type-check`
Expected: No errors

**Step 3: Manual smoke test**

Test all major user flows:
- Home → List → Detail → Buy
- Home → Ranking → Detail
- Compare 2-3 routers

**Step 4: Document final state**

Update `docs/plans/2026-03-13-hardware-ladder-design.md` with any final notes.

---

## Summary

This implementation plan provides:
- ✅ Bite-sized tasks (2-5 minutes each)
- ✅ TDD approach for all backend logic
- ✅ Clear file paths and complete code
- ✅ Parallel development strategy for agents
- ✅ Use of design-taste-frontend skill for UI
- ✅ Comprehensive testing strategy
- ✅ Clear delivery milestones

**Estimated timeline:**
- Phase 0: 2 days
- Phase 1: 3 days (Agent A)
- Phase 2: 3 days (Agent B, parallel)
- Phase 3: 2 days
- Phase 4: 1 day
- Phase 5: 1 day

**Total: ~10-12 days for complete Phase 1 delivery**