from flask import Flask, render_template, request, session, redirect, send_from_directory
import pymysql
import os
import random

app = Flask(__name__)
app.secret_key = "my-secret-key-1234"

@app.context_processor
def inject_profile():
    if 'username' in session:
        conn = pymysql.connect(
            host=os.environ.get('DB_HOST', 'localhost'),
            user=os.environ.get('DB_USER', 'root'),
            password=os.environ.get('DB_PASSWORD', '1111'),
            db=os.environ.get('DB_NAME', 'testdb')
        )
        cursor = conn.cursor()
        cursor.execute("SELECT profile, name FROM users WHERE id=%s", (session['username'],))
        result = cursor.fetchone()
        conn.close()
        if result:
            return {'my_profile': result[0], 'real_name': result[1]}
        return {'my_profile': 'default.png', 'real_name': ''}
    return {'my_profile': 'default.png', 'real_name': ''}

@app.route('/')
def login_home():
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login():
    input_id = request.form.get("id")
    input_pw = request.form.get("pw")
    conn = pymysql.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', '1111'),
        db=os.environ.get('DB_NAME', 'testdb')
    )
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id=%s AND password=%s", (input_id, input_pw))
    result = cursor.fetchone()
    conn.close()

    if result:
        session['username'] = input_id
        return redirect('/home')  
    else:
        return "<script>alert('ID 혹은 PW가 일치하지 않습니다'); location.href='/';</script>"

@app.route("/logout")
def logout():
    session.clear()   # 세션 비우기
    return redirect('/')

@app.route("/home")
def home():
    if 'username' not in session:
        return "<script>alert('로그인이 필요합니다.'); location.href='/';</script>"

    username = session['username']
    search_type = request.args.get("search_type")
    keyword = request.args.get("keyword")

    conn = pymysql.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', '1111'),
        db=os.environ.get('DB_NAME', 'testdb')
    )
    cursor = conn.cursor()

    if keyword: 
        like = '%' + keyword + '%'
        if search_type == "title":
            cursor.execute("SELECT id, title, writer FROM posts WHERE title LIKE %s ORDER BY id DESC", (like,))
        elif search_type == "content":
            cursor.execute("SELECT id, title, writer FROM posts WHERE content LIKE %s ORDER BY id DESC", (like,))
        elif search_type == "writer":
            cursor.execute("SELECT id, title, writer FROM posts WHERE writer LIKE %s ORDER BY id DESC", (like,))
        else: 
            cursor.execute("""SELECT id, title, writer FROM posts 
                              WHERE title LIKE %s OR content LIKE %s OR writer LIKE %s 
                              ORDER BY id DESC""", (like, like, like))
    else: 
        cursor.execute("SELECT id, title, writer FROM posts ORDER BY id DESC")

    posts = cursor.fetchall()
    conn.close()

    return render_template("home.html", username=username, posts=posts)

@app.route("/sign_up", methods=["GET", "POST"])
def sign_up():
    if request.method == "POST":
        new_id = request.form.get("id")
        new_Affiliation = request.form.get("Affiliation")
        new_name = request.form.get("name")
        new_EMAIL = request.form.get("EMAIL")
        new_Gender = request.form.get("Gender")
        new_pw = request.form.get("pw")
        new_pw_check = request.form.get("pw_check")

        # 프로필 이미지 처리
        file = request.files.get("profile")
        if file and file.filename:
            ext = os.path.splitext(file.filename)[1]   # 확장자만 추출
            profile_name = new_id + ext                # 아이디 + 확장자
            file.save(os.path.join("static", "images", profile_name))
        else:
            profile_name = "default.png"               # 안 올리면 기본 이미지

        if new_pw == new_pw_check:
            conn = pymysql.connect(
                host=os.environ.get('DB_HOST', 'localhost'),
                user=os.environ.get('DB_USER', 'root'),
                password=os.environ.get('DB_PASSWORD', '1111'),
                db=os.environ.get('DB_NAME', 'testdb')
            )
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (id, Affiliation, name, EMAIL, Gender, password, profile) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (new_id, new_Affiliation, new_name, new_EMAIL, new_Gender, new_pw, profile_name)
            )
            conn.commit()
            conn.close()
            return "<script>alert('회원가입 완료!'); location.href='/';</script>"
        else:
            return "<script>alert('비밀번호가 일치하지 않습니다.'); location.href='/sign_up';</script>"

    return render_template("sign_up.html")


