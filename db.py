from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from settings import settings

# Create database engine
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Product(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    ali_id = Column(String, unique=True, index=True)
    category_id = Column(String, index=True)
    title = Column(Text)
    price = Column(Float)
    original_price = Column(Float)
    discount = Column(Float)
    image_url = Column(Text)
    aff_link = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_available = Column(Boolean, default=True)

class Post(Base):
    __tablename__ = "posts"
    
    id = Column(Integer, primary_key=True, index=True)
    ali_id = Column(String, index=True)
    category = Column(String, index=True)
    variant = Column(String)  # 'A' or 'B'
    caption = Column(Text)
    clicks = Column(Integer, default=0)
    views = Column(Integer, default=0)
    posted_at = Column(DateTime, default=datetime.utcnow)
    group_id = Column(String, index=True)
    message_id = Column(Integer)

class Performance(Base):
    __tablename__ = "performance"
    
    id = Column(Integer, primary_key=True, index=True)
    category = Column(String, index=True)
    variant = Column(String)
    total_clicks = Column(Integer, default=0)
    total_views = Column(Integer, default=0)
    ctr = Column(Float, default=0.0)
    date = Column(DateTime, default=datetime.utcnow)

def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)

def add_product(db, ali_id, category_id, title, price, original_price, discount, image_url, aff_link):
    """Add or update product in database"""
    product = db.query(Product).filter(Product.ali_id == ali_id).first()
    if product:
        # Update existing product
        product.title = title
        product.price = price
        product.original_price = original_price
        product.discount = discount
        product.image_url = image_url
        product.aff_link = aff_link
        product.is_available = True
    else:
        # Create new product
        product = Product(
            ali_id=ali_id,
            category_id=category_id,
            title=title,
            price=price,
            original_price=original_price,
            discount=discount,
            image_url=image_url,
            aff_link=aff_link
        )
        db.add(product)
    
    db.commit()
    return product

def add_post(db, ali_id, category, variant, caption, group_id, message_id):
    """Add new post to database"""
    post = Post(
        ali_id=ali_id,
        category=category,
        variant=variant,
        caption=caption,
        group_id=group_id,
        message_id=message_id
    )
    db.add(post)
    db.commit()
    return post

def update_post_stats(db, message_id, clicks=None, views=None):
    """Update post statistics"""
    post = db.query(Post).filter(Post.message_id == message_id).first()
    if post:
        if clicks is not None:
            post.clicks = clicks
        if views is not None:
            post.views = views
        db.commit()
    return post

def get_best_performing_variant(db, category):
    """Get the best performing variant for a category"""
    performance = db.query(Performance).filter(
        Performance.category == category
    ).order_by(Performance.ctr.desc()).first()
    
    return performance.variant if performance else 'A'

def get_recently_posted_products(db, category, days=7):
    """Get products that were posted recently in this category"""
    from sqlalchemy import and_
    from datetime import datetime, timedelta
    
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    recent_posts = db.query(Post).filter(
        and_(
            Post.category == category,
            Post.posted_at >= cutoff_date
        )
    ).all()
    
    return [post.ali_id for post in recent_posts]

def get_all_posted_products(db, category=None):
    """Get all products that were ever posted (optionally filtered by category)"""
    query = db.query(Post.ali_id).distinct()
    if category:
        query = query.filter(Post.category == category)
    
    return [post.ali_id for post in query.all()]



def filter_new_products(products, posted_product_ids):
    """Filter out products that have already been posted"""
    return [
        product for product in products 
        if product.get('ali_id') not in posted_product_ids
    ] 