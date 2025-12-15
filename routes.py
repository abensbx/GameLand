from flask import redirect, request, flash, render_template, session, url_for
from flask_login import login_user, login_required, logout_user, current_user
from flask_admin import Admin
from flask_admin.contrib.sqla import ModelView
from flask_admin.contrib import sqla
from sqlalchemy.sql import func
from werkzeug.security import check_password_hash, generate_password_hash

from app import create_app, db, login_manager
from models import User, Profiles, Games, Comments, KeyGames, Reviews, Achievements, AchievementsList

from datetime import datetime, date
import random


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

app = create_app()

class MyModelView(sqla.ModelView):
    def is_accessible(self):
        return current_user.is_authenticated and User.query.get(current_user.id).email == 'admin@gameland.ru'
    

admin = Admin(app, name='My Admin', template_mode='bootstrap4')
admin.add_view(MyModelView(User, db.session))
admin.add_view(MyModelView(Profiles, db.session))
admin.add_view(MyModelView(Games, db.session))
admin.add_view(MyModelView(Comments, db.session))
admin.add_view(MyModelView(KeyGames, db.session))
admin.add_view(MyModelView(Reviews, db.session))
admin.add_view(MyModelView(Achievements, db.session))
admin.add_view(MyModelView(AchievementsList, db.session))


@app.route("/")
def home_page():
    print(current_user.is_authenticated)
    games = []
    games_for_carousel = list()
    group_1 = list()
    group_2 = list()
    group_3 = list()
    # db.session.add(Achievements(title='С Подключением!💙', description='Зарегистрироваться на GAMELAND🦁', category='av', foto_card='achieve1.jpg', reward_foto='ava10.jpg'))
    # db.session.commit()
    # print('COMPLETED!')
    with open('keys.txt', 'r') as file:
        for line in file:
            split_line = line.split()
            key = KeyGames.query.filter_by(key_game=split_line[0]).first()

            if key:
                pass

            else:
                try:
                    game = Games.query.get(int(split_line[1]))
                    db.session.add(KeyGames(key_game=split_line[0], game_id=game.id))
                    db.session.commit()

                except:
                    pass
    

    while len(games) < 25:
        game = Games.query.order_by(func.random()).first()
        if game in games:
            pass
        else:
            games.append(game)


    for i in range(24, 19, -1):
        group_1.append(games[i])
        games.pop(i)
    
    for i in range(19, 14, -1):
        group_2.append(games[i])
        games.pop(i)

    for i in range(14, 9, -1):
        group_3.append(games[i])
        games.pop(i)

    games_for_carousel.append(group_1)
    games_for_carousel.append(group_2)
    games_for_carousel.append(group_3)
    
    return render_template("index.html", games=games, games_for_carousel=games_for_carousel)


@app.route("/auth", methods=['POST', 'GET'])
def register_page():
    if request.method == 'POST':
        check = request.form.get('check-form')

        if check == 'register':
            email = request.form.get('email')
            password1 = request.form.get('password1')
            password2 = request.form.get('password2')

            if User.query.filter_by(email=email).first():
                flash('Email уже используется', 'fail_flash')
            
            else:
                if password1 == password2:
                    hash = generate_password_hash(password1)
                    new_user = User(email=email, password=hash)

                    try:
                        db.session.add(new_user)
                        db.session.flush()
                        
                        profile = Profiles(nickname=f'User #{new_user.id}', avatarka='unlog.jpg', bg_profile='bg2.jpg',
                                           count_comment=0, count_achievement=1, count_game_buy=0, count_feedback=0, user_id=new_user.id)
                        db.session.add(profile)
                        db.session.flush()

                        achieve = AchievementsList(profile_id=profile.id, achievement_id=Achievements.query.get(1).id)
                        db.session.add(achieve)
                        
                        db.session.commit()
                        flash('Успешная регистрация', 'success_flash')

                    except:
                        db.session.rollback()
                        flash('Произошла ошибка, пожалуйста повторите попытку', 'fail_flash')

                else:
                    flash('Пароли не совпадают', 'fail_flash')
        
        elif check == 'authentication':
            email = request.form.get('email-auth')
            password = request.form.get('password')
            remember_me = request.form.get('remember_me')

            profile = User.query.filter_by(email=email).first()

            if profile:
                if check_password_hash(profile.password, password):
                    remember_me = (True if remember_me == 'on' else False)
                    login_user(profile, remember_me)
                    flash("Успешная авторизация", 'success_flash')
                    session.permanent = True
                    session['userAvatarka'] = profile.profile.avatarka
                    return redirect(f'/profile/{profile.id}')

                else:
                    flash("Пароль неверный", 'fail_flash')

            else:
                flash("Пользователь не найден", 'fail_flash')
            
    return render_template("register.html")


