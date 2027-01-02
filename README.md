# 小红书笔记审核（xhs-note-review）

一个给 AI agent 用的发布前审核 skill。目标不是"写得更好看"，而是找出这条笔记在**推荐、点击、点赞、收藏、评论**上的具体短板，并给最小改法。

仓库地址：<https://github.com/jackygu2006/xhs-note-review>

## 它做什么

- 红线层：合规、限流、导流、诱导互动等风险，分级给位置和改法。
- 输入诊断：目标人群、使用场景、笔记类型、核心承诺、目标动作、账号一致性。
- 平台机制：人群反推、点击率闸门、收藏/评论权重、搜索长尾、千粉倾斜。
- 分发层：封面、标题、首屏、关键词、内容形态，判断会不会被点开、被推给对的人。
- 互动层：收藏理由、评论触发、评论承接、点赞情绪、关注转化、转发理由。
- 评论率专项：评论触发 + 评论区承接，单独成章。
- 账号级复盘：流量来源占比、主页转粉率、单篇集中度，只定位不打分。
- 目标人群反应：第一眼、情绪、信任、行动、可能的反对点，不计分。
- 语言风格：去 AI 味，检查套话、万能过渡、对称排比、空洞形容词。
- 改写并复审（可选）：审核 → 改写 → 复审 → 前后对比，默认关闭。
- 打分：100 分制（分发 40 + 互动 60），按可核查要素给覆盖度分，不是流量预测。
- 改写清单：按影响排序，默认最多改 3 处，保留作者语气。

## 它不做什么

- 不整篇代写（用户明确要求才给参考稿）。
- 不预测曝光/点赞数字。
- 不建议刷量、买赞、互赞。
- 不替代平台规则；规则以小红书最新社区规范为准。

## 安装

### 安装到 DSH

直接克隆到 DSH 的用户级 skill 目录：

```bash
git clone https://github.com/jackygu2006/xhs-note-review.git ~/.dsh/skills/xhs-note-review
```

已有本地副本时，复制整个目录：

```bash
cp -R xhs-note-review ~/.dsh/skills/
```

重启 DSH 或新开会话后生效。更新时进入 skill 目录执行 `git pull` 即可。

### 其他 agent

把整个 `xhs-note-review` 目录放到对应 agent 的 skill 目录；支持 skills CLI 的环境也可以：

```bash
npx skills add jackygu2006/xhs-note-review
```

## 审核流程

```text
0 输入诊断      → 人群/场景/类型/承诺/目标动作/账号一致
1 材料清点      → 列清审了什么、没审什么
2 红线层（闸门）→ 会不会被拦/限流/处罚
3 分发层        → 会不会被点开、被推给对的人
4 互动层        → 为什么点赞/收藏/评论/关注/转发
5 目标人群反应  → 读者会怎么想，不计分
6 语言风格      → 去 AI 味
7 打分          → 100 分制覆盖度分
8 改写清单      → 按 P0/P1/P2 排优先级
9 输出报告      → 报告 + 雷达图
10 发布前自检
11 改写并复审（可选，默认关闭）
```

### 打分结构

总分 100，按可核查要素给覆盖度分，**不是流量预测**：

| 层 | 分值 | 检查项 |
|---|---|---|
| 分发层 | 40 | 封面识别 10 / 标题信息量 10 / 首屏承接 7 / 搜索匹配 8 / 形态与扫读 5 |
| 互动层 | 60 | 收藏价值 12 / 评论触发 10 / 评论承接 8 / 点赞情绪 6 / 关注转化 14 / 转发理由 10 |

红线层、输入诊断、目标人群反应、语言风格、发布前自检不计分，但会影响能不能发和 P0/P1/P2 优先级。

## 使用

对 agent 说：

```
帮我审一下这篇小红书笔记，目标是提高收藏和评论率
```

然后贴标题、正文、标签、封面文字。有图片描述或已发布数据也一起给。

需要闭环时：

```
改写并复审这篇，给我一版改好的，再检查一遍
```

需要机器初筛时：

```bash
python3 scripts/precheck.py note.json
```

## 文件结构

```
SKILL.md                         入口：流程、边界、判定口径
references/input-diagnosis.md      审核前的输入诊断与笔记类型
references/platform-mechanics.md   平台机制与审核顺序
references/compliance-redlines.md  红线层规则
references/distribution-signals.md 分发层检查项
references/engagement-motives.md   互动层检查项
references/comment-rate.md         评论率专项：触发 + 承接
references/outcome-metrics.md      互动表现指标：曝光/观看/比率口径
references/reader-reaction.md      目标人群反应：读者会怎么想
references/de-ai-style.md          去 AI 味：语言风格检查
references/scoring-rubric.md       打分规则
references/rewrite-playbook.md     最小修改方法
references/rewrite-review-loop.md  改写并复审：规则、闸门、版本
assets/report-template.md          报告模板
assets/pre-publish-checklist.md    发布前勾选清单
assets/rewrite-review-template.md  改写 + 复审 + 对比模板
examples/sample-report.md          完整审核示例
scripts/precheck.py                确定性初筛（字数/标签/线索词）
scripts/wordlist.json              线索词表（可自行维护）
scripts/radar_chart.py             生成审核雷达图（PNG）
```

## 维护

- 词表只是线索，新增词后要跑一遍避免误伤（比如"最"这类单字不要直接放）。
- 平台规则变化时，更新 `compliance-redlines.md` 的版本号和对应条目。
- 想更贴合自己的账号，可以把后台真实数据补进 `engagement-motives.md` 第 7 节和 `outcome-metrics.md` 的账号级指标，形成自己的判断口径。
