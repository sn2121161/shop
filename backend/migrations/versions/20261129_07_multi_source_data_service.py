"""Publish the multi-source data collection service."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import insert

revision = "20261129_07"
down_revision = "20261128_06"
branch_labels = None
depends_on = None

NAME = "多源数据采集与整合服务"
TAGLINE = "扩展到网页、API 和数据文件，支持历史补采与多来源汇总"
COVER = "/images/multi-source-data-cover.webp"
SCOPE = (
    "数据来源：按约定从网页、公开或经授权的 API、开放数据集和用户提供的文件获取数据。",
    "历史补采：按约定时间区间分批采集，记录实际覆盖日期和无法补齐的区段。",
    "字段整合：将来源不同的字段映射到约定格式，统一日期和基础编码，并保留来源标识及采集时间。",
    "批次核验：核对记录数量和关键字段，标记重复记录、缺失情况与采集失败项。",
    "采集概览：可附记录量或时间覆盖等简单图表，便于核对交付批次。",
    "交付材料：提供汇总数据、来源和字段清单、采集与整合脚本及运行说明。",
)


def upgrade():
    products = sa.table(
        "products",
        sa.column("id"), sa.column("name"), sa.column("price"), sa.column("tagline"),
        sa.column("story"), sa.column("image_path"), sa.column("status"),
        schema="shop",
    )
    inventory = sa.table("inventory", sa.column("product_id"), sa.column("quantity"), schema="shop")
    connection = op.get_bind()
    statement = insert(products).values(
        name=NAME, price=3000, tagline=TAGLINE, story="\n".join(SCOPE), image_path=COVER, status="listed",
    )
    product_id = connection.execute(
        statement.on_conflict_do_update(
            index_elements=[products.c.name],
            set_={
                "price": statement.excluded.price,
                "tagline": statement.excluded.tagline,
                "story": statement.excluded.story,
                "image_path": statement.excluded.image_path,
            },
        ).returning(products.c.id)
    ).scalar_one()
    connection.execute(
        insert(inventory).values(product_id=product_id, quantity=12).on_conflict_do_nothing(),
    )


def downgrade():
    # The catalog row may already be linked to carts and customer comments.
    pass
