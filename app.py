import base64
from flask import (
    Flask,
    redirect,
    render_template,
    request,
    session,
    url_for,
    jsonify
)
from flask_cors import CORS
from secrets import token_hex
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import Python3Lexer,CLexer,CppLexer
from pygments.styles import get_all_styles
from utils import take_screenshot_from_url

app = Flask(__name__)
app.secret_key = token_hex()
CORS(app)

PLACEHOLDER_CODE = "print('Hello, World!')"
DEFAULT_STYLE = "monokai"
NO_CODE_FALLBACK = "# No Code Entered"


@app.route("/", methods=["GET"])
def code():
    if session.get("code") is None:
        session["code"] = PLACEHOLDER_CODE
    lines = session["code"].split("\n")
    context = {
        "message": "Paste Your Code",
        "code": session["code"],
        "num_lines": len(lines),
        "max_chars": len(max(lines, key=len)),
    }
    return render_template("code_input.html", **context)


@app.route("/save_code", methods=["POST"])
def save_code():
    print("hello world")
    session["code"] = request.form.get("code") or NO_CODE_FALLBACK
    return redirect(url_for("code"))


@app.route("/reset_session", methods=["POST"])
def reset_session():
    session.clear()
    session["code"] = PLACEHOLDER_CODE
    return redirect(url_for("code"))


@app.route("/style", methods=["GET"])
def style():
    if session.get("style") is None:
        session["style"] = DEFAULT_STYLE
    formatter = HtmlFormatter(style=session["style"])
    lexer=Python3Lexer()
    if session["lang"]=="C":
        lexer=CLexer()
    elif session["lang"]=="Cpp":
        lexer=CppLexer()
    
    context = {
        "message": "Select Your Style 🎨",
        "all_styles": list(get_all_styles()),
        "style": session["style"],
        "style_definitions": formatter.get_style_defs(),
        "style_bg_color": formatter.style.background_color,
        "highlighted_code": highlight(
            session["code"], lexer, formatter
        ),
    }
    return render_template("style_selection.html", **context)


@app.route("/save_style", methods=["POST"])
def save_style():
    if request.form.get("style") is not None:
        session["style"] = request.form.get("style")
    if request.form.get("code") is not None:
        session["code"] = request.form.get("code") or NO_CODE_FALLBACK 
        ip=session["code"].split("\n")
        print(ip)
        if ("#include<stdio.h>" in ip or "#include <stdio.h>" in ip or "printf(" in ip) and 'print(' not in ip:
            session["lang"]="C"
        elif ("#include<iostream.h>" in ip or "#include <bits/stdc++.h>" in ip or "cout<<" in ip or "using namespace std;" in ip) and 'print(' not in ip:
            session["lang"]="Cpp"
        else:
            session["lang"]="Python"
    return redirect(url_for("style"))


@app.route("/image", methods=["GET"])
def image():
    session_data = {
        "name": app.config["SESSION_COOKIE_NAME"],
        "value": request.cookies.get(app.config["SESSION_COOKIE_NAME"]),
        "url": request.host_url,
    }
    target_url = request.host_url + url_for("style")
    image_bytes = take_screenshot_from_url(target_url, session_data)
    context = {
        "message": "Done! 🎉",
        "image_b64": base64.b64encode(image_bytes).decode("utf-8"),
    }
    return render_template("image.html", **context)

@app.route("/login",methods=["POST"])
def login():
    print("byee")
    temp=request.headers.get("Content-type")
    print(temp)
    data = request.get_json()
    print(data)
    username = data.get('username')
    password = data.get('password')
    print(username,password)
    data=jsonify({"message": "Invalid credentials"})
    return data, 200

@app.route('/check_request', methods=['POST'])
def check_balance():
    try:
        
        username = request.headers.get('secret-key')
        print(username)
        username = request.headers.get('content-type')
        print(username)

        data=request.get_json()
        print(data)
        return jsonify({"message": "User not found"}), 200

    except Exception as e:
        print(e)
        return jsonify({"message": "User not found"}), 400

if __name__ == '__main__':
    app.run(debug=True,port=5000)
