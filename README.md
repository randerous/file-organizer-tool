# 🗂️ 文件批量整理工具

> AI 工坊开源 · MIT License · 欢迎 Star ⭐

按类型自动分类、批量重命名、查找重复文件、清理空目录。桌面/网盘下载目录一键变整洁，**纯 Python 标准库实现，零依赖**。

## 功能

| 命令 | 作用 |
|------|------|
| `organize` | 按扩展名分类：文件自动归类到各自类型文件夹（无扩展名归入 `noext`） |
| `rename` | 批量重命名：前缀 + 序号，自动补零，保留原扩展名 |
| `dup` | 查找重复文件：先按大小分组、再按内容 MD5 精确比对 |
| `clean` | 清理空文件夹：自底向上删除，保留根目录 |

## 环境要求

- Python 3.6+，零依赖（仅标准库）

## 用法

```bash
# ① 按扩展名分类整理
python3 file_organizer.py organize 下载目录
# ② 批量重命名
python3 file_organizer.py rename 下载目录 -p 素材 -n 1
# ③ 查找重复文件
python3 file_organizer.py dup 下载目录
# ④ 清理空文件夹
python3 file_organizer.py clean 下载目录
```

## 联系与合作

- 开源主页：[github.com/randerous](https://github.com/randerous)
- 需要定制 / 企业版 / 一键安装包：联系 AI 工坊（见主页链接）

MIT © 2026 AI 工坊
