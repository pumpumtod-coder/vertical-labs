<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><?php wp_head(); ?></head>
<body <?php body_class(); ?>><?php wp_body_open(); ?>
<header><a href="<?php echo esc_url(home_url('/')); ?>"><b><?php bloginfo('name'); ?></b></a>
<?php wp_nav_menu(['theme_location'=>'main','container'=>'nav']); ?></header>
<main><div>
<?php while(have_posts()): the_post(); ?>
<article><h1><?php the_title(); ?></h1><?php the_content(); ?></article>
<?php endwhile; ?></div>
<aside><?php dynamic_sidebar('side'); ?><h2>Журнал</h2>
<?php foreach(get_categories() as $cat): ?>
<h3><?php echo esc_html($cat->name); ?></h3>
<?php foreach(get_posts(['cat'=>$cat->term_id]) as $entry): ?>
<a href="<?php echo esc_url(get_permalink($entry)); ?>"><?php echo esc_html($entry->post_title); ?></a>
<?php endforeach; endforeach; ?></aside></main>
<footer><?php bloginfo('description'); ?></footer><?php wp_footer(); ?></body></html>
