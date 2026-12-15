from feedgrab.fetchers.feishu import blocks_to_markdown
from feedgrab.fetchers.feishu_wiki import _normalize_sidebar_nodes


def test_normalize_sidebar_nodes_extracts_tokens_from_tree_node_uid():
    raw_nodes = [
        {
            "text": "📌 使用指南：如何最高效地学完这套教程（持续更新中）",
            "node_uid": "level=1&rootNodeId=TOC-ROOT&wikiToken=B8VDwLOcdiE3ybkoABMcpGbrn3g",
        },
        {
            "text": "知识猫图解：内容拆解 Agent 提示词",
            "node_uid": "firstLevelWikiToken=UpT6wphAiicrMFkvN0ncZYelnfd&level=2&rootNodeId=TOC-ROOT&wikiToken=ZFJswuByOi5okdkW9qZcrJEwn3b",
        },
    ]

    links = _normalize_sidebar_nodes(
        raw_nodes,
        base_url="https://ycnj2htgnvdy.feishu.cn",
    )

    assert links == [
        {
            "title": "📌 使用指南：如何最高效地学完这套教程（持续更新中）",
            "url": "https://ycnj2htgnvdy.feishu.cn/wiki/B8VDwLOcdiE3ybkoABMcpGbrn3g",
            "token": "B8VDwLOcdiE3ybkoABMcpGbrn3g",
        },
        {
            "title": "知识猫图解：内容拆解 Agent 提示词",
            "url": "https://ycnj2htgnvdy.feishu.cn/wiki/ZFJswuByOi5okdkW9qZcrJEwn3b",
            "token": "ZFJswuByOi5okdkW9qZcrJEwn3b",
        },
    ]


def test_normalize_sidebar_nodes_dedupes_virtual_tree_repeats_and_cleans_titles():
    raw_nodes = [
        {
            "text": "‍⁢​​⁣‌​一、先导篇：为什么应该选 GPT-Image2？ - 飞书云文档",
            "node_uid": "level=1&rootNodeId=TOC-ROOT&wikiToken=Eq4wwiM1piCB7Skqsn9cjUBqnNe",
        },
        {
            "text": "一、先导篇：为什么应该选 GPT-Image2？",
            "node_uid": "level=1&rootNodeId=TOC-ROOT&wikiToken=Eq4wwiM1piCB7Skqsn9cjUBqnNe",
        },
        {
            "title": "旧版锚点节点",
            "url": "https://ycnj2htgnvdy.feishu.cn/wiki/C3pdwDDqPizKjekwXvUcx2sCnNd",
        },
    ]

    links = _normalize_sidebar_nodes(
        raw_nodes,
        base_url="https://ycnj2htgnvdy.feishu.cn",
    )

    assert links == [
        {
            "title": "一、先导篇：为什么应该选 GPT-Image2？",
            "url": "https://ycnj2htgnvdy.feishu.cn/wiki/Eq4wwiM1piCB7Skqsn9cjUBqnNe",
            "token": "Eq4wwiM1piCB7Skqsn9cjUBqnNe",
        },
        {
            "title": "旧版锚点节点",
            "url": "https://ycnj2htgnvdy.feishu.cn/wiki/C3pdwDDqPizKjekwXvUcx2sCnNd",
            "token": "C3pdwDDqPizKjekwXvUcx2sCnNd",
        },
    ]


def test_blocks_to_markdown_renders_feishu_fallback_code_snapshot_as_fenced_code():
    blocks = [
        {
            "type": "fallback",
            "children": [],
            "snapshot": {
                "type": "code",
                "language": "Plain Text",
                "text": {
                    "initialAttributedTexts": {
                        "text": {
                            "0": "主标题：\"为什么你的知识卡片没人收藏\"\n",
                            "1": "模块 1：\"信息太散\"",
                        }
                    }
                },
            },
        }
    ]

    md = blocks_to_markdown(blocks)

    assert md == (
        "````plaintext\n"
        "主标题：\"为什么你的知识卡片没人收藏\"\n"
        "模块 1：\"信息太散\"\n"
        "````"
    )