@app.route("/change_info", methods=["GET", "POST"])
def change_info():
    if 'username' not in session:
        return "<script>alert('로그인이 필요합니다.'); location.href='/';</script>"

    username = session['username']

    if request.method == "POST":
        change_pw = request.form.get("pw")
        change_pw_check = request.form.get("pw_check")
        name = request.form.get("name")
        Affiliation = request.form.get("Affiliation")
        EMAIL = request.form.get("EMAIL")
        gender = request.form.get("gender")

        if change_pw and change_pw != change_pw_check:
            return "<script>alert('비밀번호가 일치하지 않습니다.'); location.href='/change_info';</script>"

        conn = pymysql.connect(
            host=os.environ.get('DB_HOST', 'localhost'),
            user=os.environ.get('DB_USER', 'root'),
            password=os.environ.get('DB_PASSWORD', '1111'),
            db=os.environ.get('DB_NAME', 'testdb')
        )
        cursor = conn.cursor()

        # 프로필 이미지 처리
        file = request.files.get("profile")
        if file and file.filename:
            ext = os.path.splitext(file.filename)[1]
            profile_name = username + ext
            file.save(os.path.join("static", "images", profile_name))
            cursor.execute("UPDATE users SET profile=%s WHERE id=%s", (profile_name, username))

        # 비밀번호 입력 여부에 따라 분기
        if change_pw:
            cursor.execute(
                "UPDATE users SET password=%s, name=%s, Affiliation=%s, EMAIL=%s, Gender=%s WHERE id=%s",
                (change_pw, name, Affiliation, EMAIL, gender, username)
            )
        else:
            cursor.execute(
                "UPDATE users SET name=%s, Affiliation=%s, EMAIL=%s, Gender=%s WHERE id=%s",
                (name, Affiliation, EMAIL, gender, username)
            )

        conn.commit()
        conn.close()
        return "<script>alert('수정 완료!'); location.href='/home';</script>"

    else:
        conn = pymysql.connect(
            host=os.environ.get('DB_HOST', 'localhost'),
            user=os.environ.get('DB_USER', 'root'),
            password=os.environ.get('DB_PASSWORD', '1111'),
            db=os.environ.get('DB_NAME', 'testdb')
        )
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, Affiliation, EMAIL, Gender, profile FROM users WHERE id=%s", (username,))
        info = cursor.fetchone()
        conn.close()
        return render_template("change_info.html", username=username, info=info)

@app.route("/delete", methods=["POST"])
def delete():
    username = session['username']
    
    conn = pymysql.connect(
                host=os.environ.get('DB_HOST', 'localhost'),
                user=os.environ.get('DB_USER', 'root'),
                password=os.environ.get('DB_PASSWORD', '1111'),
                db=os.environ.get('DB_NAME', 'testdb')
            )
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE id=%s", (username,))
    conn.commit()
    conn.close()
    
    session.clear()
    return "<script>alert('회원 탈퇴가 완료되었습니다.'); location.href='/';</script>"

@app.route("/post/<int:post_id>", methods=["GET", "POST"])
def post_detail(post_id):
    if 'username' not in session:
        return "<script>alert('로그인이 필요합니다.'); location.href='/';</script>"

    username = session['username']

    conn = pymysql.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', '1111'),
        db=os.environ.get('DB_NAME', 'testdb')
    )
    cursor = conn.cursor()

    if request.method == "GET":
        cursor.execute("SELECT secret_post FROM posts WHERE id=%s", (post_id,))
        is_secret = cursor.fetchone()[0]

        if is_secret == 1:
            conn.close()
            return render_template("post_password.html", post_id=post_id)
        else:
            cursor.execute("SELECT id, title, content, writer, attachment FROM posts WHERE id=%s", (post_id,))
            post = cursor.fetchone()
            conn.close()
            return render_template("post.html", post=post, username=username)

    else:
        input_pw = request.form.get("post_password")
        cursor.execute("SELECT post_passwd FROM posts WHERE id=%s", (post_id,))
        real_pw = cursor.fetchone()[0]

        if input_pw == real_pw:
            session['unlocked_' + str(post_id)] = True
            cursor.execute("SELECT id, title, content, writer, attachment FROM posts WHERE id=%s", (post_id,))
            post = cursor.fetchone()
            conn.close()
            return render_template("post.html", post=post, username=username)
        else:
            conn.close()
            return "<script>alert('비밀번호가 틀렸습니다.'); history.back();</script>"

