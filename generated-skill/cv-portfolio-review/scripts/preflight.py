#!/usr/bin/env python3
"""
本地预检输入文件
用法: python3 scripts/preflight.py --input input.jsonl --output preflight.json
"""
import argparse
import json
import os
import sys

def validate_row(row, index):
    """验证单行输入"""
    errors = []

    required_fields = ['candidate_id', 'page_id', 'page_screenshot']
    for field in required_fields:
        if field not in row or not row[field]:
            errors.append(f"缺少必填字段: {field}")

    # 检查 asset_id 格式
    if 'page_screenshot' in row:
        asset_id = row['page_screenshot']
        if not asset_id.startswith('ia_'):
            errors.append(f"无效的 asset_id 格式: {asset_id}")

    return errors

def preflight(input_file, output_file):
    """预检输入文件"""
    if not os.path.exists(input_file):
        print(f"错误: 文件 {input_file} 不存在")
        sys.exit(1)

    rows = []
    with open(input_file, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
                rows.append(row)
            except json.JSONDecodeError as e:
                print(f"错误: 第 {line_num} 行 JSON 解析失败: {e}")
                sys.exit(1)

    # 验证每一行
    failures = []
    for index, row in enumerate(rows):
        errors = validate_row(row, index)
        if errors:
            failures.append({
                'row': index,
                'errors': errors
            })

    # 输出结果
    result = {
        'total': len(rows),
        'failures': failures,
        'passed': len(rows) - len(failures)
    }

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2)

    print(f"预检结果: {result['passed']}/{result['total']} 通过")
    if failures:
        print(f"失败: {len(failures)} 行")
        for f in failures[:5]:
            print(f"  行 {f['row']}: {f['errors']}")

    return result['passed'] > 0

def main():
    parser = argparse.ArgumentParser(description='本地预检输入文件')
    parser.add_argument('--input', required=True, help='输入 JSONL 文件')
    parser.add_argument('--output', default='preflight.json', help='输出预检结果文件')

    args = parser.parse_args()

    if preflight(args.input, args.output):
        print("预检通过！")
    else:
        print("预检失败，请检查输入文件")
        sys.exit(1)

if __name__ == '__main__':
    main()
