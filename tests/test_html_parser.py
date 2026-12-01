from seoskill.html_parser import parse_html


def test_extracts_metadata_headings_links_images_and_schema() -> None:
    html = """
    <!doctype html>
    <html lang="en"><head>
      <title>Example page</title>
      <meta name="description" content="A useful description">
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <meta property="og:title" content="Open Graph title">
      <link rel="canonical" href="https://example.com/page">
      <script type="application/ld+json">{"@context":"https://schema.org","@type":"Article"}</script>
    </head><body>
      <h1>Main heading</h1><h2>Section heading</h2>
      <a href="/next"><strong>Read next</strong></a>
      <img src="hero.jpg" alt="Hero image">
    </body></html>
    """
    page = parse_html(html)
    assert page.title == "Example page"
    assert page.description == "A useful description"
    assert page.canonical == "https://example.com/page"
    assert page.html_lang == "en"
    assert page.viewport is not None
    assert page.h1 == ["Main heading"]
    assert page.headings["h2"] == ["Section heading"]
    assert page.links == [{"href": "/next", "text": "Read next"}]
    assert page.images == [{"src": "hero.jpg", "alt": "Hero image"}]
    assert page.schema_types == ["Article"]
    assert page.schema_errors == 0
    assert page.word_count >= 7


def test_counts_invalid_json_ld_and_multiple_types() -> None:
    page = parse_html(
        '<script type="application/ld+json">{invalid}</script>'
        '<script type="application/ld+json">[{"@type":"Product"},{"@type":["Offer","Thing"]}]</script>'
    )
    assert page.schema_errors == 1
    assert page.schema_types == ["Product", "Offer", "Thing"]


def test_excludes_script_style_and_template_content_from_word_count() -> None:
    page = parse_html(
        "<script>tracking pixels analytics dashboard</script>"
        "<style>large css layout responsive grid typography</style>"
        "<template>hidden component sample text</template>"
        "<p>Visible page copy</p>"
    )
    assert page.word_count == 3
