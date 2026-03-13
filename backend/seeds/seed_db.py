import json
import sys
import os

# Add the backend directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models.router import Router


def seed_database(clear_existing=False):
    app = create_app()
    seeds_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(seeds_dir, 'routers_basic.json')

    with app.app_context():
        if clear_existing:
            Router.query.delete()
            db.session.commit()
            print("Cleared existing routers.")

        with open(json_path, 'r', encoding='utf-8') as f:
            routers_data = json.load(f)

        added = 0
        skipped = 0
        for data in routers_data:
            existing = Router.query.get(data['id'])
            if existing:
                skipped += 1
                continue
            router = Router(**data)
            db.session.add(router)
            added += 1

        db.session.commit()
        print(f"✅ Seeded {added} routers (skipped {skipped} existing)")


if __name__ == '__main__':
    clear = '--clear' in sys.argv
    seed_database(clear_existing=clear)
