# Topic1  HTML script

## 1.What happens If we add a  defer  attribute to a script tag?

當Html解析到 script defer的時候，會同步載入script。並等到html解析完後，在執行該script。

## 2. What happens If we add an  async  attribute to a script tag?

當Html解析到 script async 的時候，會同步載入script。當載入完成後，會直接暫停html的解析(由於在主執行序解析，而script也必須在主執行序執行)執行script。

## 3. when to use these 2 attributes?Could you give us code examples to illustrate the  use cases for these 2 attributes? 

### defer
如果要在載入完成後修改dom。或者會有相依的套件。(jquery及其外掛。)

### async
不適合修改dom(因為有可能載入完時，html尚未解析完成)。但是適合除了dom操作外的事件。(掛廣告，追蹤等功能)


# Topic2 cors

## 1.什麼cors？

當有前端對非自己網域的服務，發出http請求時就會觸發的機制。為了保護安全，所以會限制前端可以呼叫的範圍("僅在自己的網域")。同樣的，服務也可以透過cors設定，來對得到的請求進行過濾與限制。

## 2.可以從前端fetch到 https://www.google.com/ 並得到回應嗎?

不可以，你會拋出cors錯誤。
Access to fetch at 'https://www.google.com/' from origin 'http://127.0.0.1:5500' has been blocked by CORS policy: No 'Access-Control-Allow-Origin' header is present on the requested resource.

## 3.可以從前端fetch到 https://cwpeng.github.io/test/assignment-3-1 並得到回應嗎?兩邊差在哪裡？

可以，因為伺服器允許。

差異在哪裡？因為google.com會有預設的cors保護、並且有資安風險。

## 4.  How to share APIs we developed to other domains, just like what we experienced in  step 3. Could you give us an example? 

可以在server設定 CORSMiddleware。以fastapi為例

```
CORSMiddleware(
    app,
    allow_origins=(),
    allow_methods=("GET",),
    allow_headers=(),
    allow_credentials=False,
    allow_origin_regex=None,
    allow_private_network=False,
    expose_headers=(),
    max_age=600,
)

```

# Topic3 Connection Pool

## 1.pool是什麼？為何要存在？

傳統連線會需要建立一次連線後，執行完所有的動作，接著關閉。這套動作會需要消耗許多資源。pool就像我們一次建立足夠數量的連線，我們可以直些從pool取得一條連線，進而避免每個人每使用一次，就會不斷地連線，關閉。一次節省掉大量建立、關閉大量連線。並且設定數量，也能避免瞬時大量流量導致出錯。

## 2. 如何建立？
## 3. 如何使用？
https://dev.mysql.com/doc/connector-python/en/connector-python-connection-pooling.html

見week7

# Topic4 XSS

## 1. 什麼是XSS？

跨網站腳本攻擊。簡單來說，攻擊者可以透過你的網站，執行攻擊者想要執行的程式碼。便是XSS攻擊。通常風險會出現在使用 innerHtml上。