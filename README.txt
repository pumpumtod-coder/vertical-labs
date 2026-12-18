Клуб «Вертикаль»
Подсчёт посещений, групповые билеты и сложность маршрутов.

Распакуйте архив. Команды запускайте из папки соответствующей работы.
В каждой папке есть README.txt. Результаты проверок — result.txt, у Git — session.txt.

1. Git       git clone project.bundle project
             git -C project log --all --graph --oneline
2. Docker    bash run.sh   (Linux, Docker и curl)
3. Swarm     Три узла Docker. Порядок запуска и тест сбоя в 03-Swarm/README.txt.
4. Dropbox   start.cmd или python cloud.py. «Войти» для VerticalLab7126, «Демо» для показа без сети.
5. Heroku    node v2/server.js  →  http://127.0.0.1:5010/
             Обе версии проверены локально. Публикация на Heroku отдельно и может быть платной.
6. MongoDB   docker compose up --build --exit-code-from demo
7. WordPress docker compose up -d site
             docker compose run --rm setup
             http://127.0.0.1:8310/   Снимок главной страницы — site.png.

Для первого запуска контейнеров нужен интернет. Примеры рассчитаны на Python 3.10+, Node.js 22+ и Docker Compose v2.

Приватный репозиторий комплекта
https://github.com/pumpumtod-coder/vertical-labs
