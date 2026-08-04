#!/usr/bin/env python3
"""
cv-portfolio-review 主运行脚本
用法: python3 scripts/run_evaluation.py --resumes-dir ../resumes --output-dir ../output
"""
import argparse
import json
import os
import subprocess
import sys
import time

# 配置
TEMPLATE_ID = "9f8478fe-2951-46dc-970c-c55fca5ed603"
VERSION_ID = "6608f2f3-f6f0-4377-ab49-a188af65f4d8"

def run_command(cmd, capture=True):
    """运行命令"""
    print(f"运行: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=capture, text=True)
    if result.returncode != 0:
        print(f"错误: {result.stderr}")
        return None
    return result.stdout

def main():
    parser = argparse.ArgumentParser(description='运行作品集评估')
    parser.add_argument('--resumes-dir', required=True, help='作品集 PDF 目录')
    parser.add_argument('--output-dir', required=True, help='输出目录')
    parser.add_argument('--job-context', default='{}', help='岗位上下文 JSON')

    args = parser.parse_args()

    # 创建输出目录
    os.makedirs(args.output_dir, exist_ok=True)
    os.makedirs(f"{args.output_dir}/pages", exist_ok=True)

    # 1. 渲染 PDF
    print("\n=== 步骤 1: 渲染作品集 PDF ===")
    cmd = [
        "python3", "scripts/prepare_portfolio.py",
        "--dir", args.resumes_dir,
        "--output", f"{args.output_dir}/pages"
    ]
    if not run_command(cmd):
        sys.exit(1)

    # 2. 上传资产
    print("\n=== 步骤 2: 上传图片资产 ===")
    cmd = [
        "python3", "scripts/upload_assets.py",
        "--dir", f"{args.output_dir}/pages",
        "--output", f"{args.output_dir}/asset_ids.json"
    ]
    if not run_command(cmd):
        sys.exit(1)

    # 3. 构建输入
    print("\n=== 步骤 3: 构建输入 ===")
    cmd = [
        "python3", "scripts/build_input.py",
        "--assets", f"{args.output_dir}/asset_ids.json",
        "--output", f"{args.output_dir}/input.jsonl"
    ]
    if not run_command(cmd):
        sys.exit(1)

    # 4. 预检
    print("\n=== 步骤 4: 预检 ===")
    cmd = [
        "python3", "scripts/preflight.py",
        "--input", f"{args.output_dir}/input.jsonl",
        "--output", f"{args.output_dir}/preflight.json"
    ]
    if not run_command(cmd):
        sys.exit(1)

    # 5. 上传输入
    print("\n=== 步骤 5: 上传输入 ===")
    cmd = [
        "loomloom", "orchestration-input", "upload",
        f"{args.output_dir}/input.jsonl",
        "-o", "json"
    ]
    output = run_command(cmd)
    if not output:
        sys.exit(1)

    input_data = json.loads(output)
    input_file_id = input_data.get('inputFileId')
    print(f"输入文件 ID: {input_file_id}")

    # 6. 预检并报价
    print("\n=== 步骤 6: 预检并报价 ===")
    cmd = [
        "loomloom", "template-spec", "precheck",
        TEMPLATE_ID, "--version-id", VERSION_ID,
        "--input-file-id", input_file_id,
        "-o", "json"
    ]
    output = run_command(cmd)
    if not output:
        sys.exit(1)

    precheck_data = json.loads(output)
    print(f"预估费用: {precheck_data.get('estimatedCost', {}).get('amount', 'N/A')}")

    # 7. 提交运行（需要用户确认）
    print("\n=== 步骤 7: 提交运行 ===")
    confirm = input("确认运行？(y/n): ")
    if confirm.lower() != 'y':
        print("取消运行")
        sys.exit(0)

    client_request_id = f"cv-portfolio-{int(time.time())}"
    cmd = [
        "loomloom", "template-spec", "run",
        TEMPLATE_ID, "--version-id", VERSION_ID,
        "--input-file-id", input_file_id,
        "--client-request-id", client_request_id,
        "-o", "json"
    ]
    output = run_command(cmd)
    if not output:
        sys.exit(1)

    run_data = json.loads(output)
    run_id = run_data.get('runId')
    print(f"运行 ID: {run_id}")

    # 8. 等待完成
    print("\n=== 步骤 8: 等待运行完成 ===")
    cmd = ["loomloom", "run", "watch", run_id, "-o", "json"]
    run_command(cmd)

    # 9. 取回结果
    print("\n=== 步骤 9: 取回结果 ===")
    cmd = [
        "loomloom", "run", "result-rows", run_id,
        "-o", "json", ">", f"{args.output_dir}/result-rows.json"
    ]
    run_command(cmd)

    # 10. 审计结果
    print("\n=== 步骤 10: 审计结果 ===")
    cmd = [
        "python3", "scripts/audit_results.py",
        "--results", f"{args.output_dir}/result-rows.json",
        "--output", f"{args.output_dir}/audit.json"
    ]
    run_command(cmd)

    # 11. 生成报告
    print("\n=== 步骤 11: 生成报告 ===")
    cmd = [
        "python3", "scripts/render_report.py",
        "--audit", f"{args.output_dir}/audit.json",
        "--output", f"{args.output_dir}/portfolio-assessment-report.md"
    ]
    run_command(cmd)

    print(f"\n=== 完成！结果保存在 {args.output_dir} ===")

if __name__ == '__main__':
    main()
