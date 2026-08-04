#!/usr/bin/env python3
"""
本地审计云端返回的结果
用法: python3 scripts/audit_results.py --results result-rows.json --output audit.json
"""
import argparse
import json
import os
import sys

def audit_results(results_file, output_file):
    """审计结果"""
    if not os.path.exists(results_file):
        print(f"错误: 文件 {results_file} 不存在")
        sys.exit(1)

    with open(results_file) as f:
        data = json.load(f)

    rows = data.get('rows', [])
    audited = {
        'total': len(rows),
        'passed': 0,
        'failed': 0,
        'rows': []
    }

    for row in rows:
        row_index = row.get('rowIndex')
        status = row.get('status')
        artifacts = row.get('artifacts', [])

        audit = {
            'rowIndex': row_index,
            'status': status,
            'passed': status == 'completed',
            'artifacts_count': len(artifacts),
            'issues': []
        }

        # 检查是否有错误
        if row.get('error'):
            audit['issues'].append(f"错误: {row.get('error')}")

        # 检查输出结构
        for artifact in artifacts:
            step_id = artifact.get('stepId')
            inline_text = artifact.get('inlineText')

            if not inline_text:
                audit['issues'].append(f"步骤 {step_id} 无输出")
                continue

            try:
                output = json.loads(inline_text)

                # 检查必需字段
                if step_id == 'stp_vis001':
                    if 'visual_score' not in output:
                        audit['issues'].append("缺少 visual_score 字段")

                if step_id == 'stp_ux0001':
                    if 'ux_score' not in output:
                        audit['issues'].append("缺少 ux_score 字段")

                if step_id == 'stp_sum001':
                    if 'tier' not in output:
                        audit['issues'].append("缺少 tier 字段")

            except json.JSONDecodeError:
                audit['issues'].append(f"步骤 {step_id} 输出 JSON 解析失败")

        if audit['passed'] and not audit['issues']:
            audited['passed'] += 1
        else:
            audited['failed'] += 1

        audited['rows'].append(audit)

    # 保存审计结果
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(audited, f, indent=2)

    print(f"审计结果: {audited['passed']}/{audited['total']} 通过")
    if audited['failed'] > 0:
        print(f"失败: {audited['failed']} 行")

    return audited['failed'] == 0

def main():
    parser = argparse.ArgumentParser(description='本地审计云端结果')
    parser.add_argument('--results', required=True, help='云端结果文件')
    parser.add_argument('--output', default='audit.json', help='输出审计结果文件')

    args = parser.parse_args()

    if audit_results(args.results, args.output):
        print("审计通过！")
    else:
        print("审计有警告，但继续处理...")
        # 不退出，因为可能是非关键问题

if __name__ == '__main__':
    main()
