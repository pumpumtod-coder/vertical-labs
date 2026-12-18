Клуб «Вертикаль». Локально из этой папки при установленном Node.js
node v1/server.js
Откройте http://127.0.0.1:5010/?n=5 . Остановите Ctrl+C и выполните
node v2/server.js
Обновите страницу. Цена пяти билетов с учётом скидки составит 2025 ₽.

Публикация двух версий в новом пустом приложении Heroku (может потребоваться оплата)
Установите Git и Heroku CLI, зайдите в https://dashboard.heroku.com/apps и создайте приложение для Heroku Git (Cedar).
Вместо APP укажите его имя. В терминале из этой папки выполните
git clone app.bundle app
cd app
heroku login
heroku git:remote -a APP
git push heroku refs/tags/v1:refs/heads/main
heroku open
После проверки первой версии выполните
git push heroku main
heroku releases
heroku open
Для проверки ошибок используйте heroku logs --tail. Остановить веб-процесс можно командой heroku ps:scale web=0.
Проверьте биллинг и удалите ненужное приложение через Settings после показа.
Инструкция https://devcenter.heroku.com/articles/git
