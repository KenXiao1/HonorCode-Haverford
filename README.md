# LaTeX and Chinese Translation for Haverford Honor Code

这个仓库整理了 Haverford Honor Code 的 LaTeX 排版文件、中文翻译版本，以及便于在 GitHub 上阅读的分章节 Markdown。

## 仓库内容

- [`Fall-2025-Honor-Code.tex`](./Fall-2025-Honor-Code.tex): 英文 LaTeX 源文件
- [`Fall-2025-Honor-Code-CN.tex`](./Fall-2025-Honor-Code-CN.tex): 中文翻译 LaTeX 源文件
- [`Fall-2025-Honor-Code.pdf`](./Fall-2025-Honor-Code.pdf): 英文 PDF
- [`Fall-2025-Honor-Code-CN.pdf`](./Fall-2025-Honor-Code-CN.pdf): 中文 PDF

## 分章节 Markdown 目录

- [`序言`](./chapters/00-preamble.md)
- [`第一条：绪论`](./chapters/01-article-1-introduction.md)
- [`第二条：直面沟通`](./chapters/02-article-2-confrontation.md)
- [`第三条：社会准则`](./chapters/03-article-3-social-code.md)
- [`第四条：学术准则`](./chapters/04-article-4-academic-code.md)
- [`第五条：相关惯例、政策与程序`](./chapters/05-article-5-policies-and-procedures.md)

这些 Markdown 文件基于 [`Fall-2025-Honor-Code-CN.tex`](./Fall-2025-Honor-Code-CN.tex) 拆分整理，适合直接在 GitHub 中逐章阅读、引用和链接。

## 编译

中文版本使用 `XeLaTeX`，并依赖 `fontspec` 与 `xeCJK`。当前源文件默认使用 `Microsoft YaHei` 作为中文主字体。

```powershell
xelatex Fall-2025-Honor-Code-CN.tex
```

如需重新生成英文 PDF：

```powershell
xelatex Fall-2025-Honor-Code.tex
```
