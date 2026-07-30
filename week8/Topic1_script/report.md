# 關於 script標籤

無論是defer、async或者是沒有加上標籤的script標籤，簡單來說這兩個標籤主要作用在script的載入時機。
## html的載入順序
來源：https://israynotarray.com/other/20250424/3992645625/

可以簡單的將載入順序區分為下面：
1. 使用者送出http請求，接受到html。
2. 解析html，同步載入CSS
3. 將兩者組合為DOM tree
4. 渲染成網頁

![簡化的渲染過程](ezRender.png)

### 拆解
我們將script的過程分為：
1. 載入時機
2. 影響
3. 執行時機

三點來看，列表成下面的情況：

|名稱|影響渲染|執行時機|
|---|---|---|
|normal|暫停渲染，載入script|載入結束立刻執行|
|async|繼續渲染，同步載入|載入結束立刻執行|
|defer|繼續渲染，同步載入|直到渲染結束時才會執行|

### normal

![普通渲染](normalRender.png)

當解析HTML時遇到沒有任何標記(async、defer)的script時，會暫停渲染，接著載入、執行script。
換句話說，它是唯一有能力在載入腳本時暫停畫面渲染的方法。
### async

![async渲染](asyncRender.png)

當解析HTML遇到async時，會同步載入script，不影響html的執行過程。當載入script完成時，也直接執行。他會同步執行，。

### defer
![defer渲染](deferRneder.png)

當解析HTML遇到defer時，會同步載入script，不影響html的執行過程。但載入完成並不會立刻執行，會在渲染完畢後執行。
基本上會是在所有DOM節點的最後執行，所以適合用在動態更改畫面。

## 如果把所有情況放在一起看
![混合情況](mix.png)

