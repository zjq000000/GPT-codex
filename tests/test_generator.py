from src.generator import ArticleGenerator


def test_fallback_article_contains_keyword() -> None:
    article = ArticleGenerator(model="dummy").generate("人工智能")
    assert "人工智能" in article.title
    assert "人工智能" in article.content


def test_split_model_output() -> None:
    text = "标题：测试标题\n正文：第一段\n第二段"
    title, body = ArticleGenerator._split_model_output("测试", text)
    assert title == "测试标题"
    assert "第一段" in body
