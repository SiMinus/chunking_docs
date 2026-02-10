"""文档文本提取器 - 支持 Markdown / HTML / DOCX"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
import re


@dataclass
class ExtractedDocument:
    """提取结果"""
    text: str
    source: str
    file_type: str
    metadata: dict = field(default_factory=dict)


class BaseExtractor(ABC):
    """提取器基类"""

    @abstractmethod
    def extract(self, file_path: str) -> ExtractedDocument: ...

    @property
    @abstractmethod
    def supported_extensions(self) -> list[str]: ...


class MarkdownExtractor(BaseExtractor):
    """Markdown 提取器 — 去除格式标记，保留文本语义结构"""

    @property
    def supported_extensions(self) -> list[str]:
        return [".md", ".markdown"]

    def extract(self, file_path: str) -> ExtractedDocument:
        path = Path(file_path)
        raw = path.read_text(encoding="utf-8")
        headings = re.findall(r"^(#{1,6})\s+(.+)$", raw, re.MULTILINE)
        text = self._strip_markdown(raw)
        return ExtractedDocument(
            text=text,
            source=str(path),
            file_type="markdown",
            metadata={"headings": [(len(h), t) for h, t in headings]},
        )

    def _strip_markdown(self, text: str) -> str:
        # 代码块 → 保留内容
        text = re.sub(
            r"```[\s\S]*?```",
            lambda m: m.group().strip("`").split("\n", 1)[-1]
            if "\n" in m.group()
            else "",
            text,
        )
        text = re.sub(r"`([^`]+)`", r"\1", text)                        # 行内代码
        text = re.sub(r"!\[([^\]]*)\]\([^\)]+\)", r"\1", text)          # 图片
        text = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", text)           # 链接
        text = re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)      # 标题
        text = re.sub(r"\*{1,3}([^*]+)\*{1,3}", r"\1", text)           # 加粗/斜体
        text = re.sub(r"_{1,3}([^_]+)_{1,3}", r"\1", text)
        text = re.sub(r"^[-*_]{3,}\s*$", "", text, flags=re.MULTILINE)  # 分割线
        text = re.sub(r"^[\s]*[-*+]\s+", "", text, flags=re.MULTILINE)  # 无序列表
        text = re.sub(r"^[\s]*\d+\.\s+", "", text, flags=re.MULTILINE)  # 有序列表
        text = re.sub(r"^>\s?", "", text, flags=re.MULTILINE)           # 引用
        text = re.sub(r"<[^>]+>", "", text)                              # HTML 标签
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()


class HTMLExtractor(BaseExtractor):
    """HTML 提取器 — BeautifulSoup 结构化提取"""

    @property
    def supported_extensions(self) -> list[str]:
        return [".html", ".htm"]

    def extract(self, file_path: str) -> ExtractedDocument:
        from bs4 import BeautifulSoup

        path = Path(file_path)
        raw = path.read_text(encoding="utf-8")
        soup = BeautifulSoup(raw, "html.parser")

        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()

        title = soup.title.string if soup.title else ""
        text = self._extract_with_structure(soup)

        return ExtractedDocument(
            text=text,
            source=str(path),
            file_type="html",
            metadata={"title": title},
        )

    def _extract_with_structure(self, soup) -> str:
        """按块级元素提取，保留段落结构"""
        block_tags = {
            "p", "h1", "h2", "h3", "h4", "h5", "h6",
            "li", "td", "th", "div", "section", "article",
        }
        blocks = []
        for el in soup.find_all(block_tags):
            text = el.get_text(separator=" ", strip=True)
            if text:
                blocks.append(text)
        if len(blocks) < 3:
            return soup.get_text(separator="\n", strip=True)
        return "\n\n".join(blocks)


class DocxExtractor(BaseExtractor):
    """Word DOCX 提取器"""

    @property
    def supported_extensions(self) -> list[str]:
        return [".docx"]

    def extract(self, file_path: str) -> ExtractedDocument:
        from docx import Document

        doc = Document(file_path)
        paragraphs, headings = [], []

        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                continue
            if para.style.name.startswith("Heading"):
                try:
                    level = int(para.style.name.split()[-1])
                except ValueError:
                    level = 0
                headings.append((level, text))
            paragraphs.append(text)

        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(
                    c.text.strip() for c in row.cells if c.text.strip()
                )
                if row_text:
                    paragraphs.append(row_text)

        return ExtractedDocument(
            text="\n\n".join(paragraphs),
            source=file_path,
            file_type="docx",
            metadata={"headings": headings},
        )


# ---------- 注册表 ----------

class ExtractorRegistry:
    """根据文件后缀分发到对应提取器"""

    def __init__(self):
        self._map: dict[str, BaseExtractor] = {}

    def register(self, extractor: BaseExtractor) -> None:
        for ext in extractor.supported_extensions:
            self._map[ext] = extractor

    def extract(self, file_path: str) -> ExtractedDocument:
        ext = Path(file_path).suffix.lower()
        if ext not in self._map:
            raise ValueError(
                f"不支持的文件类型: {ext}，当前支持: {list(self._map)}"
            )
        return self._map[ext].extract(file_path)

    @property
    def supported_extensions(self) -> set[str]:
        return set(self._map)


def build_default_registry() -> ExtractorRegistry:
    registry = ExtractorRegistry()
    registry.register(MarkdownExtractor())
    registry.register(HTMLExtractor())
    registry.register(DocxExtractor())
    return registry
