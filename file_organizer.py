#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件批量整理工具 file_organizer.py
=================================

功能：
  ① organize - 按扩展名分类整理到文件夹
  ② rename   - 批量重命名（前缀 + 序号）
  ③ dup      - 查找重复文件（按内容 MD5）
  ④ clean    - 清理空文件夹

实现：仅使用 Python 标准库（os、hashlib、shutil、argparse），无需安装依赖。

用法示例：
  python3 file_organizer.py organize /tmp/test_org        # 按扩展名分类
  python3 file_organizer.py rename /tmp/test_org -p 备份_  # 批量重命名
  python3 file_organizer.py dup /tmp/test_org             # 查找重复文件
  python3 file_organizer.py clean /tmp/test_org           # 清理空文件夹
"""

import os
import sys
import argparse
import hashlib
import shutil

_CHUNK_SIZE = 1024 * 64  # MD5 计算时的分块大小（64KB）


def _iter_files(root):
    """递归收集目录下所有普通文件（跳过隐藏文件），返回排序后的绝对路径列表。"""
    files = []
    for dirpath, _dirnames, filenames in os.walk(root):
        for name in filenames:
            if name.startswith("."):
                continue
            files.append(os.path.join(dirpath, name))
    files.sort()
    return files


def _md5(path):
    """按内容分块计算文件的 MD5 值。"""
    h = hashlib.md5()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(_CHUNK_SIZE)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def organize(root):
    """① 按扩展名分类整理：将目录下所有文件移动到 root/<扩展名>/ 下。"""
    files = _iter_files(root)
    if not files:
        print("没有找到需要整理的文件。")
        return 0
    moved = 0
    for path in files:
        ext = os.path.splitext(path)[1].lstrip(".").lower()
        folder = ext if ext else "noext"  # 无扩展名文件放入 noext 目录
        dest_dir = os.path.join(root, folder)
        if os.path.dirname(path) == dest_dir:
            continue  # 已在该分类目录中，跳过
        os.makedirs(dest_dir, exist_ok=True)
        name = os.path.basename(path)
        stem, ext2 = os.path.splitext(name)
        dest = os.path.join(dest_dir, name)
        n = 1
        while os.path.exists(dest):  # 同名冲突时追加 (1)、(2)...
            dest = os.path.join(dest_dir, f"{stem}({n}){ext2}")
            n += 1
        shutil.move(path, dest)
        print(f"[移动] {path}  ->  {dest}")
        moved += 1
    print(f"完成：共移动 {moved} 个文件。")
    return moved


def rename(root, prefix):
    """② 批量重命名：按“前缀 + 序号”重命名，保留原扩展名。"""
    files = _iter_files(root)
    if not files:
        print("没有找到需要重命名的文件。")
        return 0
    width = len(str(len(files)))  # 序号位数，如 12 个文件则 01~12
    renamed = 0
    for i, path in enumerate(files, 1):
        _stem, ext = os.path.splitext(path)
        seq = str(i).zfill(width)
        dest = os.path.join(os.path.dirname(path), f"{prefix}{seq}{ext}")
        n = 1
        while os.path.exists(dest):  # 冲突时追加 _1、_2...
            dest = os.path.join(os.path.dirname(path), f"{prefix}{seq}_{n}{ext}")
            n += 1
        os.rename(path, dest)
        print(f"[重命名] {path}  ->  {dest}")
        renamed += 1
    print(f"完成：共重命名 {renamed} 个文件（前缀：{prefix}）。")
    return renamed


def find_duplicates(root):
    """③ 查找重复文件：先按大小分组，再按内容 MD5 精确比对。"""
    files = _iter_files(root)
    by_size = {}
    for path in files:
        try:
            size = os.path.getsize(path)
        except OSError:
            continue
        by_size.setdefault(size, []).append(path)

    groups = []
    for size, paths in by_size.items():
        if len(paths) < 2:
            continue
        by_md5 = {}
        for path in paths:
            by_md5.setdefault(_md5(path), []).append(path)
        for md5_val, same in by_md5.items():
            if len(same) >= 2:
                groups.append((md5_val, size, same))

    if not groups:
        print("未发现重复文件。")
        return []
    for md5_val, size, same in groups:
        print(f"[重复组] MD5: {md5_val}  大小: {size} 字节  共 {len(same)} 个文件：")
        for idx, path in enumerate(same):
            tag = "原文件" if idx == 0 else "重复  "
            print(f"    {tag}: {path}")
    print(f"完成：共发现 {len(groups)} 组重复文件。")
    return groups


def clean_empty_dirs(root):
    """④ 清理空文件夹：自底向上删除所有空目录（保留根目录）。"""
    removed = 0
    for dirpath, _dirnames, _filenames in os.walk(root, topdown=False):
        if dirpath == root:
            continue
        if os.path.basename(dirpath).startswith("."):
            continue  # 跳过隐藏目录
        try:
            os.rmdir(dirpath)  # 非空目录会抛出 OSError，自动跳过
        except OSError:
            continue
        print(f"[删除空目录] {dirpath}")
        removed += 1
    if removed == 0:
        print("没有发现空文件夹。")
    else:
        print(f"完成：共删除 {removed} 个空文件夹。")
    return removed


def main():
    parser = argparse.ArgumentParser(
        prog="file_organizer.py",
        description=(
            "文件批量整理工具 —— 按扩展名分类 / 批量重命名 / 查找重复文件 / 清理空文件夹。\n"
            "仅使用 Python 标准库（os、hashlib、shutil），无需安装任何依赖。"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "示例：\n"
            "  python3 file_organizer.py organize /tmp/test_org        # ① 按扩展名分类\n"
            "  python3 file_organizer.py rename /tmp/test_org -p 备份_  # ② 批量重命名\n"
            "  python3 file_organizer.py dup /tmp/test_org             # ③ 查找重复文件\n"
            "  python3 file_organizer.py clean /tmp/test_org           # ④ 清理空文件夹"
        ),
    )
    sub = parser.add_subparsers(dest="command", metavar="命令", help="要执行的功能")

    p_org = sub.add_parser("organize", help="① 按扩展名分类整理到文件夹")
    p_org.add_argument("目录", help="要整理的目录路径")
    p_org.set_defaults(func=lambda a: organize(a.目录))

    p_ren = sub.add_parser("rename", help="② 批量重命名（前缀 + 序号）")
    p_ren.add_argument("目录", help="要重命名的目录路径")
    p_ren.add_argument("-p", "--prefix", default="文件", help="重命名前缀（默认：文件）")
    p_ren.set_defaults(func=lambda a: rename(a.目录, a.prefix))

    p_dup = sub.add_parser("dup", help="③ 查找重复文件（按内容 MD5）")
    p_dup.add_argument("目录", help="要扫描的目录路径")
    p_dup.set_defaults(func=lambda a: find_duplicates(a.目录))

    p_cln = sub.add_parser("clean", help="④ 清理空文件夹")
    p_cln.add_argument("目录", help="要清理的目录路径")
    p_cln.set_defaults(func=lambda a: clean_empty_dirs(a.目录))

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(1)
    if not os.path.isdir(args.目录):
        print(f"错误：目录不存在或不是文件夹：{args.目录}", file=sys.stderr)
        sys.exit(1)
    args.func(args)


if __name__ == "__main__":
    main()