@app.route("/catalog/<string:game_name>", methods=['POST', 'GET'])
def catalog_page(game_name):
    filter_game = '' if game_name == 'all' else game_name.replace('-', ' ')
    games = Games.query.filter(Games.name.like(f'%{filter_game}%')).all()

    if request.method == 'POST':
        min = request.form.get('min')
        max = request.form.get('max')
        select = request.form.get('select-catalog')
        developer = request.form.get('developer')

        if min == '':
            min = 0

        if max == '':
            max == 9999
        
        if select == 'alphabetical_order':
            games = Games.query.filter(Games.developers.like(f'%{developer}%'), Games.name.like(f'%{filter_game}%'),
                                       min < Games.price, Games.price < max).order_by(Games.name.asc()).all()

        elif select == 'reverse_alphabetical_order':
            games = Games.query.filter(Games.developers.like(f'%{developer}%'), Games.name.like(f'%{filter_game}%'),
                                       min < Games.price, Games.price < max).order_by(Games.name.desc()).all()

        elif select == 'release_date_new':
            games = Games.query.filter(Games.developers.like(f'%{developer}%'), Games.name.like(f'%{filter_game}%'),
                                       min < Games.price, Games.price < max).order_by(Games.release_date.desc()).all()

        elif select == 'release_date_old':
            games = Games.query.filter(Games.developers.like(f'%{developer}%'), Games.name.like(f'%{filter_game}%'),
                                       min < Games.price, Games.price < max).order_by(Games.release_date.asc()).all()

        elif select == 'inexpensive':
            games = Games.query.filter(Games.developers.like(f'%{developer}%'), Games.name.like(f'%{filter_game}%'),
                                       min < Games.price, Games.price < max).order_by(Games.price.desc()).all()

        elif select == 'expensive':
            games = Games.query.filter(Games.developers.like(f'%{developer}%'), Games.name.like(f'%{filter_game}%'),
                                       min < Games.price, Games.price < max).order_by(Games.price.asc()).all()
            
        return render_template("catalog.html", games=games, min=min, max=max, developer=developer, select=select, game_name=game_name)
            
    return render_template("catalog.html", games=games, game_name=game_name)


@app.route('/search', methods=['POST', 'GET'])
def search_games():
    if request.method == 'POST':
        return redirect(url_for('catalog_page', game_name=request.form.get('search-game').replace(' ', '-')))
    
    return redirect(url_for('home_page'))


@app.route("/game/<string:game>", methods=['POST', 'GET'])
def game_page(game):
    game = Games.query.filter_by(name=game.replace('-', ' ')).first()

    if not game:
        return redirect(url_for('home_page'))

    genre = game.genres.replace(',', '').split()
    game_similar = []

    for g in genre:
        similar = Games.query.filter(Games.genres.like(f'%{g}%')).order_by(func.random())
        for gam in similar:
            if len(game_similar) >= 5:
                break

            if gam == game:
                pass
            else:
                game_similar.append(gam)


    if game.reviews:
        rating_list = [es.estimation for es in game.reviews]
        rating = "{:.1f}".format(sum(rating_list) / len(rating_list))

    else:
        rating = None


    if request.method == 'POST':
        check_for_form = request.form.get('check-rew-or-com')
        
        if current_user.is_authenticated:
            profile = Profiles.query.filter_by(user_id=current_user.id).first()

            if check_for_form == 'comment':
                if not list(Comments.query.filter_by(text=request.form.get('comment-textarea'), profile_id=current_user.id, game_id=game.id)):
                    try:
                        comment = Comments(text=request.form.get('comment-textarea'), game_id=game.id, profile_id=profile.id)
                        db.session.add(comment)
                        db.session.flush()
                        profile.count_comment += 1

                        if str(profile.count_comment) == '1':
                            achieve = AchievementsList(profile_id=profile.id, achievement_id=Achievements.query.get(3).id)
                            profile.count_achievement += 1
                            db.session.add(achieve)

                        db.session.commit()
                        flash('Комментарий оставлен', 'success_flash')
                    
                    except:
                        db.session.rollback()
                        flash('Произошла ошибка, пожалуйста повторите попытку', 'fail_flash')
                        
                
            elif check_for_form == 'review' and current_user.is_authenticated:
                if not list(Reviews.query.filter_by(profile_id = current_user.id, game_id=game.id)):
                    if list(KeyGames.query.filter_by(validity=True, game_id=game.id, profile_id=profile.id)):
                        try:
                            review = Reviews(text=request.form.get('review-textarea'), estimation=request.form.get('reviews-radio'),
                                            profile_id=current_user.id, game_id=game.id)
                            db.session.add(review)
                            db.session.flush()
                            profile.count_feedback += 1

                            if str(profile.count_feedback) == '1':
                                achieve = AchievementsList(profile_id=profile.id, achievement_id=Achievements.query.get(6).id)
                                profile.count_achievement += 1
                                db.session.add(achieve)
                            
                            db.session.commit()
                            flash('Отзыв оставлен', 'success_flash')
                        
                        except:
                            db.session.rollback()
                            flash('Произошла ошибка, пожалуйста повторите попытку', 'fail_flash')
                        
                    else:
                        flash('Игра не куплена', 'fail_flash')
                
                else:
                    flash('Вы уже оставляли отзыв', 'fail_flash')
    
        else:
            flash('Авторизуйтесь', 'fail_flash')
         
    return render_template('game_page.html', game=game, game_similar=set(game_similar), 
                           availability=True if list(KeyGames.query.filter_by(validity=False, game_id=game.id)) else False, rating=rating)


