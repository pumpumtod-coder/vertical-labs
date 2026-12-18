Клуб «Вертикаль». Маршруты по сложности. В терминале из этой папки выполните
docker compose up --build --exit-code-from demo
docker compose down -v

Дополнительно можно запустить команды mongosh отдельно
docker compose up -d --wait db
docker compose cp shell.js db:/tmp/shell.js
docker compose exec db mongosh --quiet /tmp/shell.js
docker compose down -v

Если уже есть локальная MongoDB на порту 27017, достаточно
python -m pip install -r requirements.txt
python crud.py

Скрипт каждый раз создаёт и удаляет свою временную коллекцию. После delete_one поиск возвращает None.
