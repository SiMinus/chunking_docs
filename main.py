"""文档提取 Pipeline — CLI 入口"""

import argparse
import json
import sys
from pathlib import Path

from extractors import build_default_registry, ExtractedDocument


def process_file(
    file_path: str,
    verbose: bool = False,
) -> ExtractedDocument:
    """单文件: 提取"""
    registry = build_default_registry()
    doc = registry.extract(file_path)
    if verbose:
        print(f"[提取] {doc.source} ({doc.file_type}) → {len(doc.text)} 字符")
        print(f"内容预览:\n{doc.text[:500]}...")
    return doc


def process_directory(dir_path: str, **kwargs) -> dict[str, ExtractedDocument]:
    """遍历目录，处理所有支持的文件"""
    registry = build_default_registry()
    supported = registry.supported_extensions
    results = {}
    for p in sorted(Path(dir_path).rglob("*")):
        if p.suffix.lower() in supported:
            try:
                results[str(p)] = process_file(str(p), **kwargs)
            except Exception as e:
                print(f"[错误] {p}: {e}", file=sys.stderr)
    return results


def docs_to_jsonl(docs: list[ExtractedDocument], output: str) -> None:
    """导出 JSONL"""
    with open(output, "w", encoding="utf-8") as f:
        for doc in docs:
            f.write(
                json.dumps(
                    {
                        "text": doc.text,
                        "source": doc.source,
                        "file_type": doc.file_type,
                        "char_count": len(doc.text),
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )


def main():
    ap = argparse.ArgumentParser(description="文档提取工具")
    ap.add_argument("input", help="文件或目录路径")
    ap.add_argument("--output", help="输出 JSONL 路径")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args()

    path = Path(args.input)
    kw = dict(
        verbose=args.verbose,
    )

    if path.is_file():
        doc = process_file(str(path), **kw)
        if args.output:
            docs_to_jsonl([doc], args.output)
            print(f"✓ 已导出 1 个文档 → {args.output}")
        elif not args.verbose:
            print(f"源文件: {doc.source}")
            print(f"文件类型: {doc.file_type}")
            print(f"字符数: {len(doc.text)}")
            print(f"\n内容:\n{doc.text}")

    elif path.is_dir():
        results = process_directory(str(path), **kw)
        all_docs = list(results.values())
        if args.output:
            docs_to_jsonl(all_docs, args.output)
            print(f"✓ {len(results)} 个文件 → {args.output}")
        elif not args.verbose:
            for src, doc in results.items():
                print(f"\n--- {src} ---")
                print(f"类型: {doc.file_type}, 字符数: {len(doc.text)}")
                print(f"内容预览: {doc.text[:200]}...")
    else:
        print(f"路径不存在: {args.input}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