@app.route("/profile/<int:id>")
def profile_page(id):
    try:
        user = User.query.get(id)
        delta_day = (date(datetime.now().year, datetime.now().month, datetime.now().day + 1) - date(user.date.year, user.date.month, user.date.day)).days
    
    except:
        if current_user.is_authenticated:
            return redirect(url_for('profile_page', id=current_user.id))
        
        else:
            return redirect(url_for('home_page'))

    return render_template('profile.html', user=user, delta_day=delta_day)


@app.route("/profile/<int:id>/edit", methods=['POST', 'GET'])
def profile_edit(id):
    if current_user.is_authenticated:
        if current_user.id == id:
            if request.method == 'POST':
                if request.form.get('check-profile-forms') == 'profile-foto':
                    new_ava = request.form.get('avatarka-radio')
                    new_bg = request.form.get('bg-radio')
                    profile = Profiles.query.get(id)

                    if new_ava:
                        profile.avatarka = new_ava
                        db.session.commit()
                        session['userAvatarka'] = profile.avatarka
                    
                    if new_bg:
                        profile.bg_profile = new_bg
                        db.session.commit()

                    flash('Изменения сохранены', 'success_flash')

                elif request.form.get('check-profile-forms') == 'change-nickname':
                    try:
                        profile = Profiles.query.get(id)
                        profile.nickname = request.form.get('edit-nickname-profile')
                        db.session.flush()
                        db.session.commit()
                        flash('Никнейм изменен', 'success_flash')
                    except:
                        db.session.rollback()
                        flash('Никнейм занят', 'fail_flash')
                
                elif request.form.get('check-profile-forms') == 'change-password':
                    user = User.query.get(id)
                    oldpassword = request.form.get('old-password')
                    
                    if check_password_hash(user.password, oldpassword):    
                        newpassword = request.form.get('new-password')
                        repeatpassword = request.form.get('repeat-new-password')

                        if newpassword == repeatpassword:
                            user.password = generate_password_hash(newpassword)
                            db.session.commit()
                            flash('Пароль изменен', 'success_flash')
                        else:
                            flash('Пароли не совпадают', 'fail_flash')
                    
                    else:
                        flash('Пароль неверный', 'fail_flash')


            user = User.query.get(id)
            
        else:
            return redirect(url_for('profile_page', id=current_user.id))
    
    else:
        return redirect(url_for('profile_page', id=id))
    
    return render_template('profile_edit.html', user=user)


@app.route("/basket")
@login_required
def basket_page():
    profile = Profiles.query.get(current_user.id)

    if profile.games_in_basket != None:
        id_game_list = profile.games_in_basket.split()
        game_basket = list()

        for game_id in id_game_list:
            game_basket.append(Games.query.get(game_id))
        
    else:
        return render_template('basket.html', quantity=0)
    
    return render_template('basket.html', game_basket=game_basket, quantity=len(game_basket), profile=profile)
    

@app.route("/logout")
@login_required
def logout_page():
    logout_user()
    flash('Вы вышли из аккаунта', 'success_flash')
    return redirect(url_for('home_page'))


