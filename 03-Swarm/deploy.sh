#!/bin/sh
set -eu
cd "$(dirname "$0")"
[ "$#" = 3 ] || { echo "bash deploy.sh DB WEB1 WEB2"; exit 1; }
[ "$1" != "$2" ] && [ "$1" != "$3" ] && [ "$2" != "$3" ] || exit 1
docker node update --label-add climb=db "$1"
docker node update --label-add climb=web "$2"
docker node update --label-add climb=web "$3"
docker stack deploy --resolve-image never -c stack.yml climb
docker stack services climb
