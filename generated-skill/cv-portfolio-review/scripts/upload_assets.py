#!/usr/bin/env python3
"""
上传图片资产到 LoomLoom
用法: python3 scripts/upload_assets.py --dir pages --output asset_ids.json
"""
import argparse
import json
import os
import subprocess
import sys

def upload_asset(file_path):
    """上传单个图片资产"""
    cmd = [
        'loomloom', 'input-asset', 'upload',
        file_path,
        '--content-type', 'image/png',
        '-o', 'json'
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"错误: 上传失败 {file_path}: {result.stderr}")
        return None

    try:
        data = json.loads(result.stdout)
        return data.get('inputAssetId')
    except:
        print(f"错误: 解析响应失败: {result.stdout}")
        return None

def upload_assets(dir_path, output_file):
    """上传目录下所有图片资产"""
    image_files = [f for f in os.listdir(dir_path)
                   if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))]

    if not image_files:
        print(f"警告: 目录 {dir_path} 中没有找到图片文件")
        return {}

    asset_ids = {}
    for image_file in image_files:
        file_path = os.path.join(dir_path, image_file)
        print(f"上传: {image_file}...")
        asset_id = upload_asset(file_path)
        if asset_id:
            asset_ids[image_file] = asset_id
            print(f"  -> {asset_id}")
        else:
            print(f"  -> 上传失败")

    # 保存 asset ID 映射
    with open(output_file, 'w') as f:
        json.dump(asset_ids, f, indent=2)

    print(f"\n共上传 {len(asset_ids)} 个资产，保存到 {output_file}")
    return asset_ids

def main():
    parser = argparse.ArgumentParser(description='上传图片资产到 LoomLoom')
    parser.add_argument('--dir', default='pages', help='图片目录')
    parser.add_argument('--output', default='asset_ids.json', help='输出 asset ID 映射文件')

    args = parser.parse_args()

    if not os.path.exists(args.dir):
        print(f"错误: 目录 {args.dir} 不存在")
        sys.exit(1)

    upload_assets(args.dir, args.output)

if __name__ == '__main__':
    main()
