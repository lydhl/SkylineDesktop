# -*- coding: utf-8 -*-
"""
文件夹扫描脚本（仅扫描第一级目录）
功能：扫描指定文件夹的直接子项（不递归），输出为JSON格式
用法：python scan_folder.py <文件夹路径> [输出文件名]
"""

import os
import sys
import json
from datetime import datetime
from pathlib import Path


def scan_directory(root_path: str) -> dict:
    """
    扫描目录第一级内容
    """
    root_path = os.path.abspath(root_path)
    
    if not os.path.exists(root_path):
        raise FileNotFoundError(f"目录不存在: {root_path}")
    
    if not os.path.isdir(root_path):
        raise NotADirectoryError(f"不是一个目录: {root_path}")
    
    # 结构体定义
    structure = {
        "metadata": {
            "scan_time": datetime.now().isoformat(),
            "root_path": root_path
        },
        "items": []  # 第一级目录下的所有文件和文件夹
    }
    
    # 只遍历第一级
    for item_name in os.listdir(root_path):
        item_path = os.path.join(root_path, item_name)
        is_dir = os.path.isdir(item_path)
        
        item_info = {
            "name": item_name,                      # 名称
            "type": "folder" if is_dir else "file", # 类型
            "target_folder": "",                    # 目标文件夹（由AI填写）
            "action": "move"                        # 操作类型：move/skip/delete
        }
        
        # 如果是文件，添加扩展名信息
        if not is_dir:
            item_info["extension"] = Path(item_path).suffix.lower()
        
        structure["items"].append(item_info)
    
    # 按类型和名称排序（文件夹在前）
    structure["items"].sort(key=lambda x: (x["type"] != "folder", x["name"].lower()))
    
    return structure


def main():
    if len(sys.argv) < 2:
        print("用法: python scan_folder.py <文件夹路径> [输出文件名]")
        print("示例: python scan_folder.py D:\\Downloads")
        sys.exit(1)
    
    folder_path = sys.argv[1]
    
    # 确定输出文件名
    if len(sys.argv) >= 3:
        output_file = sys.argv[2]
    else:
        folder_name = os.path.basename(os.path.abspath(folder_path))
        output_file = f"{folder_name}_structure.json"
    
    print(f"正在扫描目录: {folder_path}")
    
    try:
        structure = scan_directory(folder_path)
        
        # 统计
        folders = sum(1 for i in structure["items"] if i["type"] == "folder")
        files = sum(1 for i in structure["items"] if i["type"] == "file")
        
        # 输出到JSON文件
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(structure, f, ensure_ascii=False, indent=2)
        
        print(f"\n扫描完成!")
        print(f"文件夹数量: {folders}")
        print(f"文件数量: {files}")
        print(f"\n结构文件已保存到: {output_file}")
        
    except Exception as e:
        print(f"错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
