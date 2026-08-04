# cv-portfolio-review

设计师作品集视觉评估 Skill：用 Gemini 视觉模型批量评估候选人作品集页面的视觉设计质量与交互案例深度，输出带证据的评分、分层、亮点、风险与面试建议。

## 定位

- **层级**：招聘漏斗 L2 层（作品集评估）
- **配套**：与 cv-hunter（L1 简历文本评估）配套，形成 L1+L2 完整招聘评估体系
- **输入**：作品集页面截图（PNG/JPEG/WebP）
- **输出**：每页 JSON 评分 + 按候选人聚合的评估报告

## 场景

- HR / 招聘官：设计师岗位候选人的作品集初筛
- 设计负责人：快速盘点多位候选人的真实设计水平
- 猎头：评估设计师作品集与客户岗位的匹配度

## 前置要求

1. **LoomLoom CLI** 已安装并登录
   ```bash
   # 验证安装
   loomloom doctor
   ```

2. **Python 3.9+** 已安装（用于本地预处理）
   ```bash
   python3 --version
   ```

3. **PyMuPDF** 已安装（用于 PDF 渲染）
   ```bash
   pip install pymupdf
   ```

## 使用方法

### 1. 准备作品集 PDF

将候选人作品集 PDF 放入 `resumes/` 目录。

### 2. 运行评估

```bash
cd generated-skill/cv-portfolio-review
python3 scripts/run_evaluation.py --resumes-dir ../resumes --output-dir ../output
```

### 3. 查看结果

评估完成后，结果保存在 `../output/` 目录：
- `portfolio-assessment-report.md` - 候选人排名报告
- `result-rows.json` - 原始云端结果
- `local-audit.json` - 本地审计结果

## 输入格式

每个任务（每行）代表一张作品集页面截图：

```json
{
  "candidate_id": "candidate-001",
  "page_id": "portfolio-001-p3",
  "page_screenshot": "ia_xxx",
  "portfolio_context": "应聘岗位：UI设计师\n候选人工龄：4年\n页面目标：展示B端控制台设计"
}
```

## 评估维度

### 视觉质量（visual_score）

- 版式与信息层级
- 字体与留白
- 色彩与风格一致性
- 组件一致性
- 视觉动线

### 交互深度（ux_score）

- 页面流程与交互逻辑
- B端/控制台场景适配
- 案例叙事完整度
- 组件复用与设计规范
- 业务转化意识

### 分层规则

| 分层 | 条件 |
|---|---|
| **strong** | 总分 ≥80，无 P0/P1 问题 |
| **medium** | 60-79，或少量 P2 问题 |
| **weak** | <60，或有 P0/P1 问题 |

## 输出示例

```json
{
  "candidate_id": "fanyuanbo",
  "page_id": "portfolio-001-p1",
  "visual_score": 85,
  "ux_score": 88,
  "overall_score": 86,
  "tier": "strong",
  "visual_strengths": [
    {"aspect": "信息层级与版式结构", "visual_evidence": "长图整体采用暗黑科技风..."}
  ],
  "ux_strengths": [
    {"aspect": "B端/控制台场景适配", "visual_evidence": "提供了分屏可视化..."}
  ],
  "issues": [
    {"severity": "P2", "category": "色彩与整体风格一致性", "suggested_fix": "将该区块背景调性统一为暗色系"}
  ],
  "interview_suggestions": ["建议询问作品集页面交互状态处理细节"]
}
```

## 定价

- 每任务 = 1 张作品集页面评估
- 建议价格：¥0.10/任务（成本约 ¥0.08）
- 与 cv-hunter 配套使用更优惠

## 故障排除

### 问题：图片上传失败

- 检查文件格式是否为 PNG/JPEG/WebP
- 确认文件大小 < 10MB
- 尝试重新上传

### 问题：评估分数异常低

- 确认选择的页面是**产品设计页**（控制台、界面、模块）
- 避免选择封面、目录、个人履历页
- 参见「页面选择规则」

### 问题：API 限额

- 检查 LoomLoom 账户余额
- 确认 Gemini API 限额

## 相关技能

- **cv-hunter**：简历文本评估（L1 层）
- 配套使用：L1 简历 + L2 作品集 = 完整招聘评估

---

*本 Skill 由 cv-portfolio-review TemplateSpec (v2) 驱动，使用 Gemini 3.6 Flash 视觉模型*