@app.route("/add-basket/<int:id>")
@login_required
def add_game_basket(id):
    game = Games.query.get(id)

    if not game:
        return redirect(url_for('home_page'))

    profile = Profiles.query.get(current_user.id)

    if profile.games_in_basket:
        if str(id) not in profile.games_in_basket.split():
            if len(profile.games_in_basket.split()) < 10:
                profile.games_in_basket += ' ' + str(game.id)
                db.session.commit()
                flash('Добавлено в корзину', 'success_flash')

            else:
                flash('Лимит игр в корзине 10', 'fail_flash')
        
        else:
            flash('Игра в корзине', 'fail_flash')

    else:
        try:
            ac = Achievements.query.get(7)
            aclst = ac.achievementslist
            have = False

            for achieve in profile.achievementslist:
                if achieve in aclst:
                    have = True
                    break

            if have == False:
                achieve = AchievementsList(profile_id=profile.id, achievement_id=ac.id)
                profile.count_achievement += 1
                db.session.add(achieve)

            profile.games_in_basket = str(game.id)
            db.session.commit()
            flash('Добавлено в корзину', 'success_flash')
        
        except:
            flash('Произошла ошибка, пожалуйста повторите попытку', 'fail_flash')

    return redirect(url_for('game_page', game=game.name.replace(' ', '-')))


@app.route("/del-basket/<int:id>")
@login_required
def del_game_basket(id):
    # game = Games.query.get(id)

    profile = Profiles.query.get(current_user.id)

    if str(id) in profile.games_in_basket.split():
        profile.games_in_basket = ' '.join(num for num in profile.games_in_basket.split() if num != str(id))
        db.session.commit()
        flash('Игра удалена из корзины', 'success_flash')
    
    else:
        flash('Игра не найдена', 'fail_flash')
    
    return redirect(url_for('basket_page'))


@app.route('/profile/<int:id>/purchased_games')
def purchased_games_page(id):
    profile = Profiles.query.get(id)

    if profile:
        pass

    else:
        if current_user.is_authenticated:
            return redirect(url_for('purchased_games_page', id=current_user.id))
        
        else:
            return redirect(url_for('home_page'))
    
    return render_template('purchased_games.html', profile=profile)


@app.route("/buy-game/<int:id>")
@login_required
def buy_game(id):
    game = Games.query.get(id)

    if game:
        keys = KeyGames.query.filter_by(validity=False, game_id=game.id)

        if not list(keys):
            flash('Игры нет в наличии', 'fail_flash')
            return redirect(url_for('game_page', game=game.name.replace(' ', '-')))

        else:
            try:
                profile = Profiles.query.get(current_user.id)
                keys[0].profile_id = current_user.id
                keys[0].validity = True
                profile.count_game_buy += 1

                if str(profile.count_game_buy) == '1':
                    achieve = AchievementsList(profile_id=profile.id, achievement_id=Achievements.query.get(2).id)
                    profile.count_achievement += 1
                    db.session.add(achieve)

                elif str(profile.count_game_buy) == '5':
                    achieve = AchievementsList(profile_id=profile.id, achievement_id=Achievements.query.get(4).id)
                    profile.count_achievement += 1
                    db.session.add(achieve)
                
                elif str(profile.count_game_buy) == '10':
                    achieve = AchievementsList(profile_id=profile.id, achievement_id=Achievements.query.get(5).id)
                    profile.count_achievement += 1
                    db.session.add(achieve)

                if str(id) in profile.games_in_basket.split():
                    profile.games_in_basket = ' '.join(num for num in profile.games_in_basket.split() if num != str(id))

                db.session.commit()
                flash('Спасибо за покупку!', 'success_flash')

            except:
                db.session.rollback()
                flash('Произошла ошибка, пожалуйста повторите попытку', 'fail_flash')

    return redirect(url_for('purchased_games_page', id=current_user.id))


@app.route("/profile/<int:id>/achievements", methods=['POST', 'GET'])
def achievements_page(id):
    profile = Profiles.query.get(id)
    achievements = Achievements.query.all()
    achievements_result = []

    for achievement in achievements:
        found = False
        profile_achieve = None

        for i in profile.achievementslist:
            if i in achievement.achievementslist:
                found = True
                profile_achieve = i
                break

        achievements_result.append([achievement, profile_achieve, found])
    
    if request.method == 'POST':
        new_foto = request.form.get('check-foto-achieve')
        category = request.form.get('check-category-achieve')

        if category == 'av':
            profile.avatarka = new_foto
            db.session.commit()
            session['userAvatarka'] = new_foto
        
        elif category == 'bg':
            profile.bg_profile = new_foto
            db.session.commit()
        
        flash('Изменения сохранены', 'success_flash')

    if profile:
        pass

    else:
        return redirect(url_for('home_page'))
    
    return render_template('achievements.html', profile=profile, achievements_result=achievements_result)


if __name__ == "__main__":
    app.run(debug=True)