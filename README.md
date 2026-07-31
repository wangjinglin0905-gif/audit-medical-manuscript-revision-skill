# Medical Manuscript Revision Audit Skill

一个面向 Codex 的个人医学论文审查与返修技能，覆盖叙述性综述、原创论著、生物信息学研究、审稿意见回复及最终 DOCX 交付质控。

## 能做什么

- 按投稿前自查、综述多角色审稿、返修审计、原创论著审稿四类场景选择工作流。
- 从医学审稿人、肿瘤学/专科专家、生物信息学与统计审查视角评估科学性、真实性、原创性和可复现性。
- 核验引文编号、参考文献身份与主张支持关系，区分已核实证据、推断和待核实内容。
- 审查公共数据库分析、图表、临床试验状态、机制因果强度及临床转化边界。
- 生成审查报告、修改稿、回复信及交付前质量控制结果。
- 对中文医学写作进行保守润色，减少模板化和 AI 腔，同时保持事实与证据边界。

## 仓库结构

```text
skills/
└── audit-medical-manuscript-revision/
    ├── SKILL.md
    ├── agents/openai.yaml
    ├── references/
    └── scripts/
```

技能本体位于 `skills/audit-medical-manuscript-revision/`。仓库级 README 不属于技能加载内容。

## 安装

克隆仓库后，将技能目录复制到个人 Codex 技能目录。

PowerShell：

```powershell
git clone https://github.com/wangjinglin0905-gif/audit-medical-manuscript-revision-skill.git
Copy-Item -Recurse -Force ".\audit-medical-manuscript-revision-skill\skills\audit-medical-manuscript-revision" "$env:USERPROFILE\.codex\skills\"
```

macOS / Linux：

```bash
git clone https://github.com/wangjinglin0905-gif/audit-medical-manuscript-revision-skill.git
cp -R ./audit-medical-manuscript-revision-skill/skills/audit-medical-manuscript-revision ~/.codex/skills/
```

安装后重新打开 Codex 任务，确保技能目录被重新扫描。

## 使用示例

```text
请使用 $audit-medical-manuscript-revision，按场景 C 审计这篇医学综述返修稿，核对审稿意见、引文、图表和 DOCX 交付质量。
```

```text
请使用 $audit-medical-manuscript-revision，按场景 D 对原创论著进行投稿前多角色审稿，并重点复核统计方法和可复现性。
```

## 设计原则

- 原稿、审稿意见和可追溯来源优先；候选改稿不能反向成为事实来源。
- 相关性、空间邻近、机制因果、治疗有效和注册状态分别判断。
- 不能核实的内容明确标记，不以“看起来合理”替代证据。
- 医学与高风险结论默认要求可追溯核验。
- 不虚构数据、文献、伦理批准、注册信息、代码或实验结果。

## 隐私说明

本仓库仅包含技能说明、通用工作流参考资料和本地辅助脚本，不包含任何待审论文、审查报告、患者数据、凭据、个人目录路径或本次 FAP 综述交付文件。处理真实稿件时，请继续遵守所在机构、期刊和数据来源的隐私及伦理要求。

## 运行环境

- Codex 个人技能目录
- Python 3.10+
- `extract_docx.py` 需要 `lxml`

脚本均为本地辅助工具；涉及联网检索、数据库状态或临床试验注册信息时，应使用当前可访问的权威来源重新核验。

## 许可证

本仓库以 [MIT License](LICENSE) 发布。许可证仅适用于本仓库中的技能说明、通用参考资料和辅助代码，不改变待审医学材料、第三方文献、数据库或其他外部内容各自的权利与使用条件。
