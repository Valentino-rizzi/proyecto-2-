import mysql.connector

config = {
    'user': 'root',
    'password': '',
    'host': 'localhost',
    'database': 'test'
}

cnx = mysql.connector.connect(**config)
print("Connected", cnx.is_connected())



cnx.close()