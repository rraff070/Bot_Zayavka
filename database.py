import sqlite3


def init_db():
    conn = sqlite3.connect('bot_database.db')
    cursor = conn.cursor()

    # Создание таблицы для услуг
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS services (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT NOT NULL
    )
    ''')

    # Создание таблицы для заявок
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fio TEXT NOT NULL,
        phone TEXT NOT NULL,
        order_description TEXT NOT NULL
    )
    ''')

    # Добавление начальных данных о услугах
    services = [
        ('Создание сайта', 'Разработка сайтов для различных нужд.'),
        ('SEO-оптимизация', 'Услуги по оптимизации сайтов для поисковых систем.'),
        ('Маркетинг', 'Комплексные услуги по интернет-маркетингу.')
    ]

    cursor.executemany('INSERT INTO services (name, description) VALUES (?, ?)', services)

    conn.commit()
    conn.close()


if __name__ == '__main__':
    init_db()
