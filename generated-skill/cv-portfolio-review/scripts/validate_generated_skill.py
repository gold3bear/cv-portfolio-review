#!/usr/bin/env python3
"""
验证生成的 Skill
用法: python3 scripts/validate_generated_skill.py
"""
import os
import sys

def validate_skill():
    """验证 Skill 结构"""
    errors = []
    warnings = []

    # 检查必需文件
    required_files = [
        'SKILL.md',
        'agents/openai.yaml',
        'scripts/prepare_portfolio.py',
        'scripts/upload_assets.py',
        'scripts/build_input.py',
        'scripts/preflight.py',
        'scripts/audit_results.py',
        'scripts/render_report.py',
        'scripts/run_evaluation.py'
    ]

    for f in required_files:
        path = f"generated-skill/cv-portfolio-review/{f}"
        if not os.path.exists(path):
            errors.append(f"缺少文件: {f}")

    # 检查目录结构
    required_dirs = [
        'generated-skill/cv-portfolio-review',
        'generated-skill/cv-portfolio-review/agents',
        'generated-skill/cv-portfolio-review/scripts'
    ]

    for d in required_dirs:
        if not os.path.exists(d):
            errors.append(f"缺少目录: {d}")

    # 输出结果
    if errors:
        print("❌ 验证失败:")
        for e in errors:
            print(f"  - {e}")
        return False

    if warnings:
        print("⚠️  验证警告:")
        for w in warnings:
            print(f"  - {w}")

    print("✅ 验证通过！")
    return True

if __name__ == '__main__':
    if validate_skill():
        sys.exit(0)
    else:
        sys.exit(1)
