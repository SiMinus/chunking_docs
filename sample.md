# 医疗保险 RAG 优化指南

> 注意：这是一篇关于 [bge-m3](https://github.com/FlagOpen/FlagEmbedding) 模型微调的文档。

## 技术架构

在使用 **LangGraph** 构建 Agent 时，我们需要处理以下代码块：

```python
import re
def clean_text(text):
    # 这是测试注释
    return text.strip()