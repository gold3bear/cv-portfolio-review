#!/usr/bin/env python3
"""
构建 JSONL 输入文件
用法: python3 scripts/build_input.py --assets asset_ids.json --context contexts.json --output input.jsonl
"""
import argparse
import json
import os
import sys

def build_input(asset_ids_file, contexts_file, output_file):
    """构建 JSONL 输入文件"""

    # 读取 asset ID 映射
    with open(asset_ids_file) as f:
        asset_ids = json.load(f)

    # 读取上下文（可选）
    contexts = {}
    if contexts_file and os.path.exists(contexts_file):
        with open(contexts_file) as f:
            contexts = json.load(f)

    # 构建输入
    rows = []
    for filename, asset_id in asset_ids.items():
        # 从文件名提取 candidate_id 和 page_id
        base = os.path.splitext(filename)[0]
        parts = base.rsplit('-p', 1)
        if len(parts) == 2:
            candidate_id = parts[0]
            page_id = base
        else:
            candidate_id = base
            page_id = base

        # 获取上下文
        context = contexts.get(candidate_id, "应聘岗位：UI设计师\n候选人工龄：待确认\n页面目标：作品集页面评估")

        row = {
            "candidate_id": candidate_id,
            "page_id": page_id,
            "page_screenshot": asset_id,
            "portfolio_context": context
        }
        rows.append(row)

    # 写入 JSONL
    with open(output_file, 'w', encoding='utf-8') as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + '\n')

    print(f"构建输入: {len(rows)} 行 -> {output_file}")
    return len(rows)

def main():
    parser = argparse.ArgumentParser(description='构建 JSONL 输入文件')
    parser.add_argument('--assets', required=True, help='asset ID 映射文件')
    parser.add_argument('--context', help='候选人上下文文件（可选）')
    parser.add_argument('--output', default='input.jsonl', help='输出 JSONL 文件')

    args = parser.parse_args()

    if not os.path.exists(args.assets):
        print(f"错误: 文件 {args.assets} 不存在")
        sys.exit(1)

    build_input(args.assets, args.context, args.output)

if __name__ == '__main__':
    main()
