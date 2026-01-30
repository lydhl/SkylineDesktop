# -*- coding: utf-8 -*-
"""
文件夹整理脚本
功能：根据AI整理好的目录结构体，重新组织第一级目录
用法：python organize_folder.py <结构体JSON文件> [--dry-run]
"""

import os
import sys
import json
import shutil
from datetime import datetime


def load_structure(json_file: str) -> dict:
    """
    加载结构体JSON文件
    """
    with open(json_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def organize_items(structure: dict, dry_run: bool = False) -> dict:
    """
    根据结构体整理文件和文件夹
    """
    root_path = structure["metadata"]["root_path"]
    
    if not os.path.exists(root_path):
        raise FileNotFoundError(f"根目录不存在: {root_path}")
    
    stats = {
        "moved": 0,
        "skipped": 0,
        "deleted": 0,
        "errors": [],
        "created_folders": set()
    }
    
    print(f"\n{'[预览模式]' if dry_run else '[执行模式]'} 开始整理...")
    print(f"根目录: {root_path}\n")
    
    for item in structure["items"]:
        name = item["name"]
        item_type = item["type"]
        target_folder = item.get("target_folder", "").strip()
        action = item.get("action", "move").lower()
        
        source_path = os.path.join(root_path, name)
        
        # 检查源是否存在
        if not os.path.exists(source_path):
            error_msg = f"不存在: {name}"
            stats["errors"].append(error_msg)
            print(f"  [错误] {error_msg}")
            continue
        
        # 根据操作类型处理
        if action == "skip":
            print(f"  [跳过] {name}")
            stats["skipped"] += 1
            continue
        
        elif action == "delete":
            print(f"  [删除] {name}")
            if not dry_run:
                try:
                    if os.path.isdir(source_path):
                        shutil.rmtree(source_path)
                    else:
                        os.remove(source_path)
                    stats["deleted"] += 1
                except Exception as e:
                    stats["errors"].append(f"删除失败 {name}: {e}")
            else:
                stats["deleted"] += 1
            continue
        
        elif action == "move":
            # 如果没有指定目标文件夹，跳过
            if not target_folder:
                print(f"  [跳过] {name} (未指定目标)")
                stats["skipped"] += 1
                continue
            
            # 计算目标路径
            target_dir = os.path.join(root_path, target_folder)
            target_path = os.path.join(target_dir, name)
            
            # 如果源和目标相同，跳过
            if os.path.normpath(source_path) == os.path.normpath(target_path):
                print(f"  [跳过] {name} (已在目标位置)")
                stats["skipped"] += 1
                continue
            
            # 处理名称冲突
            if os.path.exists(target_path):
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                base, ext = os.path.splitext(name) if item_type == "file" else (name, "")
                new_name = f"{base}_{timestamp}{ext}"
                target_path = os.path.join(target_dir, new_name)
                print(f"  [重命名] {name} -> {new_name}")
            
            print(f"  [移动] {name} -> {target_folder}/")
            
            if not dry_run:
                try:
                    if not os.path.exists(target_dir):
                        os.makedirs(target_dir)
                        stats["created_folders"].add(target_folder)
                    shutil.move(source_path, target_path)
                    stats["moved"] += 1
                except Exception as e:
                    stats["errors"].append(f"移动失败 {name}: {e}")
            else:
                stats["created_folders"].add(target_folder)
                stats["moved"] += 1
        
        else:
            print(f"  [跳过] {name} (未知操作: {action})")
            stats["skipped"] += 1
    
    return stats


def main():
    if len(sys.argv) < 2:
        print("用法: python organize_folder.py <结构体JSON文件> [--dry-run]")
        print("\n选项:")
        print("  --dry-run  预览模式，不实际执行")
        print("\n示例:")
        print("  python organize_folder.py Downloads_structure.json --dry-run")
        print("  python organize_folder.py Downloads_structure.json")
        sys.exit(1)
    
    json_file = sys.argv[1]
    dry_run = "--dry-run" in sys.argv
    
    if not os.path.exists(json_file):
        print(f"错误: 文件不存在: {json_file}")
        sys.exit(1)
    
    try:
        structure = load_structure(json_file)
        
        print(f"根目录: {structure['metadata']['root_path']}")
        print(f"项目数量: {len(structure['items'])}")
        
        if not dry_run:
            confirm = input("\n确认执行? (y/n): ").strip().lower()
            if confirm != 'y':
                print("已取消")
                sys.exit(0)
        
        stats = organize_items(structure, dry_run=dry_run)
        
        print("\n" + "="*40)
        print("完成!" if not dry_run else "预览完成!")
        print(f"  移动: {stats['moved']}")
        print(f"  跳过: {stats['skipped']}")
        print(f"  删除: {stats['deleted']}")
        print(f"  新建文件夹: {len(stats['created_folders'])}")
        
        if stats["errors"]:
            print(f"\n错误 ({len(stats['errors'])} 个):")
            for e in stats["errors"]:
                print(f"  - {e}")
        
        if dry_run:
            print("\n移除 --dry-run 参数以执行实际操作")
        
    except Exception as e:
        print(f"错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
