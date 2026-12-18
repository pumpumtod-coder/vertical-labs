#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
p=climb-lab-$$
redis=redis:7-alpine
vol=$p-vol
tmp=$(mktemp -d)
cleanup(){
  for n in db api web apache trigger data restore; do
    docker rm -fv "$p-$n" >/dev/null 2>&1 || true
  done
  docker network rm "$p-back" "$p-front" >/dev/null 2>&1 || true
  docker volume rm "$vol" >/dev/null 2>&1 || true
  docker image rm "$p-copy" >/dev/null 2>&1 || true
  rm -f "$tmp/data.tar" "$tmp/config.conf"
  rmdir "$tmp" || true
}
trap cleanup EXIT
build(){ docker build "$@" > /dev/null || return 1; }
hit(){ curl -fsS --retry 8 --retry-all-errors --retry-delay 1 "http://127.0.0.1:$1/"; }
echo "1. Redis"
docker search --limit 1 redis || echo "Поиск недоступен"
docker run -d --name "$p-db" -p 127.0.0.1::6379 "$redis"
docker ps --filter "name=$p-db"
docker inspect -f '{{.State.Status}}' "$p-db"
docker logs --tail 2 "$p-db"
docker exec "$p-db" redis-cli ping
echo "2–3. Nginx и Apache"
build -t climb-site:1 web
docker history climb-site:1 | sed -n '1,6p'
docker run -d --name "$p-web" -p 127.0.0.1:8110:80 climb-site:1
hit 8110
build -f web/Apache -t climb-apache:1 web
docker run -d --name "$p-apache" -p 127.0.0.1:8111:80 climb-apache:1
hit 8111
echo "4–6. Node, ONBUILD, .dockerignore"
build -t climb-node:1 node
docker run -d --name "$p-api" -p 127.0.0.1:8112:3000 -e NODE_ENV=production climb-node:1
hit 8112
build -t climb-base:1 base
build -f node/Child -t climb-child:1 node
docker run -d --name "$p-trigger" -p 127.0.0.1:8113:3000 climb-child:1
hit 8113
docker exec "$p-trigger" sh -c 'ls /app && test ! -f /app/password.txt'
echo "7. Контейнер данных и экспорт"
docker create --name "$p-data" -v /config "$redis" sh
docker cp config.conf "$p-data:/config/"
docker run --rm --volumes-from "$p-data":ro "$redis" cat /config/config.conf
docker export "$p-data" > "$tmp/data.tar"
docker import "$tmp/data.tar" "$p-copy"
docker run --rm "$p-copy" sh -c 'test ! -f /config/config.conf && echo "Том не попал в export"'
echo "8. Link"
docker run --rm --link "$p-db:cache" "$redis" redis-cli -h cache ping
echo "9. Сети и псевдоним"
docker network create "$p-back"
docker network create "$p-front"
docker network connect "$p-back" "$p-db"
docker network connect --alias db "$p-front" "$p-db"
docker network inspect -f '{{range .Containers}}{{.Name}} {{.IPv4Address}}{{end}}' "$p-back"
docker run --rm --network "$p-front" "$redis" redis-cli -h db ping
docker network disconnect "$p-front" "$p-db"
echo "10. Том Redis"
docker volume create "$vol"
startdb(){
  docker run -d --name "$p-restore" -v "$vol:/data" "$redis" redis-server --appendonly yes
  sleep 2
}
startdb
docker exec "$p-restore" redis-cli set club climb
docker stop "$p-restore"
docker rm "$p-restore"
startdb
value=$(docker exec "$p-restore" redis-cli get club)
echo "GET club = $value"
test "$value" = climb
docker run --rm -v "$vol:/backup:ro" "$redis" sh -c 'ls /backup && ! touch /backup/test'
echo "OK"
