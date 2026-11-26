# NZ Visa Skill (`nz-visa`)

面向**新西兰签证（Immigration New Zealand / INZ）**全流程的端到端智能助手技能包。整合了严谨的签证反幻觉真实性协议、六阶段签证办理工作流，以及 PDF / DOCX / XLSX 专业文档工程能力。

## 核心整合来源

本 Skill 深度融合并面向新西兰签证场景重构了以下 4 个开源技能体系：
1. **签证全流程方法论与真实性协议**：整合自 [`Crylikeabit/visa-application-skill`](https://github.com/Crylikeabit/visa-application-skill) — 6 条事实铁律、实时官网取证与引用、风险评估、三层材料清单、基于用户事实的文书起草、合规审计与在线提交核验，并针对新西兰 `immigration.govt.nz`、`RealMe` / `Immigration Online`、`IVL`、`NZeTA`、Bona Fide 审核、认证英文翻译规范及 IAA 持牌移民顾问合规边界深度定制。
2. **PDF 处理与 INZ 官方表格填写**：整合自 [`anthropics/skills/skills/pdf`](https://github.com/anthropics/skills/tree/main/skills/pdf)（含 `FORMS.md`）— 扫描件图片合成为 A4 上传 PDF、照片合规检测、PDF 合并/拆分/旋转/文本与表格提取，以及针对 `INZ 1025` / `INZ 1027` / `INZ 1146` / `INZ 1200` 等官方表格的 AcroForm 填表与非可填表坐标标注双轨流程。
3. **DOCX 正式文书生成与精修**：整合自 [`anthropics/skills/skills/docx`](https://github.com/anthropics/skills/tree/main/skills/docx) — A4 英文/双语解释信、邀请信、资金说明、行程单、在职证明模板生成（内置 `【NEEDS USER INPUT】` 未填占位符强门禁），以及既有 Word 模板的 XML 无损修改、修订批注与视觉渲染核验。
4. **XLSX 动态清单与资金预算建模**：整合自 [`anthropics/skills/skills/xlsx`](https://github.com/anthropics/skills/tree/main/skills/xlsx) — 一键生成含 `Checklist_Tracker`、`Budget_and_Funds`、`Itinerary_Planner` 三表联动公式的 `NZ_Visa_Master_Workbook.xlsx`，严守零硬编码汇总、Excel 2007 兼容函数与公式重算零报错规范。

## 强制优先读取的新西兰移民局官方网站

每次进行政策解读、费用/审理周期核验、家庭成员随行或团体访客签判断时，本 Skill 强制优先通过 `web_fetch` 实时读取以下 4 个新西兰移民局（INZ）官方页面（自动去除跟踪参数，并附抓取日期引用）：
- `https://www.immigration.govt.nz/`（INZ 官网总入口与最新政策公告）
- `https://www.immigration.govt.nz/visas/visitor-visa/`（个人/家庭 Visitor Visa 官方说明）
- `https://www.immigration.govt.nz/visas/group-visitor-visa/`（Group Visitor Visa 官方说明与适用边界）
- `https://www.immigration.govt.nz/process-to-apply/applying-for-a-visa/applying-online/including-family-in-your-online-application/`（在线申请携带配偶/未成年子女及非受抚养子女 `INZ 1224` 规则）

## 目录结构

```text
nz-visa/
├── SKILL.md                                  # 技能主入口与硬约束路由
├── README.md                                 # 安装与使用说明
├── assets/
│   └── readme-template.md                    # 单个签证案件的 README 进度表模板
├── references/
│   ├── truthfulness-protocol.md              # 真实性协议 6 条铁律与新西兰官方来源白名单
│   ├── nz-visa-intake-and-research.md        # Stage 1 需求定型 + Stage 2 INZ 官网实时调研
│   ├── nz-risk-and-materials.md              # Stage 3 Bona Fide 风险评估 + Stage 4 清单与工作区搭建
│   ├── nz-document-drafting.md               # Stage 4b 新西兰文书起草模板与逐项问答清单
│   ├── nz-compliance-and-submission.md       # Stage 5 合规与上传打包 + Stage 6 RealMe 在线提交
│   ├── office-docx-guide.md                  # DOCX 制作/修改/审阅与视觉验收指南
│   ├── office-xlsx-guide.md                  # XLSX 清单/资金预算建模与公式重算指南
│   └── office-pdf-and-forms-guide.md         # PDF 处理与 INZ 官方表格双轨填写指南
└── scripts/
    ├── init_nz_visa_case.py                  # 一键初始化案件目录、README.md 与动态公式 Excel 工作簿
    ├── build_nz_letter_docx.py               # 生成标准 A4 签证文书 .docx（内置占位符门禁）
    ├── pdf_toolkit.py                        # 统一 PDF/扫描件打包/照片合规检测/INZ 表单工具
    ├── audit_case.py                         # 案件文件夹扫描、占位符检查与 INZ 上传合规审计
    └── verify_skill.py                       # 技能端到端自动化自检脚本
```

## 安装与部署方法

### 1. 在 DeepSeek Harness 中使用
- 放在当前工作区的 `skills/nz-visa/`，或复制到全局技能目录：
  - **Windows**：`%USERPROFILE%\.agents\skills\nz-visa`
  - **macOS / Linux**：`~/.agents/skills/nz-visa`
- 在 DeepSeek Harness 中，内置 Python 已预装 `openpyxl`、`python-docx`、`Pillow`、`lxml`、`pandas`，可直接运行初始化、DOCX 生成、图片转 A4 PDF、照片尺寸合规检查与案件审计；若需进一步操作现有 PDF（合并/拆分/提取/填表），可按需安装可选依赖：
  ```bash
  pip install pypdf pdfplumber reportlab pypdfium2
  ```

### 2. 在 Claude Code 中使用
将整个 `nz-visa` 文件夹复制到项目的 `.claude/skills/nz-visa` 或全局 `~/.claude/skills/nz-visa`。

### 3. 运行自检验证
```bash
python scripts/verify_skill.py
```
全部测试通过即表示目录、引用文件、Excel 公式工作簿生成、DOCX 占位符门禁、照片检测、扫描件转 PDF 与案件审计均工作正常。
