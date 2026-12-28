# 验证证据（evidence）

本目录记录「潮线 TIDELINE」参考成品与题包的验证结果。**代码/内容测试版本为 commit `3f7dc186ea5159b8925fa701d54df25c555f3afa`**；之后只更新本 evidence 目录与验证记录，没有修改参考成品、输入或 rubric。最终交付提交号由平台交付说明给出。

本轮修正（2026-12-28）：为 390px 下展开的矩阵数据表增加独立横向滚动容器 `.heat-table-wrap`；V3 测试在 390 视口展开表格，断言页面与 body 无横向溢出、容器可横向滚动；A18 改为 2026-10-05 潮沟北勺嘴鹬两格缺测，并在 F8 增加与观测数据的一致性断言；README、input/README 与 rubric 的启动命令改为从仓库根目录执行。

| 文件 | 说明 |
|---|---|
| `tests.txt` | `python -m pytest -q` 在代码 commit 上的完整输出：**41 passed**（40 条 rubric + 1 条 `file://` 支持检查），含 Python/pytest/Playwright/Chromium/Node 版本 |
| `oracle.txt` | 独立标准库 oracle 对默认 14 日、全部站点/物种的输出：逐日行、物种合计与 KPI |
| `clean-run.txt` | 在只含 `package.json`、`server.mjs`、`reference/` 的临时空目录中执行 `npm start`（不拷贝 input/tests/node_modules；不执行安装）的结果：24 张卡片、默认 KPI 61,563、外部请求 0、控制台错误 0、PASS |
| `cross-check.txt` | 与团队公开参考包 #10718 与 #9836 的逐文件 SHA-256 比对：相同内容文件 0（仅比较本包可公开文件；不包含其他客户/隐私内容） |
| `manifest-sha256.txt` | 交付文件 SHA-256 清单（不包含清单自身）；`python scripts/manifest.py` 可重建。`cross-check.txt` 的计数是唯一内容哈希数，且会把清单自身计入；`manifest-sha256.txt` 是文件清单，两者口径不同 |
| `screenshots/` | 1440 首页整页、1440 数据台视口、1440 文章视口、768 首页整页、390 首页整页、390 文章视口 |

## 复跑

```sh
python -m pytest -q
python tests/oracle.py --as-of 2026-10-24 --window 14
python scripts/clean_run.py
python scripts/cross_check.py "10718=/path/to/public-10718" "9836=/path/to/public-9836"
python scripts/manifest.py
```

`pytest` 的 41 项中包含 40 条 rubric（C/V/F/Q）和一项额外的 file:// 支持检查；rubric 的逐条映射写在 `../rubric.md`。参考成品运行时没有 Python 依赖；pytest/Playwright/Chromium 只用于可选验收。

## 观察结果摘要

- 输入 2,880 行：57 个空白、27 个 0；24 篇报道、5 个栏目（5/5/5/4/5）、1 篇带更正。
- 默认 14 日：合计 61,563 记录鸟次；峰值 2026-10-21 · 5,388；前窗 24,878；变化 +147.5%；有效日 14/14。
- 已知边界：SP01/2026-10-03 为 0（6/6 完整）；SP01/2026-10-05 为缺测（0/6）；SP04/2026-10-01 为 39（5/6 部分）。
- 浏览器侧：1440/768/390 无页面级横向溢出；无外部请求、无控制台错误、无页面脚本异常、无 ≥400 资源响应。
- 参考成品可由 `npm start` 启动，也可直接打开 `reference/index.html`；运行期不依赖网络或 `node_modules`。

## 说明与限制

- 本包是原创合成题，AI 编写与程序化生成；不是真实委托脱敏，没有真人设计师/工程师/记者署名或审校，不宣称满足该来源路径。详见 `../SOURCES.md`。
- 数据全部为合成，不用于真实生态、天气、交通或安全决策；“记录鸟次”不是独立个体数。
- 验收结论以平台/买方最终确认为准；本目录是制作者的验证记录，不是买方验收证明。
- 截图在本地 Chromium 中生成；图中文字由系统字体呈现，仓库不含字体文件。 
