#!/usr/bin/env python3
"""
渲染作品集 PDF 为 PNG 图片
用法: python3 scripts/prepare_portfolio.py --dir resumes --output pages
"""
import argparse
import os
import fitz
import sys

def render_pdf_pages(pdf_dir, output_dir, scale=0.5, max_pages=10):
    """将 PDF 渲染为 PNG 图片"""
    os.makedirs(output_dir, exist_ok=True)

    pdf_files = [f for f in os.listdir(pdf_dir) if f.lower().endswith('.pdf')]
    if not pdf_files:
        print(f"警告: 目录 {pdf_dir} 中没有找到 PDF 文件")
        return []

    rendered = []
    for pdf_file in pdf_files:
        pdf_path = os.path.join(pdf_dir, pdf_file)
        # 从文件名提取 candidate_id
        candidate_id = pdf_file.split('】')[0].replace('【', '').strip()
        candidate_id = candidate_id.replace('作品集', '').strip()

        doc = fitz.open(pdf_path)
        print(f"处理: {pdf_file} ({len(doc)} 页)")

        # 渲染前 N 页
        for page_num in range(min(max_pages, len(doc))):
            page = doc[page_num]
            pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale))
            output_name = f"{candidate_id}-p{page_num+1}.png"
            output_path = os.path.join(output_dir, output_name)
            pix.save(output_path)
            rendered.append({
                'candidate_id': candidate_id,
                'page_id': f"{candidate_id}-p{page_num+1}",
                'file': output_path
            })
            print(f"  渲染: {output_name}")

        doc.close()

    print(f"\n共渲染 {len(rendered)} 张图片到 {output_dir}")
    return rendered

def main():
    parser = argparse.ArgumentParser(description='渲染作品集 PDF 为 PNG 图片')
    parser.add_argument('--dir', default='resumes', help='作品集 PDF 目录')
    parser.add_argument('--output', default='pages', help='输出 PNG 目录')
    parser.add_argument('--scale', type=float, default=0.5, help='缩放比例')
    parser.add_argument('--max-pages', type=int, default=10, help='每个 PDF 最大渲染页数')

    args = parser.parse_args()

    if not os.path.exists(args.dir):
        print(f"错误: 目录 {args.dir} 不存在")
        sys.exit(1)

    render_pdf_pages(args.dir, args.output, args.scale, args.max_pages)

if __name__ == '__main__':
    main()
