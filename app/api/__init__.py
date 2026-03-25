from app.api.brands import brands_bp
from app.api.cpus import cpus_bp
from app.api.docs import docs_bp
from app.api.ingestion import ingestion_bp
from app.api.meta import meta_bp
from app.api.rankings import rankings_bp
from app.api.routers import routers_bp

__all__ = ["brands_bp", "cpus_bp", "docs_bp", "ingestion_bp", "meta_bp", "rankings_bp", "routers_bp"]
