#!/bin/sh
set -eu
docker node ls
docker stack services climb
docker stack ps climb --format '{{.Name}} {{.Node}} {{.CurrentState}} {{.Error}}'
for n in 1 2 3 4 5 6; do
  curl -fsS --max-time 4 http://127.0.0.1:80/
  echo
done
