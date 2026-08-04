# Business Brief — cv-portfolio-review（作品集视觉评估）

## 一句话定义

给出一位设计师候选人的作品集页面截图（PNG/JPEG/WebP），用 Gemini 等视觉模型并行评估**视觉设计质量、交互与案例深度**，输出带证据的评分、亮点、风险与面试建议，帮助 HR 完成招聘漏斗第 2 层（作品集评估）。

## 目标用户

- HR / 招聘官：设计师岗位候选人的作品集初筛
- 设计负责人：快速盘点多位候选人的真实设计水平
- 猎头：评估设计师作品集与客户岗位的匹配度

## 痛点

- 简历文字会说谎，作品集页面不会——但人工逐页看作品集耗时
- 设计师岗位核心能力（版式、色彩、信息层级、组件一致性）无法从简历文本判断
- 现有 cv-hunter 只能做 L1 简历文本匹配，缺视觉感知
- 作品集评估标准不一，需要统一的评估维度和可追溯证据

## 输入（每行 = 1 张作品集页面截图）

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `candidate_id` | string | 是 | 候选人唯一标识（本地用于聚合多页） |
| `page_id` | string | 是 | 页面唯一标识（如 portfolio-001-p3） |
| `page_screenshot` | asset_ref | 是 | PNG/JPEG/WebP 作品集页面截图 |
| `portfolio_context` | string | 否 | 可选：应聘岗位、候选人工龄、页面目标等参考上下文 |

## 云端步骤（Gemini 视觉模型并行）

1. **stp_visual1 视觉设计质量评估**：版式、字体、留白、色彩、信息层级、组件一致性
2. **stp_ux1 交互与案例深度评估**：页面流程、交互逻辑、B端/控制台场景、案例叙事
3. **stp_summary1 综合汇总**：合并两项评分 → 总分(0-100) + 分层 → 亮点/风险/面试建议

## 输出（每页 JSON）

```json
{
  "candidate_id": "...",
  "page_id": "...",
  "visual_score": 0-100,
  "ux_score": 0-100,
  "overall_score": 0-100,
  "tier": "strong|medium|weak",
  "visual_strengths": [{"aspect": "", "visual_evidence": ""}],
  "ux_strengths": [{"aspect": "", "visual_evidence": ""}],
  "issues": [{"severity": "P0|P1|P2|info", "category": "", "visual_observation": "", "suggested_fix": ""}],
  "interview_questions": [],
  "confidence": 0.0,
  "advisory_only": true
}
```

## 分层规则

- `strong`：总分 ≥80，视觉与交互均无 P0/P1 问题
- `medium`：60-79，或有少量 P2 问题
- `weak`：<60，或有 P0/P1 严重问题

## 本地侧（生成的 Agent Skill）

1. 作品集 PDF → 逐页渲染 PNG（PyMuPDF）
2. 组装 JSONL（每行一页截图），本地预检
3. 报价并等待确认 → 云端运行
4. 取回结果，本地审计（结构与证据）
5. 按 candidate_id 聚合多页评分 → 候选排名报告

## 证据纪律（关键）

- 所有评分必须基于截图可见现象，evidence 可回到原图复核
- 审美判断为 advisory（建议性），不替代人工审美裁决
- 不确定项标注 confidence + [unknown]
- 本地聚合后输出「作品集评估 + 面试建议」报告

## 定价与上架

- 每任务 = 1 页作品集截图评估
- 发布意图：与 cv-hunter 配套，形成 L1+L2 完整评估体系；可单独上架
