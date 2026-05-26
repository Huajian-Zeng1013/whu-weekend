import os
from flask import (
    Flask, render_template, request, redirect, url_for,
    flash, jsonify
)
from flask_login import (
    LoginManager, login_user, logout_user,
    login_required, current_user
)
from werkzeug.utils import secure_filename

from config import Config
from models import db, User, Spot, Review, Favorite


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    login_manager.login_message = '请先登录后再操作'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # ── Context Processor ──────────────────────────────────────────────
    @app.context_processor
    def inject_now():
        return {'now': __import__('datetime').datetime.utcnow}

    # ── 首页 ───────────────────────────────────────────────────────────
    @app.route('/')
    def index():
        query = request.args.get('q', '').strip()
        category = request.args.get('category', '').strip()

        spots = Spot.query
        if query:
            spots = spots.filter(
                Spot.name.contains(query) |
                Spot.description.contains(query) |
                Spot.address.contains(query)
            )
        if category:
            spots = spots.filter(Spot.category == category)

        spots = spots.order_by(Spot.created_at.desc()).all()

        categories = (
            db.session.query(Spot.category)
            .distinct()
            .order_by(Spot.category)
            .all()
        )
        categories = [c[0] for c in categories]

        # ── 推荐模块 ──────────────────────────────────────────────────
        recmd = {}
        recmd['today'] = Spot.query.order_by(Spot.rating.desc()).limit(6).all()
        recmd['hidden'] = Spot.query.filter(Spot.tags.contains('隐藏')).limit(4).all()
        recmd['night'] = Spot.query.filter(Spot.suitable_time.contains('晚上')).limit(4).all()
        recmd['cheap'] = Spot.query.filter(Spot.price > 0, Spot.price <= 50).limit(4).all()
        recmd['couple'] = Spot.query.filter(Spot.mood.contains('约会')).limit(4).all()
        recmd['solo'] = Spot.query.filter(
            Spot.mood.contains('独自') | Spot.mood.contains('散心')
        ).limit(4).all()
        recmd['citywalk'] = Spot.query.filter(Spot.tags.contains('citywalk')).limit(4).all()
        recmd['hot'] = Spot.query.filter(Spot.tags.contains('打卡')).limit(4).all()

        return render_template(
            'index.html',
            spots=spots,
            query=query,
            current_category=category,
            categories=categories,
            recmd=recmd,
        )

    @app.route('/search')
    def search():
        return redirect(url_for('index', q=request.args.get('q', '')))

    # ── 用户系统 ───────────────────────────────────────────────────────
    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for('index'))

        if request.method == 'POST':
            username = request.form.get('username', '').strip()
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '')
            confirm = request.form.get('confirm', '')

            if not username or not email or not password:
                flash('请填写所有字段', 'danger')
                return render_template('register.html')

            if password != confirm:
                flash('两次密码输入不一致', 'danger')
                return render_template('register.html')

            if len(username) < 2 or len(username) > 32:
                flash('用户名长度需在 2–32 个字符之间', 'danger')
                return render_template('register.html')

            if len(password) < 6:
                flash('密码长度至少 6 位', 'danger')
                return render_template('register.html')

            if User.query.filter_by(username=username).first():
                flash('用户名已存在', 'danger')
                return render_template('register.html')

            if User.query.filter_by(email=email).first():
                flash('邮箱已被注册', 'danger')
                return render_template('register.html')

            user = User(username=username, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()

            flash('注册成功，欢迎加入！', 'success')
            login_user(user)
            return redirect(url_for('index'))

        return render_template('register.html')

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('index'))

        if request.method == 'POST':
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '')

            user = User.query.filter_by(username=username).first()
            if user is None or not user.check_password(password):
                flash('用户名或密码错误', 'danger')
                return render_template('login.html')

            login_user(user)
            next_page = request.args.get('next')
            flash(f'欢迎回来，{user.username}！', 'success')
            return redirect(next_page or url_for('index'))

        return render_template('login.html')

    @app.route('/logout')
    def logout():
        logout_user()
        flash('已退出登录', 'info')
        return redirect(url_for('index'))

    # ── 地点详情 ───────────────────────────────────────────────────────
    @app.route('/spot/<int:spot_id>')
    def spot_detail(spot_id):
        spot = Spot.query.get_or_404(spot_id)
        reviews = spot.reviews.order_by(Review.created_at.desc()).all()

        is_favorited = False
        if current_user.is_authenticated:
            is_favorited = Favorite.query.filter_by(
                user_id=current_user.id, spot_id=spot.id
            ).first() is not None

        return render_template(
            'spot.html',
            spot=spot,
            reviews=reviews,
            is_favorited=is_favorited,
        )

    # ── 图片上传 ──────────────────────────────────────────────────────
    UPLOAD_FOLDER = os.path.join(app.root_path, 'static', 'uploads')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5MB

    def allowed_file(filename):
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

    @app.route('/spot/<int:spot_id>/upload-image', methods=['POST'])
    @login_required
    def upload_image(spot_id):
        spot = Spot.query.get_or_404(spot_id)
        file = request.files.get('image')

        if not file or not file.filename:
            flash('请选择要上传的图片', 'danger')
            return redirect(url_for('spot_detail', spot_id=spot.id))

        if not allowed_file(file.filename):
            flash('只支持 PNG、JPG、JPEG、GIF、WebP 格式的图片', 'danger')
            return redirect(url_for('spot_detail', spot_id=spot.id))

        # 检查文件大小
        file.seek(0, os.SEEK_END)
        size = file.tell()
        file.seek(0)
        if size > MAX_IMAGE_SIZE:
            flash('图片大小不能超过 5MB', 'danger')
            return redirect(url_for('spot_detail', spot_id=spot.id))

        # 安全文件名 + 防碰撞前缀
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        original_name = secure_filename(file.filename)
        filename = f'spot_{spot_id}_{original_name}'
        save_path = os.path.join(UPLOAD_FOLDER, filename)

        # 避免重名
        counter = 1
        while os.path.exists(save_path):
            name, ext = os.path.splitext(filename)
            filename = f'{name}_{counter}{ext}'
            save_path = os.path.join(UPLOAD_FOLDER, filename)
            counter += 1

        file.save(save_path)
        spot.user_image = filename
        db.session.commit()

        flash('图片上传成功！', 'success')
        return redirect(url_for('spot_detail', spot_id=spot.id))

    # ── 收藏 ───────────────────────────────────────────────────────────
    @app.route('/spot/<int:spot_id>/favorite', methods=['POST'])
    @login_required
    def toggle_favorite(spot_id):
        spot = Spot.query.get_or_404(spot_id)
        fav = Favorite.query.filter_by(
            user_id=current_user.id, spot_id=spot.id
        ).first()

        if fav:
            db.session.delete(fav)
            db.session.commit()
            return jsonify({'status': 'unfavorited', 'message': '已取消收藏'})
        else:
            fav = Favorite(user_id=current_user.id, spot_id=spot.id)
            db.session.add(fav)
            db.session.commit()
            return jsonify({'status': 'favorited', 'message': '已收藏'})

    # ── 点评 ───────────────────────────────────────────────────────────
    @app.route('/spot/<int:spot_id>/review', methods=['POST'])
    @login_required
    def submit_review(spot_id):
        spot = Spot.query.get_or_404(spot_id)
        content = request.form.get('content', '').strip()
        try:
            rating = int(request.form.get('rating', 5))
            rating = max(1, min(rating, 5))
        except (ValueError, TypeError):
            rating = 5

        if not content:
            flash('点评内容不能为空', 'danger')
            return redirect(url_for('spot_detail', spot_id=spot.id))

        review = Review(
            user_id=current_user.id,
            spot_id=spot.id,
            content=content,
            rating=rating,
        )
        db.session.add(review)
        db.session.commit()
        spot.update_rating()

        flash('点评发表成功！', 'success')
        return redirect(url_for('spot_detail', spot_id=spot.id))

    # ── 我的收藏 ──────────────────────────────────────────────────────
    @app.route('/my-favorites')
    @login_required
    def my_favorites():
        favorites = Favorite.query.filter_by(user_id=current_user.id)\
            .order_by(Favorite.created_at.desc()).all()
        spots = [fav.spot for fav in favorites if fav.spot]
        return render_template('index.html', spots=spots, is_favorites_page=True)

    return app


def ensure_instance():
    """确保 instance 目录存在（新克隆项目时没有该目录）"""
    os.makedirs(os.path.join(os.path.dirname(__file__), 'instance'), exist_ok=True)


if __name__ == '__main__':
    ensure_instance()
    app = create_app()
    with app.app_context():
        db.create_all()
    app.run(debug=True)
