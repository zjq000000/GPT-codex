# 百家号自动写作并保存草稿工具

这个项目用于：

1. 通过 **Cookie 注入** 的方式模拟登录百家号后台；
2. 根据关键词自动生成文章（支持调用 OpenAI 兼容模型，或本地模板兜底）；
3. 自动进入百家号发布页并保存到草稿箱（不直接发布）。

> ⚠️ 请仅在你拥有账号与内容合法授权的前提下使用，遵守平台规则与法律法规。

## 功能特性

- Cookie 文件注入（JSON）
- 关键词批量生成文章
- 自动填写标题 / 正文
- 保存为草稿箱
- 可选无头模式（`--headless`）
- 可配置发布间隔，降低操作频率

## 环境要求

- Python 3.10+
- 可访问百家号后台
- 已安装 Playwright 浏览器

## 安装

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

## 准备 Cookie

将浏览器登录后的 Cookie 导出为 JSON 文件，例如 `cookies/baijiahao.cookies.json`。

JSON 示例（数组形式）：

```json
[
  {
    "name": "BDUSS",
    "value": "xxxx",
    "domain": ".baidu.com",
    "path": "/",
    "httpOnly": true,
    "secure": true
  }
]
```

## 配置

复制示例配置：

```bash
cp .env.example .env
```

关键变量：

- `OPENAI_API_KEY`: 可选，用于调用大模型生成内容
- `OPENAI_BASE_URL`: 可选，OpenAI 兼容接口地址
- `OPENAI_MODEL`: 模型名
- `COOKIE_FILE`: Cookie 文件路径
- `HEADLESS`: 是否无头运行（`true/false`）

## 运行

### 单关键词

```bash
python -m src.main --keyword "新能源汽车" --count 1
```

### 多关键词

```bash
python -m src.main --keywords-file keywords.txt --count 1
```

`keywords.txt` 每行一个关键词。

## 我已经提取 Cookie，下一步怎么做？

1. 把 Cookie 文件放到 `cookies/baijiahao.cookies.json`（或你自定义路径）。
2. 复制配置：`cp .env.example .env`。
3. 在 `.env` 中至少确认这 3 项：
   - `COOKIE_FILE=你的Cookie路径`
   - `HEADLESS=false`（首次建议关闭无头，便于看页面）
   - `PUBLISH_URL=https://baijiahao.baidu.com/builder/rc/edit`
4. 先做最小验证（1 篇）：
   - `python -m src.main --keyword "测试关键词" --count 1`
5. 打开百家号后台草稿箱，确认是否出现新草稿。

如果提示“未找到草稿按钮/标题输入框”，说明页面选择器变了，需要调整 `src/baijiahao_publisher.py` 的选择器。

## 目录说明

```text
src/
  main.py                 # CLI 入口
  config.py               # 配置加载
  generator.py            # 文章生成逻辑
  baijiahao_publisher.py  # 百家号自动化保存草稿
  schemas.py              # 数据结构
```

## 常见问题

1. **Cookie 失效**
   - 重新登录并导出 Cookie。

2. **页面元素定位失败**
   - 百家号后台可能改版，请更新 `src/baijiahao_publisher.py` 内选择器。

3. **模型不可用**
   - 会自动降级到本地模板生成，确保流程可跑通。

## 免责声明

本项目仅作自动化与流程演示用途，请在合规场景下使用。