@app.route("/create_post", methods=["GET", "POST"])
def create_post():
    if 'username' not in session:
        return "<script>alert('로그인이 필요합니다.'); location.href='/';</script>"

    username = session['username']

    if request.method == "POST":
        title = request.form.get("title")
        content = request.form.get("content")
        post_type = request.form.get("post_type")
        file = request.files.get("attachment")
        if file and file.filename:
            filename = file.filename
            file.save(os.path.join("uploads", filename))
        else:
            filename = None

        conn = pymysql.connect(
            host=os.environ.get('DB_HOST', 'localhost'),
            user=os.environ.get('DB_USER', 'root'),
            password=os.environ.get('DB_PASSWORD', '1111'),
            db=os.environ.get('DB_NAME', 'testdb')
        )
        cursor = conn.cursor()

   
        if post_type == "secret":
            
            post_password = request.form.get("post_password")
            post_password_check = request.form.get("post_password_check")
            
            if post_password == post_password_check:
                
                cursor.execute(
                    "INSERT INTO posts (title, content, writer, secret_post, post_passwd, attachment) VALUES (%s, %s, %s, 1, %s, %s)",
                    (title, content, username, post_password, filename)
                )
				
            
            else:
                return "<script>alert('비밀번호가 일치하지 않습니다.'); location.href='/create_post';</script>"
            
        else:
            cursor.execute(
                "INSERT INTO posts (title, content, writer, attachment) VALUES (%s, %s, %s, %s)",
                (title, content, username, filename)
            )

        conn.commit()
        conn.close()
        return "<script>alert('글 등록 완료!'); location.href='/home';</script>"

    return render_template("create_post.html", username=username)
    
@app.route("/manage", methods=["GET", "POST"])
def manage():
    if session.get('username') != "admin":
        return "<script>alert('관리자만 접근 가능합니다.'); location.href='/home';</script>"
    
    username = session['username']
    
    conn = pymysql.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', '1111'),
        db=os.environ.get('DB_NAME', 'testdb')
    )
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM posts ORDER BY id DESC")
    posts = cursor.fetchall()
    conn.close()

    return render_template("manage.html", posts=posts, username=session.get('username'))


@app.route("/delete_post/<int:post_id>")
def delete_post(post_id):
    if session.get('username') != "admin":
        return "<script>alert('관리자만 접근 가능합니다.'); location.href='/home';</script>"

    conn = pymysql.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', '1111'),
        db=os.environ.get('DB_NAME', 'testdb')
    )
    cursor = conn.cursor()
    cursor.execute("DELETE FROM posts WHERE id=%s", (post_id,))
    conn.commit()
    conn.close()

    return "<script>alert('삭제 완료!'); location.href='/manage';</script>"

@app.route("/edit_post/<int:post_id>", methods=["GET", "POST"])
def edit_post(post_id):
    if session.get('username') != "admin":
        return "<script>alert('관리자만 접근 가능합니다.'); location.href='/home';</script>"
    
    username = session['username']
    
    conn = pymysql.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', '1111'),
        db=os.environ.get('DB_NAME', 'testdb')
    )
    cursor = conn.cursor()

    if request.method == "POST":
        # 수정 처리
        title = request.form.get("title")
        content = request.form.get("content")
        cursor.execute("UPDATE posts SET title=%s, content=%s WHERE id=%s", (title, content, post_id))
        conn.commit()
        conn.close()
        return "<script>alert('수정 완료!'); location.href='/manage';</script>"
    
    # GET일 때: 기존 글 조회해서 수정 폼에 채워 보여주기
    cursor.execute("SELECT * FROM posts WHERE id=%s", (post_id,))
    post = cursor.fetchone()
    conn.close()
    return render_template("edit_post.html", post=post, username=username)
 
@app.route('/my_page')
def my_page():
    
    username = session['username']
    
    conn = pymysql.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', '1111'),
        db=os.environ.get('DB_NAME', 'testdb')
    )
    cursor = conn.cursor()
    cursor.execute("SELECT id, Affiliation, name, EMAIL, Gender, profile FROM users WHERE id=%s", (username))
    info = cursor.fetchone()
    conn.close()
    
    return render_template("my_page.html", user = info, username=username)
 
@app.route("/download/<int:post_id>")
def download(post_id):
    if 'username' not in session:
        return "<script>alert('로그인이 필요합니다.'); location.href='/';</script>"

    conn = pymysql.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', '1111'),
        db=os.environ.get('DB_NAME', 'testdb')
    )
    cursor = conn.cursor()
    cursor.execute("SELECT attachment, secret_post FROM posts WHERE id=%s", (post_id,))
    result = cursor.fetchone()
    conn.close()

    if not result or not result[0]:
        return "<script>alert('첨부파일이 없습니다.'); history.back();</script>"
    elif result[1] == 1 and not session.get('unlocked_' + str(post_id)):
        return "<script>alert('접근 권한이 없습니다.'); location.href='/home';</script>"
    else:
        return send_from_directory("uploads", result[0], as_attachment=True)

