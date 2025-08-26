import sqlite3
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from datetime import datetime

TELEGRAM_BOT_TOKEN = '7462560550:AAEN0K4Iw316TOqdivuELgCuXJJFAZjaruw'

# Функция для инициализации базы данных
def init_db():
    conn = sqlite3.connect('bot_database.db')
    cursor = conn.cursor()

    # Создание таблицы услуг, если она не существует
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS services (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        price TEXT NOT NULL
    )
    ''')

    # Создание таблицы заявок, если она не существует
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fio TEXT NOT NULL,
        phone TEXT NOT NULL,
        order_description TEXT NOT NULL,
        request_date TEXT NOT NULL
    )
    ''')

    conn.commit()
    conn.close()

# Функция для получения услуг и цен (для пользователей)
async def services(update: Update, context: ContextTypes.DEFAULT_TYPE):
    conn = sqlite3.connect('bot_database.db')
    cursor = conn.cursor()

    cursor.execute('SELECT name, price FROM services')
    services = cursor.fetchall()

    if services:
        response = "✨ Услуги и цены Hadisoft:\n"
        for service in services:
            response += f"- {service[0]} - {service[1]}\n"
        response += "\n/start - вернуться в меню.\n/order - Оформить заявку."
    else:
        response = "❌ Нет доступных услуг."

    await update.message.reply_text(response)
    conn.close()

# Функция для получения информации о компании
async def info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    company_info = (
        "🏢 Информация о компании Хадисофт:\n"
        "- Деятельность: Разработка программного обеспечения и веб-сайтов на любой вкус.\n"
        "- Директор: Ижаев Узеир Расулович.\n"
        "- Контактный номер: +7 (999) 123-45-67.\n"
        "- Email: hadisoft1@gmail.com\n"
        "- Адрес: КЧР, г.Черкесск, ул.Космонавтов, д.27.\n"
    )
    await update.message.reply_text(company_info)

# Функция для получения приветственного сообщения
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    company_info = "👋 Привет! Меня зовут Стартап и я твой бот-помощник!"
    commands_info_user = (
        "Доступные команды для пользователей:\n"
        "/services - Просмотр всех услуг и цен\n"
        "/order - Оформить заявку\n"
        "/info - Узнать информацию о компании. 📄\n"
        "/help - Получить список команд."
    )

    await update.message.reply_text(f"{company_info}\n\n{commands_info_user}")

# Функция для отображения списка команд
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = (
        "🆘 Доступные команды:\n"
        "/start - Приветственное сообщение\n"
        "/services - Просмотр всех услуг и цен\n"
        "/order - Оформить заявку\n"
        "/info - Узнать информацию о компании\n"
        "/help - Получить список команд\n"
        "/admin - Команды для администратора (только для администраторов)"
    )
    await update.message.reply_text(help_text)

# Функция для оформления заявки
async def order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📝 Пожалуйста, введите ваше ФИО, номер телефона и описание заказа через запятую.\n"
                                    "/start - вернуться в меню")

# Обработка заявки
async def handle_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        fio, phone, order_description = update.message.text.split(',')
        request_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn = sqlite3.connect('bot_database.db')
        cursor = conn.cursor()

        cursor.execute('INSERT INTO requests (fio, phone, order_description, request_date) VALUES (?, ?, ?, ?)',
                       (fio.strip(), phone.strip(), order_description.strip(), request_date))
        conn.commit()
        conn.close()

        await update.message.reply_text("✅ Ваша заявка успешно оформлена! Скоро с Вами свяжется наш сотрудник\n/start - вернуться в меню.")
    except ValueError:
        await update.message.reply_text(
            "⚠️ Пожалуйста, используйте правильный формат: ФИО, номер телефона, описание заказа.")
    except sqlite3.Error as e:
        await update.message.reply_text(f"❌ Произошла ошибка при обработке заявки: {e}")

# Функция для админа
async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.username == 'KonohovaR':
        admin_commands = (
            "👨‍💼 Команды для администратора:\n"
            "/requests - Отправленные заявки с ID\n"
            "/view_services - Просмотреть информацию об услугах\n"
            "/add_service <имя услуги> <цена> - Добавить новую услугу.\n"
            "/delete_service <ID> - Удалить услугу по ID.\n"
        )
        await update.message.reply_text(admin_commands)
    else:
        await update.message.reply_text("❌ У вас нет доступа к этой команде.")

