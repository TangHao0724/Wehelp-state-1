# wehelp探險記

## 問題A 為何每日的可以隨便看，但個人的會被擋？
https://wehelp.tw//exe/academy/DailyReport (隨便看)
https://wehelp.tw//exe/academy/DailyReport&filter=self (會被擋下，這什麼？)

## 問題B  好像可以嘗試XSS攻擊？

### 產生清單的方法。
``` js
  showReport:function(report, container){
    container.innerHTML="";
    const time=new Date(report.updateTime);
    const avatarNameTime=core.create("div", {atrs:{
      className:"avatar-name-time"
    }}, container);
    const avatar=core.create("a", {atrs:{
      target:"_blank", href:"/@"+report.authorNames.username
    }}, avatarNameTime);
    const avatarIcon=core.create("img", {atrs:{
      className:"avatar", title:report.authorNames.name
    }}, avatar);
    core.showAvatar(avatarIcon, report.author);
    core.create("a", {atrs:{
      className:"name", target:"_blank", href:"/@"+report.authorNames.username, textContent:report.authorNames.name
    }}, avatarNameTime);
    core.create("span", {atrs:{
      className:"time", textContent:core.view.renderDateTime(time)
    }}, avatarNameTime);
    core.create("div", {atrs:{
      className:"done", innerHTML:core.linkify(report.done)
    }}, container);
    core.create("div", {atrs:{
      className:"todo", innerHTML:core.linkify(report.todo)
    }}, container);
    core.create("div", {atrs:{
      className:"memo", innerHTML:core.linkify(report.memo)
    }}, container);
    // like
    this.showLikeSection(report, core.create("div", {atrs:{
      className:"likes"
    }}, container));
    // comment
    this.showCommentSection(report, core.create("div", {atrs:{
      className:"comments"
    }}, container));
  },
```

### 產生連結的方法
``` js
linkify:function(text){
    // 檢查有沒有URL的regex(byNTH)
		const urlRegex=/(\b(https?|ftp|file):\/\/[-A-Z0-9+&@#\/%?=~_|!:,.;\p{L}]*[-A-Z0-9+&@#\/%=~_|\p{L}])/igu;
		return text.replace(urlRegex, function(url){
      // 直接用字串組合，就只為了能在report內寫連結
			return "<a rel=\"nofollow\" target=\"_blank\" class=\"linkify\" href=\""+url+"\">"+url+"</a>";
		});
	},
```

### 送出清單的方法

``` js
  saveReport:function(form){
    const done=form.done.value.trim();
    const todo=form.todo.value.trim();
    const memo=form.memo.value.trim();
    if(done.length<25 || todo.length<25 || memo.length<25){
      core.get("#report-error").textContent="至少填寫 25 字";
      return;
    }
    if(done.length>300 || todo.length>300 || memo.length>300){
      core.get("#report-error").textContent="最多填寫 200 字";
      return;
    }
    core.ajax("/exe/academy/DailyReport", {
      method:"PUT",
      headers:{
        "Content-Type":"application/x-www-form-urlencoded"
      },
      body:"done="+encodeURIComponent(done)+
        "&todo="+encodeURIComponent(todo)+
        "&memo="+encodeURIComponent(memo)
    }).then((result)=>{
      if(result.ok){
        form.reset();
        core.get("#report-error").textContent="";
        // load new data
        this.data=null;
        this.getReports();
      }else{
        core.get("#report-error").textContent="儲存失敗，再試一次";
      }
    });
  },
  
```
### 關於這個漏洞的可能性

#### 1.別相信前端輸入
雖然前端看起來沒有檢查，但確實是，只要打開sources，就能找到網址fetch上去。寬鬆檢查也行。
防君子不防小人。
#### 2.後端有處裡(O)
後端有確實過濾，
``` html
<a rel=\"nofollow\" target=\"_blank\" class=\"linkify\" href=\""></a><b>test</b><a>"\">"+url+"</a>
```
<a rel=\"nofollow\" target=\"_blank\" class=\"linkify\" href=\""+url+"\">"+url+"</a>

## 問題C 直接下載googlesheet

https://docs.google.com/spreadsheets/d/1kqENNUtv6QE9NzqcY6aGsvWyyNBVffGBlZlzx4Sa-Ag/gviz/tq?tqx=out:json&tq&gid=0

你能看到人是什麼時候交做作業並通過的。

## 固定token開頭
不同帳號登入後取得的 session token,開頭部分呈現相同模式。
### 我的帳號
eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJzdWIiOiI1MTg5Njc2MTMwMzY5NTM2IiwiaXNzIjoiUEFEQVgiLCJleHAiOjE3OTAyOTI xNTksImlhdCI6MTc4NTM2NzM1OX0.PluE8tGBQIzW8RfMHPKD-QZQeMXGhfFQQJiYyqkmSM

eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJzdWIiOiI1MTg5Njc2MTMwMzY5NTM2IiwiaXNzIjoiUEFEQVgiLCJleHAiOjE3OTAyOTI 
0NjAsImlhdCI6MTc4NTM2NzY2MH0.9fOa0rn-g8G01XoIPmx_wdnp3GVVXsGVncNs38bjHjU

## 另外新創的帳號
eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJzdWIiOiI1MDYyNjYwMTIzMDAwODMyIiwiaXNzIjoiUEFEQVgiLCJleHAiOjE3OTAyOTI
5MzUsImlhdCI6MTc4NTM2ODEzNX0.1Ozhdi7PByLfU5863eVT59ojvkLdEeQP_z3X4Ug8ju0

每次登入的token 會是固定的部分。可能可以藉由加密法推敲

## 校友 搜索

https://wehelp.tw/exe/user/Alumni?name=%E5%94%90%E7%A5%A5%E8%B1%AA

## notification
這啥？

![](why.png)