@app.route("/search_user")
def search_user():
    if 'username' not in session:
        return "<script>alert('로그인이 필요합니다.'); location.href='/';</script>"

    username = session['username']
    user_search_type = request.args.get("user_search_type")
    user_keyword = request.args.get("user_keyword")

    conn = pymysql.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', '1111'),
        db=os.environ.get('DB_NAME', 'testdb')
    )
    cursor = conn.cursor()

    if user_keyword: 
        like = '%' + user_keyword + '%'
        if user_search_type == "id":
            cursor.execute("SELECT profile, id, name, EMAIL FROM users WHERE id LIKE %s ORDER BY id DESC", (like,))
        elif user_search_type == "name":
            cursor.execute("SELECT profile, id, name, EMAIL FROM users WHERE name LIKE %s ORDER BY id DESC", (like,))
        elif user_search_type == "email":
            cursor.execute("SELECT profile, id, name, EMAIL FROM users WHERE EMAIL LIKE %s ORDER BY id DESC", (like,))
        else: 
            cursor.execute("""SELECT profile, id, name, EMAIL FROM users 
                              WHERE id LIKE %s OR name LIKE %s OR EMAIL LIKE %s 
                              ORDER BY id DESC""", (like, like, like))
    else: 
        cursor.execute("SELECT profile, id, name, EMAIL FROM users ORDER BY id DESC")

    users = cursor.fetchall()
    conn.close()

    return render_template("search_user.html", username=username, users=users)

@app.route("/user_info/<user_id>", methods=["GET"])
def user_info(user_id):
    if 'username' not in session:
        return "<script>alert('로그인이 필요합니다.'); location.href='/';</script>"

    username = session['username']

    conn = pymysql.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', '1111'),
        db=os.environ.get('DB_NAME', 'testdb')
    )
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, Affiliation, EMAIL, Gender, profile FROM users WHERE id=%s", (user_id,))
    user = cursor.fetchone()
    conn.close()

    if not user:
        return "<script>alert('존재하지 않는 사용자입니다.'); history.back();</script>"

    return render_template("user_info.html", user=user, username=username)


@app.route("/find_account")
def find_account():
    return render_template("find_account.html")


@app.route("/find_id_api", methods=["POST"])
def find_id_api():
    data = request.get_json()
    name = data.get("name")
    email = data.get("email")

    conn = pymysql.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', '1111'),
        db=os.environ.get('DB_NAME', 'testdb')
    )
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE name=%s AND EMAIL=%s", (name, email))
    result = cursor.fetchone()
    conn.close()

    if result:
        return {"success": True, "id": result[0]}
    return {"success": False, "message": "일치하는 정보가 없습니다."}


@app.route("/send_code", methods=["POST"])
def send_code():
    data = request.get_json()
    find_id = data.get("id")
    email = data.get("email")

    conn = pymysql.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', '1111'),
        db=os.environ.get('DB_NAME', 'testdb')
    )
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE id=%s AND EMAIL=%s", (find_id, email))
    result = cursor.fetchone()
    conn.close()

    if result:
        code = str(random.randint(100000, 999999))
        session['reset_code'] = code
        session['reset_id'] = find_id
        return {"success": True, "code": code}
    return {"success": False, "message": "일치하는 정보가 없습니다."}


@app.route("/verify_code", methods=["POST"])
def verify_code():
    data = request.get_json()
    code = data.get("code")

    if code == session.get('reset_code'):
        session['code_verified'] = True
        return {"success": True}
    return {"success": False, "message": "인증코드가 일치하지 않습니다."}


@app.route("/reset_pw", methods=["POST"])
def reset_pw():
    # 코드 검증을 통과한 세션인지 확인
    if not session.get('code_verified'):
        return {"success": False, "message": "인증이 필요합니다."}

    data = request.get_json()
    new_pw = data.get("pw")
    reset_id = session.get('reset_id')

    conn = pymysql.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', '1111'),
        db=os.environ.get('DB_NAME', 'testdb')
    )
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET password=%s WHERE id=%s", (new_pw, reset_id))
    conn.commit()
    conn.close()

    # 사용한 세션값 정리
    session.pop('reset_code', None)
    session.pop('reset_id', None)
    session.pop('code_verified', None)

    return {"success": True, "message": "비밀번호가 재설정되었습니다."}

 
if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)