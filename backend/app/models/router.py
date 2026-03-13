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
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        comment='更新时间'
    )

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
            'flashable': self.flashable or 'unknown',
            'cpu_score': self.cpu_score or 0,
            'signal_score': self.signal_score or 0,
            'specs': self.specs or {},
            'features': self.features or {},
            'content': self.content or {'pros': [], 'cons': []},
            'commerce': commerce_data,
            'sources': self.sources or {},
            'series': self.series,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
