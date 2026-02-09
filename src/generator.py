from __future__ import annotations

import json
from urllib import request

from src.schemas import Article


class ArticleGenerator:
    def __init__(
        self,
        model: str,
        api_key: str | None = None,
        base_url: str | None = None,
    ) -> None:
        self.model = model
        self.api_key = api_key
        self.base_url = (base_url or "https://api.openai.com/v1").rstrip("/")

    def generate(self, keyword: str) -> Article:
        if not self.api_key:
            return self._fallback_article(keyword)

        prompt = (
            "请根据给定关键词写一篇适合中文内容平台发布的原创文章。"
            "要求：\n"
            "1) 给出吸引人的标题；\n"
            "2) 正文 800~1200 字；\n"
            "3) 分小标题；\n"
            "4) 结尾给出总结。\n"
            f"关键词：{keyword}\n"
            "输出格式：\n"
            "标题：...\n"
            "正文：..."
        )

        try:
            content = self._request_llm(prompt)
            title, body = self._split_model_output(keyword, content)
            return Article(keyword=keyword, title=title, content=body)
        except Exception:
            return self._fallback_article(keyword)

    def _request_llm(self, prompt: str) -> str:
        payload = {
            "model": self.model,
            "temperature": 0.8,
            "messages": [
                {"role": "system", "content": "你是资深中文作者。"},
                {"role": "user", "content": prompt},
            ],
        }
        req = request.Request(
            url=f"{self.base_url}/chat/completions",
            method="POST",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
        )
        with request.urlopen(req, timeout=60) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        return body["choices"][0]["message"]["content"]

    @staticmethod
    def _split_model_output(keyword: str, content: str) -> tuple[str, str]:
        clean = content.strip()
        if not clean:
            fallback = ArticleGenerator._fallback_article(keyword)
            return fallback.title, fallback.content

        if "正文：" in clean:
            parts = clean.split("正文：", maxsplit=1)
            title_line = parts[0].replace("标题：", "").strip().splitlines()[0].strip("：: ")
            body = parts[1].strip()
            title = title_line or f"关于{keyword}的深度观察"
            return title, body

        lines = [line.strip() for line in clean.splitlines() if line.strip()]
        if len(lines) >= 2:
            title = lines[0].replace("标题：", "").strip("：: ")
            body = "\n".join(lines[1:]).strip()
            return title or f"关于{keyword}的深度观察", body

        return f"关于{keyword}的深度观察", clean

    @staticmethod
    def _fallback_article(keyword: str) -> Article:
        title = f"{keyword}有哪些新机会？这5个趋势值得关注"
        content = f"""引言
{keyword}正在成为越来越多人关注的方向。无论是普通用户还是行业从业者，都希望从中找到新的增长点。

一、先看现状：需求在变化
过去大家对{keyword}的理解较为单一，而现在更强调效率、体验和可持续。需求结构变化，意味着旧方法正在失效。

二、机会来自“场景重构”
真正的机会并非来自概念，而是来自具体场景。当{keyword}能解决真实问题时，用户自然会留下来。

三、内容与信任是关键资产
在信息密度更高的环境中，谁能持续提供高质量内容，谁就更容易建立信任。围绕{keyword}输出可执行的经验，往往更有传播力。

四、执行建议：从小切口开始
建议先从一个细分方向切入，快速验证，再逐步放大。与其一次做大，不如先跑通最小闭环。

结语
总体来说，{keyword}仍处在持续演进阶段。把握趋势、尊重用户、持续优化，才是长期有效的方法。"""
        return Article(keyword=keyword, title=title, content=content)
