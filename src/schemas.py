from dataclasses import dataclass


@dataclass
class Article:
    keyword: str
    title: str
    content: str
