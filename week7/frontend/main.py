import json
from typing_extensions import Annotated
from mysql.connector import pooling
import os
import hashlib
import secrets

from dotenv import load_dotenv
from fastapi import Body, FastAPI, Request, Form, status
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

load_dotenv()

app = FastAPI()


tempaltes = Jinja2Templates(directory="frontend/templates")

config = {
    "host": os.environ.get("DB_URL"),
    "user": os.environ.get("DB_USER"),
    "password": os.environ.get("DB_PASSWORD"),
    "database": "website",
}
# 寫連接池
pool = pooling.MySQLConnectionPool(
    pool_name="pool",
    pool_size=6,
    **config
)

@app.middleware("http")
async def login_state(request:Request,call_next):
    login_data = request.session.get("LOGIN_DATA",None)

    if login_data is None and request.url.path == "/member":
        return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    
    if login_data and request.url.path not in ("/member", "/logout","/api/token") and not request.url.path.startswith("/api/message"):
        return RedirectResponse(url="/member", status_code=status.HTTP_303_SEE_OTHER)
    
    response = await call_next(request)
    return response

app.add_middleware(
    SessionMiddleware,
    secret_key="wehelp",
    session_cookie="session",
    max_age=1800
)

class session_data:
    def __init__(self,id:int,name:str,email:str):
        self.id = id
        self.name = name
        self.email = email

class sitedata:
    def __init__(self,sitetitle :str,title :str,content :str,is_login :bool|None,is_err : bool|None):
        self.sitetitle = sitetitle
        self.title = title
        self.content = content
        self.is_login = is_login
        self.is_err = is_err
        

@app.get("/",response_class=HTMLResponse)
def home(request:Request):
    data = sitedata("主頁","歡迎！","請輸入帳號密碼，或者註冊新帳號",False,False).__dict__
    return tempaltes.TemplateResponse(request=request,name="base.html",context={"data":data})

@app.get("/member",response_class=HTMLResponse)
def member(request:Request):
    user_data = request.session.get("LOGIN_DATA")
    data = sitedata("會員頁面",f"歡迎 {user_data["name"]}！一起加入聊天吧！","來聊些什麼吧！",True,None).__dict__
    return tempaltes.TemplateResponse(request=request,name="base.html",context={"data":data})


@app.get("/ohoh",response_class=HTMLResponse)
def ohoh(request:Request,msg:str = ""):

    data = sitedata("失敗頁面","失敗頁面",msg,None,True).__dict__
    return tempaltes.TemplateResponse(request=request,name="base.html",context={"data":data})


@app.post("/signup",response_class=RedirectResponse)
def signup(request:Request,name:Annotated[str,Form()],email:Annotated[str,Form()],password:Annotated[str,Form()]):
    # 檢查重複email
    connect = pool.get_connection()

    try:
        with connect.cursor() as cursor:
            cursor.execute("SELECT id FROM member WHERE email = %s",(email,))
            existing_user = cursor.fetchone()
            if existing_user:
                return RedirectResponse(url="/ohoh?msg=重複的電子郵件！換一個吧！",status_code=status.HTTP_303_SEE_OTHER)
            
            sql = "INSERT INTO member (name, email, password) VALUES (%s, %s, %s)"
            data = (name,email,password)
            cursor.execute(sql, data)
            connect.commit() 
            rc = cursor.rowcount
            print(cursor.rowcount)
    except Exception as e:
        print(f"db error: {e}")
        return RedirectResponse(url="/ohoh?msg=發生錯誤，再嘗試一次吧！", status_code=status.HTTP_303_SEE_OTHER)
    finally:
        connect.close()
    if rc != 1:
        return RedirectResponse(url="/ohoh?msg=發生錯誤，再嘗試一次吧！", status_code=status.HTTP_303_SEE_OTHER)
    
    return RedirectResponse(url="/",status_code=status.HTTP_303_SEE_OTHER)

@app.post("/login",response_class=RedirectResponse)
def login(request:Request,email:Annotated[str,Form()],password:Annotated[str,Form()]):
    connect = pool.get_connection()
    try:
        with connect.cursor() as cursor:
            cursor.execute(
                "SELECT id, name, email FROM member WHERE email= %s AND password = %s",
                (email, password, )
            )
            user = cursor.fetchone()
            if user == None :
                return RedirectResponse(url="/ohoh?msg=電子郵件或密碼錯誤",status_code=status.HTTP_303_SEE_OTHER)
                 
    except Exception as e:
        print(f"db error: {e}")
        return RedirectResponse(url="/ohoh?msg=發生錯誤，再嘗試一次吧！", status_code=status.HTTP_303_SEE_OTHER)
    finally:
        connect.close()

    request.session["LOGIN_DATA"] = session_data(user[0],user[1],user[2]).__dict__
    return RedirectResponse(url="/member",status_code=status.HTTP_303_SEE_OTHER)

@app.get('/logout',response_class=RedirectResponse)
def logout(request:Request):
    request.session["LOGIN_DATA"] = None
    return RedirectResponse(url="/",status_code=status.HTTP_303_SEE_OTHER)


    