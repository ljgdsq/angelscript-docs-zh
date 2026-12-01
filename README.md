# AngelScript 2.39.0 中文文档

**非官方简体中文翻译**，依据 AngelScript 2.39.0 SDK 随附的英文文档整理。原项目及英文文档版权归原作者所有，本项目不代表 AngelScript 官方。

## 阅读

- **[在线阅读中文版](<https://ljgdsq.github.io/angelscript-docs-zh/>)**（首次发布须完成 GitHub Pages 构建）
- [离线中文首页](<sdk/docs/manual_zh/index.html>)：下载仓库后用浏览器打开，无需服务器。
- [开发者手册](<sdk/docs/manual_zh/main_topics.html>) · [高级主题](<sdk/docs/manual_zh/doc_advanced.html>) · [扩展库](<sdk/docs/manual_zh/doc_addon.html>) · [示例](<sdk/docs/manual_zh/doc_samples.html>) · [脚本语言参考](<sdk/docs/manual_zh/doc_script.html>)
- [英文原始文档](<sdk/docs/manual/index.html>) · [英文引擎 API 参考](<sdk/docs/manual/topics.html>)
- [AngelScript 官方网站](<https://www.angelcode.com/angelscript/>)

## 翻译范围与质量检查

| 范围 | 页数 | 分段数 |
|---|---:|---:|
| 开发者手册、高级主题、扩展库与示例 | 98 | 1,935 |
| 脚本语言参考与标准库说明 | 56 | 1,276 |
| 合计 | **154** | **3,211** |

另有中文总目录首页。**引擎 API 参考不翻译**，保留英文供查阅；随仓库附带完整英文 HTML，保证中文版的 API 与原文链接可用。代码示例、代码注释、API 名称和函数签名保留原样。

- 新增开发者内容已逐段翻译、回读，并完成额外一轮全量对照校对，修订 24 页、36 段。
- 统一技术术语，区分并发与并行、形参与实参、句柄与对象引用。
- 原文与本版本 SDK 实现不一致之处，在中文正文中用译注说明。
- 自动验证覆盖 154 页、3,211 个分段、314 个代码块；检查发布文本、标签属性、行内代码、链接、锚点、导航和搜索索引。
- 搜索需要 JavaScript；关闭 JavaScript 不影响正文和目录阅读。
- 没有进行浏览器视觉自动化测试，不保证绝无疏漏。技术含义有疑问时，请同时查阅原文和对应版本实现。

记录：[校对概览](<REVIEW.md>) · [开发者第二轮修改对照](<translation_work/developer_review_changes.json>) · [结构验证](<translation_work/validation.json>) · [发布验收](<translation_work/acceptance_full.json>)。

## 反馈与贡献

欢迎通过 Issues 或 Pull Requests 指出错误。反馈请附页面、原文、当前译文及建议理由；技术行为差异请注明 AngelScript 版本。修改译文时优先编辑权威翻译 JSON，再重新生成网页，不要只改生成的 HTML。

## 本地重新生成

需要 Python 3.10+、Node.js 20+（仅用于搜索脚本语法检查）。

```sh
python -m pip install -r requirements.txt
python translate_manual.py build
python translate_manual.py validate
python translation_work/test_full_manual.py
node --check sdk/docs/manual_zh/search_zh.js
node --check sdk/docs/manual_zh/search_index_zh.js
python tools/prepare_site.py
```

生成结果为 `site/`，可上传到任意静态网站服务。它同时包含 `manual_zh/` 与 `manual/`，根首页自动跳转到中文版；不依赖域名根路径，适用于 GitHub 项目 Pages。

### 译文数据布局

[生成工具](<translate_manual.py>) 从英文 HTML 与翻译 JSON 重建页面。每页优先使用 `translation_work/<page>.html.zh.json`；部分较早的语言章节使用 `<page>.zh.json`，加载器会自动回退。本仓库每页只保留实际使用的译文，不包含临时翻译模板或过期副本。

## GitHub Pages 设置

本仓库采用 **GitHub Actions** 部署：

1. 仓库 Settings → Pages → Build and deployment → Source 选择 **GitHub Actions**。
2. 在 Actions 中运行 **Publish documentation**，或向 `main` 推送提交。
3. 验证完成后自动部署到上方在线阅读地址。

普通 Pull Request 只运行文档校验，不部署。本站没有收集个人信息的自定义代码；英文 Doxygen 文档中的第三方脚本保留原样。

## 版权和许可

请阅读 [LICENSE](<LICENSE>)、[来源及第三方声明](<NOTICE.md>) 与 [英文原始许可页](<sdk/docs/manual/doc_license.html>)。保留原始版权与许可；中文翻译是明确标注的非官方修改版本，不主张拥有原文版权。项目新增翻译及工具同样按 zlib 许可提供，不替换或覆盖第三方文件原有许可。
