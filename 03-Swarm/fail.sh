#!/bin/sh
set -eu
id=$(docker ps -q --filter label=com.docker.swarm.service.name=climb_web | head -1)
[ -n "$id" ] || { echo "Запустите на узле с веб-репликой"; exit 1; }
echo "Stopping $id"
docker kill "$id"
