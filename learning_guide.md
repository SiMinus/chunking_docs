# 文档提取 Learning Guide

> 目标：掌握「文档 → 纯文本」的提取流程，达到深圳 2-2.5w 大模型开发工程师对文档预处理环节的能力要求。

---

## 0. 先把代码跑起来

```bash
pip install -r requirements.txt

# 单文件
python main.py sample.md -v
python main.py page.html --output output.jsonl

# 整个目录
python main.py ./docs/ --output extracted.jsonl
```

建议你自己准备 3 个测试文件（一个 .md、一个 .html、一个 .docx），跑通后再往下学。

---

## 1. 理解每个文件在干什么

| 文件 | 职责 | 核心概念 |
|------|------|----------|
| `extractors.py` | 各格式 → 纯文本 | ABC 抽象基类、注册表模式、正则表达式、BeautifulSoup DOM 解析、python-docx |
| `main.py` | CLI 入口 + Pipeline | argparse、JSONL 序列化、组合模式 |

**学习顺序：extractors.py → main.py**

---

## 2. 关键知识点逐个击破

### 2.1 正则表达式（Markdown 提取的核心）

重点掌握：
- `re.sub(pattern, repl, text, flags=re.MULTILINE)` — 多行匹配
- `^` 在 `re.MULTILINE` 下匹配每行开头
- 非贪婪匹配 `*?` vs 贪婪匹配 `*`
- `lambda m:` 作为 `repl` 做条件替换

练习：打开 `extractors.py`，逐行注释掉 `_strip_markdown` 里的每条规则，观察输出变化。

### 2.2 抽象基类 + 注册表模式

```python
class BaseExtractor(ABC):
    @abstractmethod
    def extract(self, file_path: str) -> ExtractedDocument: ...
```

这是工厂模式的变体。面试常问：
- 为什么用 ABC 而不是 duck typing？（类型安全 + 强制子类实现接口）
- 注册表模式 vs if-elif 链？（开闭原则，新增格式只需 register 一行）

---

## 3. 面试高频考点对照

| 考点 | 代码里对应的位置 | 你要能说清楚的 |
|------|------------------|----------------|
| 文档处理 Pipeline | `main.py process_file` | 文档加载 → 文本提取 → 数据导出 |
| Python 设计模式 | 注册表 + ABC | 开闭原则、工厂模式 |
| 文本提取技术 | `extractors.py` | 不同格式的解析方法和技术选型 |

---

## 4. 进阶：把这个项目往简历上写的加分项

完成上面的基础后，按优先级扩展：

### P0 — 做了才算合格
- [ ] 加 PDF 支持（用 `pdfplumber` 或 `PyMuPDF`）
- [ ] 写 5 个以上的单元测试（pytest），覆盖边界情况（空文件、纯图片 HTML、超长段落）
- [ ] 支持更多格式（CSV、JSON、XML 等）

### P1 — 有竞争力
- [ ] 支持 CSV / JSON 等结构化数据的提取
- [ ] 加入元数据增强：标题层级、段落编号等
- [ ] 图片和表格的提取与处理

### P2 — 体现深度
- [ ] 对比不同提取库的性能和准确性
- [ ] 处理复杂格式（扫描 PDF OCR、加密文档等）
- [ ] 构建完整的文档处理 pipeline

---

## 5. 推荐阅读

1. **Beautiful Soup 文档** — HTML 解析的标准工具  
   `www.crummy.com/software/BeautifulSoup/`

2. **python-docx 文档** — Word 文档处理  
   `python-docx.readthedocs.io`

3. **正则表达式教程** — 深入理解 regex  
   `regexone.com`

---

## 6. 时间规划建议

| 天数 | 任务 |
|------|------|
| Day 1 | 跑通代码，读懂 extractors.py 每一行 |
| Day 2 | 理解注册表模式和抽象基类设计 |
| Day 3 | 加 PDF 支持 + 写单元测试 |
| Day 4 | 支持更多文档格式 |
| Day 5 | 整理成 GitHub 项目，写 README，准备面试话术 |

不要跳步。每一步都要能用自己的话复述原理。面试官一追问细节就露馅的那种"会用工具"不值 2w。手写过提取逻辑、说得清设计模式的，才值这个价。

