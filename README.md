# 水利 UI 与原型验收 Skill

对比 UI 视觉出图与产品原型的文字，核验内容逻辑、相关数据和水利专业术语，输出带截图对照与依据的 Excel 报告。

## 使用

将本仓库内容放入 Codex 的 `~/.codex/skills/water-ui-prototype-audit/`，或下载 `dist/water-ui-prototype-audit.zip` 后解压到技能目录。

调用：`$water-ui-prototype-audit`，并提供 UI 出图、对应原型，以及可用的需求说明、数据和项目术语约定。

## 报告格式

模块｜页面部位｜问题描述｜优先级｜截图｜参考图｜进展状态｜反馈时间｜备注说明

- 不包含反馈人、跟进人等人员列。
- 问题描述的“差异：”及该行内容使用红色富文本。
- UI 问题图与原型参考图同行对照，并保留原图定位及判定依据。
- 无依据的专业结论标为待确认，不将双稿一致等同于内容正确。

## 文件

- `SKILL.md`：技能入口与审核流程。
- `references/`：文字逻辑检查、术语来源和 Excel 交付规则。
- `scripts/mark_difference_red.py`：Excel 差异行标红工具，仅依赖 Python 标准库。
- `evals/cases.json`：场景检查用例。
- `dist/water-ui-prototype-audit.zip`：原始上传的技能包。

## 验证范围

已进行合成样例流程测试。真实低清图识读、完整行业术语核实和实际交互行为仍需结合项目材料验证。术语资源目前为来源入口与判定规则，不是完整词库。
