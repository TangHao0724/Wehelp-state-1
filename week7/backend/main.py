import json
from typing_extensions import Annotated
import mysql.connector
from mysql.connector import pooling
import os
import hashlib
import secrets

from dotenv import load_dotenv
from fastapi import Body, FastAPI, Request, Form, status, Header
from fastapi.responses import RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from fastapi.middleware.cors import CORSMiddleware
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

# 寫連接池2
config2 = {
    "host": os.environ.get("DB2_URL"),
    "user": os.environ.get("DB2_USER"),
    "password": os.environ.get("DB2_PASSWORD"),
    "database": "website2",
}

pool2 = pooling.MySQLConnectionPool(
    pool_name="pool",
    pool_size=6,
    **config
)

app.add_middleware(
    SessionMiddleware,
    secret_key="wehelp",
    session_cookie="session",
    max_age=1800,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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
        return {"error":"Bearer 開頭錯誤"}
    token = auth[len("Bearer "):].strip()
    print(token)
    try:
        with connect.cursor() as cursor:
            cursor.execute("SELECT id FROM member WHERE token = %s",(token,))
            member = cursor.fetchone()
            if not member:
                return {"error":"找不到用戶"}
            id = member[0]
            cursor.execute("INSERT INTO message (member_id,content) VALUES (%s,%s)",(1,content))
            connect.commit()
    except Exception as e:
            print(f"db error: {e}")
            return {"error":"db連線出錯"}
    finally:
        connect.close()
    return {"ok":True}
    