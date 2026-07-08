"""
database.py - 数据库连接与Session管理

设计思路：
- 使用 SQLAlchemy 2.0 的异步风格（AsyncSession）
- 每次请求独立Session，请求结束后自动关闭
- 连接池配置：最大连接数50，空闲时保持5个连接
"""
import yaml
from pathlib import Path
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.pool import QueuePool

# ── 加载配置 ──────────────────────────────────────────
CONFIG_PATH = Path(__file__).parent / "config.yaml"
with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)

db_cfg = config["database"]

# ── 构建连接URL ────────────────────────────────────────
DATABASE_URL = (
    f"mysql+pymysql://{db_cfg['username']}:{db_cfg['password']}"
    f"@{db_cfg['host']}:{db_cfg['port']}/{db_cfg['name']}"
    f"?charset=utf8mb4"
)

# ── Engine & Session ────────────────────────────────────
engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,          # 初始连接数
    max_overflow=40,      # 最多额外40个连接
    pool_recycle=3600,    # 1小时回收连接，避免MySQL 8小时超时问题
    pool_pre_ping=True,   # 每次取连接前先ping，确保连接有效
    echo=False,           # True=打印SQL，方便调试
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()


# ── 数据库初始化函数 ────────────────────────────────────
def init_database():
    """创建数据库（如果不存在）并建表"""
    # 先用root连接不带数据库名，创建数据库
    root_url = (
        f"mysql+pymysql://{db_cfg['username']}:{db_cfg['password']}"
        f"@{db_cfg['host']}:{db_cfg['port']}/"
    )
    temp_engine = create_engine(root_url)
    with temp_engine.connect() as conn:
        conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {db_cfg['name']} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
        conn.commit()
    temp_engine.dispose()

    # 再建表
    Base.metadata.create_all(bind=engine)
    print(f"[OK] Database {db_cfg['name']} initialized")


def get_db():
    """FastAPI依赖：每个请求一个Session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
