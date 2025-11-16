import mysql.connector
con=mysql.connector.connect(host="localhost",user="root",password="kawang123",database="kawang")
if con.is_connected():
    print("connected")
else:
    print("not connected")
cursor=con.cursor()
cursor.execute("create table test1(id int,name varchar(60),gender char(1))")
sql="insert into test1 (id,name,genser) values (%s,%s,%s)"
values=[
    (1,"kawang","m"),
    (2,"ayush","m"),
    (3,"brishti","f"),
]
cursor.executemany(sql, values)
cursor.execute("select * from test1")
a=cursor.fetchall()
print("a")