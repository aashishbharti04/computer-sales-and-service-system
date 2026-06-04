import mysql.connector as sql
conn=sql.connect(host="localhost",user="root",passwd="manager",database="test")
if conn.is_connected():
        print('successfully connected')
c1=conn.cursor()
c1.execute('create table sb_prob(cus_name VARCHAR(100),phno1 BIGINT,name1 VARCHAR(100),prob VARCHAR(100))')
print('TABLE CREATED')
