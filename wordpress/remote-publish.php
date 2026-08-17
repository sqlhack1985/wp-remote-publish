<?php
/**
 * WordPress Remote Publish Endpoint (open source)
 *
 * Upload next to wp-load.php (WordPress root) or under wp-content/.
 * Set RP_SECRET to a long random string, then call with header X-RP-Secret.
 *
 * Actions: ping | info | categories | publish
 */
declare(strict_types=1);

// CHANGE THIS before upload. Never commit a real production secret.
define('RP_SECRET', '__RP_SECRET__');

$wp_load_candidates = [
    __DIR__ . '/wp-load.php',
    __DIR__ . '/../wp-load.php',
    __DIR__ . '/../../wp-load.php',
    __DIR__ . '/../../../wp-load.php',
];

header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, X-RP-Secret');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(204);
    exit;
}

function rp_json(array $data, int $code = 200): void
{
    http_response_code($code);
    echo json_encode($data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    exit;
}

function rp_read_body(): array
{
    $raw = file_get_contents('php://input');
    if ($raw === false || $raw === '') {
        return $_POST ?: [];
    }
    $json = json_decode($raw, true);
    return is_array($json) ? $json : ($_POST ?: []);
}

function rp_categories(): array
{
    $terms = get_categories([
        'hide_empty' => false,
        'orderby' => 'name',
        'order' => 'ASC',
    ]);
    $list = [];
    foreach ($terms as $term) {
        $list[] = [
            'id' => (int) $term->term_id,
            'name' => (string) $term->name,
            'slug' => (string) $term->slug,
            'parent' => (int) $term->parent,
            'count' => (int) $term->count,
        ];
    }
    return $list;
}

function rp_site_info(): array
{
    $home = home_url('/');
    $host = (string) (parse_url($home, PHP_URL_HOST) ?: '');
    return [
        'ok' => true,
        'name' => get_bloginfo('name'),
        'site' => $home,
        'domain' => $host,
        'version' => get_bloginfo('version'),
        'charset' => get_bloginfo('charset'),
        'language' => get_bloginfo('language'),
        'categories' => rp_categories(),
    ];
}

$body = rp_read_body();
$secret = (string) ($_SERVER['HTTP_X_RP_SECRET'] ?? ($body['secret'] ?? ''));

if (RP_SECRET === '__RP_SECRET__' || RP_SECRET === '' || RP_SECRET === '请修改为随机长密钥') {
    rp_json(['ok' => false, 'error' => 'Secret not initialized: set RP_SECRET before upload'], 500);
}

if (!hash_equals(RP_SECRET, $secret)) {
    rp_json(['ok' => false, 'error' => 'Invalid secret'], 401);
}

$wp_loaded = false;
foreach ($wp_load_candidates as $candidate) {
    if (is_file($candidate)) {
        require_once $candidate;
        $wp_loaded = true;
        break;
    }
}

if (!$wp_loaded) {
    rp_json(['ok' => false, 'error' => 'wp-load.php not found; place this file in WP root or wp-content'], 500);
}

$action = (string) ($body['action'] ?? ($_GET['action'] ?? 'info'));

switch ($action) {
    case 'ping':
    case 'info':
        rp_json(array_merge(rp_site_info(), ['action' => $action]));

    case 'categories':
        rp_json(['ok' => true, 'categories' => rp_categories()]);

    case 'publish':
        $title = trim((string) ($body['title'] ?? ''));
        $content = (string) ($body['content'] ?? '');
        $category_id = (int) ($body['category_id'] ?? 0);
        $status = (string) ($body['status'] ?? 'publish');
        $slug_in = trim((string) ($body['slug'] ?? ''));
        $author_id = (int) ($body['author_id'] ?? 1);

        if ($title === '') {
            rp_json(['ok' => false, 'error' => 'title is required'], 400);
        }
        if ($content === '') {
            rp_json(['ok' => false, 'error' => 'content is required'], 400);
        }
        if (!in_array($status, ['publish', 'draft', 'pending', 'private'], true)) {
            $status = 'publish';
        }
        if ($author_id <= 0) {
            $author_id = 1;
        }

        $clean_title = wp_strip_all_tags($title);
        $clean_title = trim(preg_replace('/\s+/u', ' ', $clean_title) ?? $clean_title);
        $slug = $slug_in !== '' ? sanitize_title($slug_in) : sanitize_title($clean_title);
        if ($slug === '') {
            $slug = 'post-' . time();
        }

        $postarr = [
            'post_title' => $clean_title,
            'post_name' => $slug,
            'post_content' => $content,
            'post_status' => $status,
            'post_type' => 'post',
            'post_author' => $author_id,
        ];
        if ($category_id > 0) {
            $postarr['post_category'] = [$category_id];
        }

        $post_id = wp_insert_post($postarr, true);
        if (is_wp_error($post_id)) {
            rp_json(['ok' => false, 'error' => $post_id->get_error_message()], 500);
        }

        wp_update_post([
            'ID' => (int) $post_id,
            'post_name' => wp_unique_post_slug($slug, (int) $post_id, $status, 'post', 0),
        ]);

        clean_post_cache((int) $post_id);

        rp_json([
            'ok' => true,
            'post_id' => (int) $post_id,
            'url' => get_permalink((int) $post_id),
            'slug' => get_post_field('post_name', (int) $post_id),
            'edit_url' => admin_url('post.php?post=' . (int) $post_id . '&action=edit'),
            'title' => $clean_title,
            'category_id' => $category_id,
            'status' => $status,
        ]);

    default:
        rp_json(['ok' => false, 'error' => 'unknown action: ' . $action], 400);
}
