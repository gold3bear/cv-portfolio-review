#!/usr/bin/env python3
"""
生成作品集评估报告
用法: python3 scripts/render_report.py --audit audit.json --output report.md
"""
import argparse
import json
import os
import sys
from collections import defaultdict

def render_report(audit_file, output_file):
    """渲染评估报告"""
    if not os.path.exists(audit_file):
        print(f"错误: 文件 {audit_file} 不存在")
        sys.exit(1)

    with open(audit_file) as f:
        audit = json.load(f)

    # 按 candidate_id 聚合
    candidates = defaultdict(lambda: {'pages': [], 'scores': []})

    for row in audit.get('rows', []):
        row_index = row.get('rowIndex')
        artifacts = row.get('artifacts', [])

        # 提取评分
        visual_score = None
        ux_score = None
        tier = None

        for artifact in artifacts:
            inline_text = artifact.get('inlineText')
            if not inline_text:
                continue
            try:
                output = json.loads(inline_text)
                step_id = artifact.get('stepId')

                if step_id == 'stp_vis001':
                    visual_score = output.get('visual_score')
                elif step_id == 'stp_ux0001':
                    ux_score = output.get('ux_score')
                elif step_id == 'stp_sum001':
                    tier = output.get('tier')
            except:
                pass

        if visual_score is not None and ux_score is not None:
            avg_score = (visual_score + ux_score) // 2
            candidates['unknown']['scores'].append(avg_score)
            candidates['unknown']['pages'].append({
                'rowIndex': row_index,
                'visual': visual_score,
                'ux': ux_score,
                'tier': tier
            })

    # 生成报告
    lines = [
        "# 设计师作品集评估报告",
        "",
        f"- 评估时间：{pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}",
        f"- 评估页面：{audit['total']} 张",
        "",
        "## 评估结果",
        "",
        "| 候选人 | 页面数 | 平均分 | 最高分 | 分层 |",
        "| --- | --- | --- | --- | --- |"
    ]

    for candidate_id, data in sorted(candidates.items(), key=lambda x: -max(x[1]['scores'] or [0])):
        if data['scores']:
            avg = sum(data['scores']) // len(data['scores'])
            max_score = max(data['scores'])
            tier = data['pages'][0].get('tier', '-') if data['pages'] else '-'
            lines.append(f"| {candidate_id} | {len(data['pages'])} | {avg} | {max_score} | {tier} |")

    lines.append("")
    lines.append("---")
    lines.append("*报告由 cv-portfolio-review AI 技能生成*")

    # 写入文件
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

    print(f"报告已生成: {output_file}")

def main():
    parser = argparse.ArgumentParser(description='生成作品集评估报告')
    parser.add_argument('--audit', required=True, help='审计结果文件')
    parser.add_argument('--output', default='report.md', help='输出报告文件')

    args = parser.parse_args()

    render_report(args.audit, args.output)

if __name__ == '__main__':
    main()
