"""One-off migration: blog posts become title + HTML body + keywords; adds site settings tables.

Usage: python scripts/migrate_blog_settings.py  (then python -m app.cli init-db)
Refuses to run if the old posts table still holds articles.
"""

from sqlalchemy import inspect, text

from app.core.config import get_settings
from app.db.session import build_engine


def main() -> None:
    engine = build_engine(get_settings())
    tables = set(inspect(engine).get_table_names())
    with engine.begin() as connection:
        if "post_categories" in tables:
            existing = (
                connection.scalar(text("SELECT COUNT(*) FROM posts")) if "posts" in tables else 0
            )
            if existing:
                raise SystemExit(f"Aborting: posts table has {existing} rows to migrate manually.")
            connection.execute(text("DROP TABLE IF EXISTS posts"))
            connection.execute(text("DROP TABLE IF EXISTS post_categories"))
            print("Dropped legacy posts and post_categories tables.")
        else:
            print("Nothing to migrate.")


if __name__ == "__main__":
    main()
