<?php
add_action('after_setup_theme', function(){
    add_theme_support('title-tag');
    register_nav_menu('main', 'Главное меню');
});
add_action('widgets_init', function(){
    register_sidebar(['name'=>'Правая колонка','id'=>'side','before_widget'=>'<section>','after_widget'=>'</section>','before_title'=>'<h2>','after_title'=>'</h2>']);
});
add_action('wp_enqueue_scripts',function(){wp_enqueue_style('club',get_stylesheet_uri());});
add_filter('widget_text','do_shortcode');
add_filter('wpcf7_skip_mail','__return_true');
