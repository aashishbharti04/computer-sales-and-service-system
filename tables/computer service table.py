import mysql.connector as sql
conn=sql.connect(host="localhost",user="root",passwd="manager",database="test")
if conn.is_connected():
        print('successfully connected')
c1=conn.cursor()
c1.execute('create table 1_comp_service(name VARCHAR(100),phno BIGINT,email VARCHAR(100),address VARCHAR(100),service VARCHAR(100))')
print("table created")
