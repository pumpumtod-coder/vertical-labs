<?php
if (get_option('lab_climb_ready')) { echo "Сайт уже заполнен.\n";return; }
update_option('blog_public',0);
update_option('blogdescription','Клуб «Вертикаль». Разминка и Трасса');
update_option('timezone_string','');
update_option('gmt_offset',9);
update_option('date_format','d.m.Y');
require_once ABSPATH.'wp-admin/includes/media.php';
require_once ABSPATH.'wp-admin/includes/file.php';
require_once ABSPATH.'wp-admin/includes/image.php';
function ensure_lab($v){
    if(is_wp_error($v)) WP_CLI::error($v->get_error_message());
    return $v;
}
function asset_lab($file,$caption){
    $temp=wp_tempnam($file);
    copy('/lab/'.$file,$temp);
    $id=ensure_lab(media_handle_sideload(['name'=>$file,'tmp_name'=>$temp],0,$caption));
    wp_update_post(['ID'=>$id,'post_content'=>$caption]);
    update_post_meta($id,'_wp_attachment_image_alt',$caption);
    return esc_url(wp_get_attachment_url($id));
}
$rows=json_decode(file_get_contents('/lab/data.json'),true);
$old=get_posts(['post_type'=>['page','post'],'post_status'=>['publish','draft'],'numberposts'=>-1]);
if(count($old)>3) WP_CLI::error('Требуется чистая учебная установка.');
foreach($old as $sample){
    if(in_array($sample->post_name,['sample-page','hello-world','privacy-policy',''])) wp_trash_post($sample->ID);
}
$cat1=(int)get_option('default_category');
ensure_lab(wp_update_term($cat1,'category',['name'=>'Техника','slug'=>'practice']));
$cat2=ensure_lab(wp_insert_term('Встречи','category',['slug'=>'events']))['term_id'];
$clip=asset_lab('lesson.mp4','Клуб «Вертикаль». Три этапа занятия');
$menu=ensure_lab(wp_create_nav_menu('Основное'));
$ids=[];
foreach($rows as $i=>$row){
    [$title,$text,$task,$time]=$row;
    $image=asset_lab("card$i.png","$title. $task — $time");
    $html="<p>$text</p><img src='$image' alt='$title. $task — $time'>";
    $html.="<h2>План занятия</h2><table><tr><th>Этап</th><th>Объём</th></tr><tr><td>$task</td><td>$time</td></tr></table>";
    $html.="<h3>Как проходит встреча</h3><video controls preload='metadata' src='$clip'></video>";
    if($i<3) $html.="\n[su_note note_color='#f2f3ef']Возьмите удобную одежду и сменную обувь.[/su_note]\n[su_spoiler title=\"Как записаться?\"]Выберите день в форме регистрации и укажите имя и почту.[/su_spoiler]";
    if($i===2) $html.='<h2>Место встречи</h2><iframe title="Яндекс Карты" src="https://yandex.ru/map-widget/v1/?ll=37.5455,55.7157&amp;z=15&amp;pt=37.5455,55.7157,pm2rdm" loading="lazy"></iframe>';
    $post=['post_type'=>$i<3?'page':'post','post_title'=>$title,'post_status'=>'publish','post_name'=>'club-'.($i+1),'post_content'=>$html];
    if($i===2) $post['post_parent']=$ids[1];
    if($i>=3) $post['post_category']=[$i<6?$cat1:$cat2];
    $ids[]=ensure_lab(wp_insert_post($post,true));
    if($i<3){
        $mid=ensure_lab(wp_update_nav_menu_item($menu,0,[
          'menu-item-title'=>$i===0?'Главная':$title,'menu-item-type'=>'post_type','menu-item-object'=>'page',
          'menu-item-object-id'=>$ids[$i],'menu-item-status'=>'publish','menu-item-parent-id'=>$i==2?$parent:0]));
        if($i===1)$parent=$mid;
    }
}
set_theme_mod('nav_menu_locations',['main'=>$menu]);
update_option('show_on_front','page');
update_option('page_on_front',$ids[0]);
$form=WPCF7_ContactForm::get_template(['title'=>'Запись на занятие']);
$props=$form->get_properties();
$props['form']='<label>Имя [text* your-name]</label>
<label>Почта [email* your-email]</label>
<label>День [select* day "Среда" "Суббота"]</label>
[submit "Записаться"]';
$props['mail']['body']="[your-name]\n[your-email]\n[day]";
$props['messages']['mail_sent_ok']='Форма проверена. Учебная отправка без письма.';
$form->set_properties($props);
$form->save();
$widgets=get_option('widget_text',[]);
$widgets[81]=['title'=>'Запись на занятие','text'=>'[contact-form-7 id="'.$form->id().'"]','filter'=>false];
$widgets['_multiwidget']=1;
update_option('widget_text',$widgets);
$bars=wp_get_sidebars_widgets();
$bars['side']=['text-81'];
wp_set_sidebars_widgets($bars);
update_option('lab_climb_ready',1);
