from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(32), unique=True, nullable=False, index=True)
    email = db.Column(db.String(64), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    avatar = db.Column(db.String(256), default='')
    bio = db.Column(db.String(128), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    reviews = db.relationship('Review', back_populates='author', lazy='dynamic')
    favorites = db.relationship('Favorite', back_populates='user', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Spot(db.Model):
    __tablename__ = 'spots'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), nullable=False)
    description = db.Column(db.Text, nullable=False)
    address = db.Column(db.String(256), nullable=False)
    category = db.Column(db.String(32), nullable=False, default='其他')
    user_image = db.Column(db.String(256), default='')    # 用户上传图片文件名
    images = db.Column(db.Text, default='')  # 逗号分隔的图片 URL 列表
    rating = db.Column(db.Float, default=0.0)
    price = db.Column(db.Integer, default=0)       # 人均消费（元），0=未知
    tags = db.Column(db.String(128), default='')    # 逗号分隔：夜宵,隐藏小店,citywalk
    suitable_time = db.Column(db.String(16), default='全天')  # 白天/晚上/全天
    mood = db.Column(db.String(64), default='')     # 逗号分隔：约会,散心,朋友聚会
    distance = db.Column(db.String(32), default='') # 距武大描述：如"距武大 2.1km"
    recommend = db.Column(db.String(96), default='') # 一句推荐语
    latitude = db.Column(db.Float, default=0.0)
    longitude = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    reviews = db.relationship('Review', back_populates='spot', lazy='dynamic')
    favorites = db.relationship('Favorite', back_populates='spot', lazy='dynamic')

    def image_list(self):
        return [url.strip() for url in self.images.split(',') if url.strip()]

    def tag_list(self):
        return [t.strip() for t in self.tags.split(',') if t.strip()]

    @property
    def cover_image(self):
        if self.user_image:
            return '/static/uploads/' + self.user_image
        images = self.image_list()
        return images[0] if images else ''

    @property
    def has_user_image(self):
        return bool(self.user_image)

    @property
    def review_count(self):
        return self.reviews.count()

    @property
    def favorite_count(self):
        return self.favorites.count()

    def update_rating(self):
        reviews = self.reviews.all()
        if reviews:
            self.rating = round(sum(r.rating for r in reviews) / len(reviews), 1)
        else:
            self.rating = 0.0
        db.session.commit()


class Review(db.Model):
    __tablename__ = 'reviews'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    spot_id = db.Column(db.Integer, db.ForeignKey('spots.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    rating = db.Column(db.Integer, nullable=False, default=5)  # 1–5
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    author = db.relationship('User', back_populates='reviews')
    spot = db.relationship('Spot', back_populates='reviews')


class Favorite(db.Model):
    __tablename__ = 'favorites'
    __table_args__ = (
        db.UniqueConstraint('user_id', 'spot_id', name='uq_user_spot_fav'),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    spot_id = db.Column(db.Integer, db.ForeignKey('spots.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', back_populates='favorites')
    spot = db.relationship('Spot', back_populates='favorites')
