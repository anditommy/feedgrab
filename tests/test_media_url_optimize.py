# -*- coding: utf-8 -*-
"""v0.23.0 utils.media — URL 优化测试 (P2-1: Twitter avatar 原图)"""

from feedgrab.utils.media import _optimize_url


# ---------------------------------------------------------------------------
# P2-1: Twitter avatar 原图替换 (_normal/_bigger/_mini/_400x400 → 原图)
# ---------------------------------------------------------------------------


def test_twitter_avatar_normal_to_original():
    url = "https://pbs.twimg.com/profile_images/1234567890/abc_normal.jpg"
    assert _optimize_url(url, "twitter") == (
        "https://pbs.twimg.com/profile_images/1234567890/abc.jpg"
    )


def test_twitter_avatar_bigger_to_original():
    url = "https://pbs.twimg.com/profile_images/9876/xyz_bigger.png"
    assert _optimize_url(url, "twitter") == (
        "https://pbs.twimg.com/profile_images/9876/xyz.png"
    )


def test_twitter_avatar_mini_to_original():
    url = "https://pbs.twimg.com/profile_images/55/foo_mini.jpeg"
    assert _optimize_url(url, "twitter") == (
        "https://pbs.twimg.com/profile_images/55/foo.jpeg"
    )


def test_twitter_avatar_400x400_to_original():
    url = "https://pbs.twimg.com/profile_images/77/bar_400x400.webp"
    assert _optimize_url(url, "twitter") == (
        "https://pbs.twimg.com/profile_images/77/bar.webp"
    )


def test_twitter_avatar_with_query_preserves_query():
    url = "https://pbs.twimg.com/profile_images/77/bar_normal.jpg?foo=bar"
    assert _optimize_url(url, "twitter") == (
        "https://pbs.twimg.com/profile_images/77/bar.jpg?foo=bar"
    )


def test_twitter_media_url_unchanged_by_avatar_logic():
    # 媒体 URL 走 name=orig 分支，不受头像分支影响
    url = "https://pbs.twimg.com/media/GxYz.jpg?name=small"
    out = _optimize_url(url, "twitter")
    assert "name=orig" in out
    assert "profile_images" not in out


def test_twitter_non_avatar_url_unchanged():
    url = "https://example.com/some/profile_images/x_normal.jpg"
    # 非 pbs.twimg.com 不应被替换
    assert _optimize_url(url, "twitter") == url


# ---------------------------------------------------------------------------
# Cross-platform CDN high-res upgrades (borrowed from RHClipper site-adapters)
# ---------------------------------------------------------------------------


def test_pinterest_upgrades_to_originals_and_skips_avatars():
    assert _optimize_url("https://i.pinimg.com/564x/ab/cd/ef/123.jpg", "web") == (
        "https://i.pinimg.com/originals/ab/cd/ef/123.jpg"
    )
    avatar = "https://i.pinimg.com/75x75_RS/ab/cd/ef/avatar.jpg"
    assert _optimize_url(avatar, "web") == avatar


def test_behance_upgrades_project_module_to_max_3840():
    assert _optimize_url(
        "https://mir-s3-cdn-cf.behance.net/project_modules/1400/abc123.jpg", "web"
    ) == "https://mir-s3-cdn-cf.behance.net/project_modules/max_3840/abc123.jpg"
    assert _optimize_url(
        "https://mir-s3-cdn-cf.behance.net/project_modules/disp_webp/abc123.webp", "web"
    ) == "https://mir-s3-cdn-cf.behance.net/project_modules/max_3840_webp/abc123.webp"


def test_dribbble_strips_transform_params():
    out = _optimize_url(
        "https://cdn.dribbble.com/userupload/12345/file/original-abc.png?resize=400x300&vertical=center",
        "web",
    )
    assert out == "https://cdn.dribbble.com/userupload/12345/file/original-abc.png"


def test_huaban_and_zcool_strip_transforms():
    assert _optimize_url("https://hbimg.huaban.com/abcdef_fw658webp", "web") == (
        "https://hbimg.huaban.com/abcdef"
    )
    assert _optimize_url(
        "https://img.zcool.cn/community/01abc.jpg?x-oss-process=image/resize,w_1280", "web"
    ) == "https://img.zcool.cn/community/01abc.jpg"


def test_artstation_upgrades_to_4k():
    assert _optimize_url(
        "https://cdna.artstation.com/p/assets/images/images/001/002/003/medium/art.jpg", "web"
    ) == "https://cdna.artstation.com/p/assets/images/images/001/002/003/4k/art.jpg"


def test_unsplash_and_pexels_strip_resize_params():
    assert _optimize_url(
        "https://images.unsplash.com/photo-12345?w=800&q=80&auto=format&fit=crop", "web"
    ) == "https://images.unsplash.com/photo-12345"
    assert _optimize_url(
        "https://images.pexels.com/photos/12345/pexels-photo-12345.jpeg?auto=compress&cs=tinysrgb&w=600",
        "web",
    ) == "https://images.pexels.com/photos/12345/pexels-photo-12345.jpeg"
