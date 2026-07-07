# Week5 Task列表
## Task2 : Create database and table in your MySQL server

### 建立database

``` sql
CREATE DATABASE website;
```
![2-1_create_database.png](/week5/2-1_create_database.png "2-1_create_database")

### 建立表格
``` sql
CREATE TABLE member(
id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY UNIQUE,
name VARCHAR(255) NOT NULL,
email VARCHAR(255) NOT NULL,
password VARCHAR(255) NOT NULL,
follower_count INT UNSIGNED  NOT NULL DEFAULT 0,
time DATETIME NOT NULL DEFAULT NOW() 
);
```
![2-2_create_table.png](/week5/2-2_create_table.png "2-2_create_table")

## Task3: SQL CRUD
### 3-1 insert
``` sql

INSERT INTO member (name,email,password,follower_count)
VALUES
("test","test@test.com","test",0),
("Poppy","Poppy@test.com","poppy",114),
("Olive","Olive@test.com","olive",1919),
("Oscar","Oscar@test.com","oscar",514),
("Peter","Peter@test.com","peter",810);
```
![3-1_insert.png](/week5/3-1_insert.png "3-1_insert")

### 3-2 select_all
``` sql
SELECT * FROM member;
```

![3-2_select_all.png](/week5/3-2_select_all.png "3-2_select_all")

### 3-3 select_desc
``` sql
SELECT * FROM member ORDER BY time DESC;
```
![3-3_select_desc.png](/week5/3-3_select_desc.png "3-3_select_desc")

### 3-4 select_limit
``` sql
SELECT * FROM member ORDER BY time DESC LIMIT 1,3;
```
![3-4_select_limit.png](/week5/3-4_select_limit.png "3-4_select_limit")

### 3-5 select_where
``` sql
SELECT * FROM member WHERE email='test@test.com';
```
![3-5_select_where.png](/week5/3-5_select_where.png "3-5_select_where")

### 3-6 select_like
``` sql
SELECT * FROM member WHERE name LIKE '%es%';
```
![3-6_select_like.png](/week5/3-6_select_like.png "3-6_select_like")

### 3-7 select_and
``` sql
SELECT * FROM member WHERE email = 'test@test.com' AND password = 'test';
```
![3-7_select_and.png](/week5/3-7_select_and.png "3-7_select_and")

### 3-8 update
``` sql
UPDATE member SET name = 'test2' WHERE email = 'test@test.com';
```
![3-8_update.png](/week5/3-8_update.png "3-8_update")

## Task4: SQL Aggregation Functions
### 4-1 count
```sql
SELECT COUNT(*) FROM member;
```
![4-1_count.png](/week5/4-1_count.png "4-1_count")

### 4-2 sum
```sql
SELECT SUM(follower_count) FROM member;
```
![4-2_sum.png](/week5/4-2_sum.png "4-2_sum")

### 4-3 avg
```sql
SELECT AVG(follower_count) FROM member;
```
![4-3_avg.png](/week5/4-3_avg.png "4-3_avg")

### 4-4 conditions
```sql
SELECT AVG(follower_count) FROM (SELECT follower_count FROM member ORDER BY follower_count DESC LIMIT 2) AS TOP2;
```

![4-4_conditions.png](/week5/4-4_conditions.png "4-4_conditions")

## Task5: SQL JOIN


### 5-1_create_table_message
``` sql
CREATE TABLE message(
id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY UNIQUE,
member_id INT UNSIGNED NOT NULL,
content TEXT(65535) NOT NULL,
like_count INT UNSIGNED NOT NULL DEFAULT 0,
time DATETIME NOT NULL DEFAULT NOW(),
FOREIGN KEY(member_id) REFERENCES member(id)
);
```
![5-1_create_table_message.png](/week5/5-1_create_table_message.png "5-1_create_table_message")

#### 額外insert資料
``` sql
INSERT INTO message (member_id,content,like_count)
VALUES
('1','台達電',2308),
('2','台積電',2330),
('2','台泥',1101),
('3','卜蜂',1215),
('3','大成',1210),
('3','臺鹽',1737),
('4','統一超',2912),
('4','玉山金',2884),
('5','中鋼',2002),
('5','中信金',2891),
('1','十銓',4967),
('1','華邦電',2344),
('1','創見',2451),
('1','威剛',3260);
```
![5-1_insert_data.png](/week5/5-1_insert_data.png "5-1_insert_data")

### 5-2 LEFTJOIN
``` sql
SELECT message.*,name FROM message LEFT JOIN member ON message.member_id = member.id;
```
!["5-2 _leftjoin"](/week5/5-2_leftjoin.png "5-2 _leftjoin")

### 5-3 addWhere
``` sql
SELECT message.*,name FROM message LEFT JOIN member ON message.member_id = member.id WHERE email = 'test@test.com';
```
![5-3_addWhere.png](/week5/5-3_addWhere.png "5-3_addWhere")

### 5-4 AVG
``` sql
SELECT AVG(like_count) FROM message LEFT JOIN member ON message.member_id = member.id WHERE email = 'test@test.com';
```

![5-4_avg.png](/week5/5-4_avg.png "5-4_avg")

### 5-5 groupby
``` sql
SELECT email,AVG(like_count) FROM message LEFT JOIN member ON message.member_id = member.id GROUP BY email;
```
![5-5_groupby.png](/week5/5-5_groupby.png "5-5_groupby")