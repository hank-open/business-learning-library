# 商业学习书架

商业、经济学与财务会计的非官方中文学习资料，提供章节阅读、英文对照、EPUB和Markdown全文下载。

站点：https://hank-open.github.io/business-learning-library/

## 资料

| 资料 | 范围 | 许可 |
| --- | --- | --- |
| OpenStax《商业导论》第一版 | 17章，含附录、索引和参考文献；267个内容页 | CC BY 4.0，依所用归档版本 |
| OpenStax《经济学原理》第三版 | 34章，含5个附录、自测题答案、参考文献和索引；419个内容页 | CC BY-NC-SA 4.0 |
| MIT《财务与管理会计导论》2004年春季课程 | 54份公开PDF、725页，另含7个课程说明和目录页面 | CC BY-NC-SA 4.0 |

完整署名、原资料链接、归档版本与修改说明见 [LICENSES.md](LICENSES.md)，各资料页面也保留了对应说明。

中文稿以Google Translate初稿为基础，作了阅读排版、部分术语统一与少量抽查修正，未经逐句人工审校。复杂表格和公式应结合原文核对；MIT资料未改写为现行会计准则。

## 本地阅读与验证

```sh
python3 -m http.server 8000 --directory public
python3 tools/validate_site.py
```

打开 http://localhost:8000/ 。校验脚本仅使用Python标准库，检查公开目录的文件范围、内部链接与锚点、EPUB文件、署名及文件体积。

## 部署

GitHub Pages 使用 GitHub Actions。合并至 `main` 后，工作流先运行校验，再上传 `public/` 并部署；也可以手动运行 `Publish learning library`。

发布目录仅包含三套学习资料的阅读页面、插图和下载文件，不包含公司研究项目、原私有仓库历史、翻译缓存或本地路径。

## 重新打包

重新打包需要本地已生成的三套译稿目录；CI只校验和部署已打包的公开文件，无需访问本地源目录。

```sh
python3 -m pip install -r requirements-build.txt
python3 tools/build_site.py --source-root /path/to/learning-workspace
python3 tools/validate_site.py
```

源目录需包含 `output/openstax-introduction-business-zh/`、`output/openstax-principles-economics-3e-zh/`、`output/mit-15-501-accounting-zh/` 以及 `output/商业学习资料_阅读入口.md`。构建脚本只按白名单复制阅读材料。
