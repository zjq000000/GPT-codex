from __future__ import annotations

import argparse
from pathlib import Path

from src.config import load_settings
from src.generator import ArticleGenerator



def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="百家号自动生成并保存草稿")
    parser.add_argument("--keyword", type=str, help="单个关键词")
    parser.add_argument("--keywords-file", type=str, help="关键词文件，每行一个")
    parser.add_argument("--count", type=int, default=1, help="每个关键词生成几篇")
    return parser.parse_args()



def load_keywords(keyword: str | None, keywords_file: str | None) -> list[str]:
    if keyword:
        return [keyword]

    if keywords_file:
        file = Path(keywords_file)
        if not file.exists():
            raise FileNotFoundError(f"关键词文件不存在: {keywords_file}")
        return [line.strip() for line in file.read_text(encoding="utf-8").splitlines() if line.strip()]

    raise ValueError("请提供 --keyword 或 --keywords-file")



def main() -> None:
    args = parse_args()
    settings = load_settings()
    keywords = load_keywords(args.keyword, args.keywords_file)

    generator = ArticleGenerator(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url,
    )
    from src.baijiahao_publisher import BaijiahaoPublisher

    publisher = BaijiahaoPublisher(
        cookie_file=settings.cookie_file,
        publish_url=settings.publish_url,
        headless=settings.headless,
        delay_seconds=settings.operation_delay_seconds,
    )

    for kw in keywords:
        for i in range(args.count):
            article = generator.generate(kw)
            publisher.save_to_draft(article)
            print(f"[{kw}] 第 {i + 1} 篇已保存到草稿：{article.title}")


if __name__ == "__main__":
    main()