def test_blocks_to_markdown_uses_four_backticks_for_regular_code_blocks():
    blocks = [
        {
            "type": "code",
            "zoneState": {
                "allText": "帮我做一张关于时间管理的图。\n",
                "content": {
                    "ops": [
                        {"insert": "帮我做一张关于时间管理的图。", "attributes": {}},
                        {"insert": "\n", "attributes": {"fixEnter": "true"}},
                    ]
                },
            },
            "snapshot": {"type": "code", "language": "Plain Text"},
        }
    ]

    md = blocks_to_markdown(blocks)

    assert md == "````plaintext\n帮我做一张关于时间管理的图。\n````"


def test_blocks_to_markdown_uses_snapshot_row_and_column_ids_for_feishu_tables():
    def text_block(text: str):
        return {
            "type": "text",
            "children": [],
            "zoneState": {
                "allText": text + "\n",
                "content": {
                    "ops": [
                        {"insert": text, "attributes": {}},
                        {"insert": "\n", "attributes": {"fixEnter": "true"}},
                    ]
                },
            },
            "snapshot": {"type": "text"},
        }

    def cell(text: str):
        return {
            "type": "table_cell",
            "children": [text_block(text)],
            "snapshot": {"type": "table_cell"},
        }

    blocks = [
        {
            "type": "table",
            "children": [
                cell("列1"),
                cell("列2"),
                cell("列3"),
                cell("值A"),
                cell("值B"),
                cell("值C"),
            ],
            "snapshot": {
                "type": "table",
                "rows_id": ["row1", "row2"],
                "columns_id": ["col1", "col2", "col3"],
            },
        }
    ]

    md = blocks_to_markdown(blocks)

    assert md == (
        "| 列1 | 列2 | 列3 |\n"
        "| --- | --- | --- |\n"
        "| 值A | 值B | 值C |"
    )


def test_fetch_feishu_tries_playwright_without_session_for_public_docs(monkeypatch, tmp_path):
    import asyncio
    from feedgrab.fetchers import feishu

    monkeypatch.setattr(feishu, "_is_api_available", lambda: False)
    monkeypatch.setattr(feishu, "get_session_dir", lambda: str(tmp_path))
    monkeypatch.setattr("feedgrab.config.feishu_cdp_enabled", lambda: False)

    called = {}

    async def fake_playwright(url: str):
        called["playwright_url"] = url
        return {"title": "Public Doc", "content": "full content", "url": url}

    async def fail_export(*args, **kwargs):
        raise AssertionError("export API should not run without session")

    monkeypatch.setattr(feishu, "_fetch_via_playwright", fake_playwright)
    monkeypatch.setattr(feishu, "_fetch_via_export_api", fail_export)

    result = asyncio.run(
        feishu.fetch_feishu("https://example.feishu.cn/wiki/BL57waNEFibw5HkmlAacfwH2n6g")
    )

    assert called["playwright_url"] == "https://example.feishu.cn/wiki/BL57waNEFibw5HkmlAacfwH2n6g"
    assert result["content"] == "full content"


def test_fetch_feishu_falls_back_to_jina_when_anonymous_playwright_fails(monkeypatch, tmp_path):
    import asyncio
    from feedgrab.fetchers import feishu
    from feedgrab.fetchers import jina

    monkeypatch.setattr(feishu, "_is_api_available", lambda: False)
    monkeypatch.setattr(feishu, "get_session_dir", lambda: str(tmp_path))
    monkeypatch.setattr("feedgrab.config.feishu_cdp_enabled", lambda: False)

    async def fail_playwright(url: str):
        raise RuntimeError("Playwright unavailable")

    async def fail_export(*args, **kwargs):
        raise AssertionError("export API should not run without session")

    monkeypatch.setattr(feishu, "_fetch_via_playwright", fail_playwright)
    monkeypatch.setattr(feishu, "_fetch_via_export_api", fail_export)
    monkeypatch.setattr(
        jina,
        "fetch_via_jina",
        lambda url: {"title": "Jina Doc", "content": "x" * 100, "author": ""},
    )

    result = asyncio.run(
        feishu.fetch_feishu("https://example.feishu.cn/wiki/BL57waNEFibw5HkmlAacfwH2n6g")
    )

    assert result["title"] == "Jina Doc"
    assert result["content"] == "x" * 100