# Функция для добавления новой услуги
async def add_service(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2:
        await update.message.reply_text("⚠️ Используйте: /add_service <имя услуги> <цена>")
        return

    service_name = " ".join(context.args[:-1])  # Объединяем все аргументы, кроме последнего
    service_price = context.args[-1]

    conn = sqlite3.connect('bot_database.db')
    cursor = conn.cursor()

    cursor.execute('INSERT INTO services (name, price) VALUES (?, ?)', (service_name, service_price))
    conn.commit()
    conn.close()

    await update.message.reply_text(f"✅ Услуга '{service_name}' успешно добавлена.")

# Функция для удаления услуги
async def delete_service(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) != 1:
        await update.message.reply_text("⚠️ Используйте: /delete_service <ID>")
        return

    service_id = context.args[0]
    conn = sqlite3.connect('bot_database.db')
    cursor = conn.cursor()

    cursor.execute('DELETE FROM services WHERE id = ?', (service_id,))
    conn.commit()

    if cursor.rowcount > 0:
        await update.message.reply_text(f"✅ Услуга с ID {service_id} успешно удалена.")
    else:
        await update.message.reply_text(f"❌ Услуга с ID {service_id} не найдена.")

    conn.close()

# Функция для просмотра заявок администратором
async def view_requests(update: Update, context: ContextTypes.DEFAULT_TYPE):
    conn = sqlite3.connect('bot_database.db')
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM requests')
    requests = cursor.fetchall()

    if requests:
        response = "📋 Список заявок:\n"
        for req in requests:
            response += f"\nID: {req[0]}, ФИО: {req[1]}, Телефон: {req[2]}, Описание: {req[3]}, Дата: {req[4]}\n"
        response += "\n/delete_request <ID> - Удалить заявку по ID."
    else:
        response = "❌ Нет новых заявок."

    await update.message.reply_text(response)
    conn.close()

# Функция для просмотра услуг администратором
async def view_services_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    conn = sqlite3.connect('bot_database.db')
    cursor = conn.cursor()

    cursor.execute('SELECT id, name, price FROM services')
    services = cursor.fetchall()

    if services:
        response = "✨ Услуги и цены Hadisoft:\n"
        for service in services:
            response += f"ID: {service[0]}, Услуга: {service[1]} - {service[2]}\n"
    else:
        response = "❌ Нет доступных услуг.\n"

    await update.message.reply_text(response)
    conn.close()

# Функция для удаления заявки администратором
async def delete_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) != 1:
        await update.message.reply_text("⚠️ Используйте: /delete_request <ID заявки>")
        return

    request_id = context.args[0]
    conn = sqlite3.connect('bot_database.db')
    cursor = conn.cursor()

    cursor.execute('DELETE FROM requests WHERE id = ?', (request_id,))
    conn.commit()

    if cursor.rowcount > 0:
        await update.message.reply_text(f"✅ Заявка с ID {request_id} успешно удалена.")
    else:
        await update.message.reply_text(f"❌ Заявка с ID {request_id} не найдена.")

    conn.close()

# Запуск бота
def main():
    init_db()  # Инициализация базы данных
    application = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("services", services))
    application.add_handler(CommandHandler("order", order))
    application.add_handler(CommandHandler("info", info))  # Команда для информации о компании
    application.add_handler(CommandHandler("help", help_command))  # Команда помощи
    application.add_handler(CommandHandler("admin", admin))
    application.add_handler(CommandHandler("requests", view_requests))  # Обработка команд для просмотра заявок
    application.add_handler(CommandHandler("view_services", view_services_admin))  # Команда для просмотра услуг администратором
    application.add_handler(CommandHandler("delete_request", delete_request))
    application.add_handler(CommandHandler("add_service", add_service))  # Команда для добавления услуги
    application.add_handler(CommandHandler("delete_service", delete_service))  # Команда для удаления услуги

    # Обработка текстовых сообщений для оформления заявки
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_request))

    # Запуск бота
    application.run_polling()

if __name__ == '__main__':
    main()
