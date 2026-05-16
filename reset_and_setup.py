import mysql.connector

# Once museum DB'yi sil, sonra setup_db.py yeniden olustursin
conn = mysql.connector.connect(host='localhost', user='root', password='')
cursor = conn.cursor()
cursor.execute("DROP DATABASE IF EXISTS museum")
conn.commit()
conn.close()
print("museum veritabani silindi, simdi setup_db.py calistiriliyor...")

# Simdi schema kur
import mysql.connector
conn = mysql.connector.connect(host='localhost', user='root', password='')
cursor = conn.cursor()

sql = open('museum_schema_fixed.sql', encoding='utf-8').read()
statements = [s.strip() for s in sql.split(';') if s.strip() and not s.strip().startswith('--')]

errors = 0
for stmt in statements:
    try:
        cursor.execute(stmt)
    except Exception as e:
        print(f'HATA: {e} | {stmt[:60]}')
        errors += 1

conn.commit()
conn.close()

if errors == 0:
    print("Tum tablolar basariyla olusturuldu!")
else:
    print(f"{errors} hata olustu, yukaridaki hatalara bak.")
