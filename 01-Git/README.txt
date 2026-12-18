Просмотр готовой истории в этой папке
git clone project.bundle project
cd project
git log --graph --all --oneline
git show v0.01

Повторить всё с нуля в новой папке из 01-Git
python practice.py demo
Для ручного разрешения второго конфликта установите Meld и добавьте --meld в конце.
По умолчанию конфликт 3.txt разрешается выбором одной версии.
В session.txt сохранён вывод команд. В mail лежат два патча. Учебный origin — локальная папка.

Для GitHub создайте пустой приватный репозиторий https://github.com/new без README.
В Git Bash проверьте ssh -T git@github.com
Если ключа нет, создайте отдельный ключ командой ssh-keygen -t ed25519 -f ~/.ssh/lab_climb
Добавьте содержимое файла lab_climb.pub в https://github.com/settings/keys и выполните
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/lab_climb
Чтобы отправить весь распакованный комплект, в папке 01-Git выполните python upload.py
После проверки списка файлов введите YES. Нужен пустой приватный репозиторий.

Если нужна только первая работа, вместо upload.py внутри project подставьте SSH-адрес своего репозитория
git remote add github git@github.com:LOGIN/REPO.git
git push -u github master
git push github --tags
git push github refs/remotes/origin/1:refs/heads/1 refs/remotes/origin/draft:refs/heads/draft refs/remotes/origin/patches:refs/heads/patches
Для совместной части владелец приглашает второго участника через Settings → Collaborators.
Второй клонирует репозиторий, правит файл и выполняет git add . , git commit -m "Review" и git push.
Владелец получает изменения командой git pull --ff-only и смотрит git log -3.
