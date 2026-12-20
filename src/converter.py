
from pathlib import Path
from bs4 import BeautifulSoup
from markdownify import markdownify

OUTPUT_DIR = Path("data/articles")


def clean_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    unwanted_tags = [
        "script",
        "style",
        "nav",
        "footer",
        "iframe",
        "noscript"
    ]

    for tag in soup.find_all(unwanted_tags):
        tag.decompose()

    return str(soup)


def convert_to_markdown(article: dict) -> str:
    title = article["title"]
    url = article["html_url"]
    body = article["body"] or ""

    cleaned_html = clean_html(body)

    markdown_body = markdownify(
        cleaned_html,
        heading_style="ATX"
    ).strip()

    return f"# {title}\n\nArticle URL: {url}\n\n{markdown_body}\n"


def save_article(article: dict) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    file_path = OUTPUT_DIR / f"{article['id']}.md"

    content = convert_to_markdown(article)

    file_path.write_text(
    content,
    encoding="utf-8",
    newline="\n"
)

    return file_path
