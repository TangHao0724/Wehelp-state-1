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
from fastmcp.server.dependencies import get_http_headers

from fastmcp import FastMCP

load_dotenv()



mcp = FastMCP(name="Testing Message Website")
mcp_app = mcp.http_app(path='/')
app = FastAPI(lifespan=mcp_app.lifespan)
app.mount("/mcp", mcp_app)

tempaltes = Jinja2Templates(directory="templates")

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

@app.post('/api/message',response_class=JSONResponse)
def message(
    request:Request,
    content:Annotated[str,Body(embed=True)]
    ) :
    user_data = request.session.get("LOGIN_DATA")
    if not user_data:
        return JSONResponse(
            {"error": True, "message": "請先登入"}, 
            status_code=status.HTTP_401_UNAUTHORIZED
        )
    user_id = user_data["id"]
    connect = pool.get_connection()
    try:
        with connect.cursor() as cursor:
            cursor.execute("INSERT INTO message (member_id , content) VALUES (%s,%s)",(user_id,content))
            connect.commit() 
            rc = cursor.rowcount
            print(cursor.rowcount)
    except Exception as e:
        print(f"db error: {e}")
        return JSONResponse({"error":True},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
    finally:
        connect.close()
    return JSONResponse({"ok":True},status_code=status.HTTP_200_OK)

@app.get("/api/message",response_class=JSONResponse)
def message(request:Request):
    session_data = request.session.get("LOGIN_DATA")
    
    connect = pool.get_connection()
    user_data = request.session.get("LOGIN_DATA")
    if not user_data:
        return JSONResponse(
            {"error": True, "message": "請先登入"}, 
            status_code=status.HTTP_401_UNAUTHORIZED
    )
    message_list =[]
    try:
        with connect.cursor() as cursor:
            cursor.execute(
                "SELECT mes.id, mem.name,mes.content,mes.like_count,mes.time, (mes.member_id = %s) AS self " \
                "FROM message AS mes INNER JOIN member AS mem ON mes.member_id = mem.id ORDER BY time",
                (session_data["id"],)
            )
            message_list = cursor.fetchall()

    except Exception as e:
        print(f"db error: {e}")
        return JSONResponse({"error":True},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
    finally:
        connect.close()
    clear_json= []
    for i in message_list:
        msg_id, name, content, like_count, time, self = i
        data = {
            "id":msg_id,
            "name":name,
            "content": content,
            "like_count": like_count,
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "self":bool(self)
        }
        clear_json.append(data)

    return JSONResponse({"ok":True,"data":clear_json},status_code=status.HTTP_200_OK)

@app.delete("/api/message/{id}",response_class=JSONResponse)
def delete(request:Request, id: int):
    connect = pool.get_connection()
    user_data = request.session.get("LOGIN_DATA")
    if not user_data:
        return JSONResponse(
            {"error": True, "message": "請先登入"}, 
            status_code=status.HTTP_401_UNAUTHORIZED
    )
    try:
        with connect.cursor() as cursor:
            cursor.execute("DELETE FROM message WHERE id = %s and member_id = %s", (id, user_data["id"]))
            connect.commit() 
            rc = cursor.rowcount
            if rc == 0:
                return JSONResponse(
                    {"error": True, "message": "請勿刪除其他帳號留言或該留言不存在"}, 
                    status_code=status.HTTP_403_FORBIDDEN 
                )
            print(cursor.rowcount)
    except Exception as e:
        print(f"db error: {e}")
        return JSONResponse({"error":True},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
    finally:
        connect.close()
    return JSONResponse({"ok":True},status_code=status.HTTP_202_ACCEPTED)

@app.put("/api/token",response_class=JSONResponse)
def token(request:Request):
    user_data = request.session.get("LOGIN_DATA")
    connect = pool.get_connection()
    if not user_data:
        return JSONResponse(
            {"error": True, "message": "請先登入"}, 
            status_code=status.HTTP_401_UNAUTHORIZED
    )
    try:
        with connect.cursor() as cursor:
            raw_string = f"{user_data['name']}{secrets.token_hex(32)}"
            token = hashlib.sha256(raw_string.encode("utf-8")).hexdigest()
            print(token)
            cursor.execute("UPDATE member SET token = %s where id = %s",(token,user_data["id"]))
            connect.commit() 
            rc = cursor.rowcount
            if rc == 0:
                return JSONResponse(
                    {"error": True, "message": "發生錯誤，請確認資料後再執行"}, 
                    status_code=status.HTTP_401_UNAUTHORIZED
            )
    except Exception as e:
        print(f"db error: {e}")
        return JSONResponse({"error":True},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
    finally:
        connect.close()
    return JSONResponse({"ok":True,"token":token,"token_type": "bearer"},status_code=status.HTTP_202_ACCEPTED)
    

@mcp.tool(name="Create_Message", description=" Create a new message in Testing Message Website.")
def send_message(content:str) -> dict:
    connect = pool.get_connection()
    headers = get_http_headers(include_all=True)
    print("=== HEADERS ===")
    print(headers)
    auth  = headers.get("authorization", "")
    print(auth)
    if not auth.startswith("Bearer "):
        return {"error":"Bearer 錯誤"}
    token = auth[len("Bearer "):].strip()
    print(token)
    try:
        with connect.cursor() as cursor:
            cursor.execute("SELECT id FROM member WHERE token = %s",(token,))
            member = cursor.fetchone()
            if not member:
                return {"error":"找不到用戶"}
            id = member[0]
            cursor.execute("INSERT INTO message (member_id,content) VALUES (%s,%s)",(id,content))
            connect.commit()
    except Exception as e:
            print(f"db error: {e}")
            return {"error":"db連線出錯"}
    finally:
        connect.close()
    return {"ok":True}
    
    