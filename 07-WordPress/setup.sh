#!/bin/sh
set -eu
export HOME=/tmp
for i in $(seq 1 60); do
  [ -s wp-config.php ] && break
  sleep 2
done
if ! wp core is-installed; then
  wp core install --url=http://127.0.0.1:8310 --title='Клуб «Вертикаль»' --admin_user=student --admin_email=lab@example.org --admin_password='climb-local-1' --skip-email
fi
wp theme activate climb
for p in contact-form-7 shortcodes-ultimate; do
  if ! wp plugin is-installed "$p"; then wp plugin install "/lab/$p.zip"; fi
  wp plugin activate "$p"
done
wp eval-file /lab/content.php
wp post list --post_type=page,post --post_status=publish --fields=ID,post_type,post_title,post_parent
wp term list category --fields=name,count
