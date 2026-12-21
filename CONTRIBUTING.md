# Add a server · 新增服务器

1. Add a folder such as `docs/example/` with `README.md` and `README.zh-CN.md`. The folder name is the short ID in the server selector and links.
2. Follow the published guides: a title, a links paragraph, a brief introduction, then matching `##` sections in both languages. The first section is for commands on the reader's own computer. Check that later examples apply to the new server.
3. Use placeholders for private details. Never commit credentials, personal data, real host addresses or machine settings. Only use synthetic data in examples.
4. Build locally, check both languages and the downloads, then add the links to the root README and commit the new source files and generated `docs/index.html`. The website uses `main:/docs` and the routes `#/example/en` and `#/example/zh`.

## Build · 构建

Use Python 3.10 or newer in an isolated environment.

```sh
python -m pip install -r requirements.txt
python build.py
python build.py --check
python -m unittest
```

为每台服务器在 `docs/` 下新建一个以短名称命名的目录，放入两份 Markdown 指南。参照已有文档，按标题、链接、简介、正文组织；中英文二级标题的顺序和数量要一致。首节为本机操作，后续命令请按实际服务器核实。

构建后，服务器选择器会自动识别新增目录。打开 `docs/index.html`，验证语言切换、命令和下载，再更新仓库首页索引并提交。请勿把实际主机地址、账号、运维配置、日志或患者数据放入公开仓库。
