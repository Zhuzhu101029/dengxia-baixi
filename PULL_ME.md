# ⚠️ 成员二请注意：本分支已由成员四代为创建

## 你需要做的事

**先 pull，再推。**

```bash
git fetch origin
git checkout member-02          # 如果本地还没有这个分支
# 或者，如果你本地已有 member-02：
git pull origin member-02
```

## 为什么

2026-12-09 凌晨，剧本 V3.0 的交付文件先被误放进了 `member-04`（成员四的分支），
随后已从 `member-04` 中撤销，并**基于 `main` 新建了 `member-02` 分支**，
把剧本文件放到了这里：

```
docs/2026-12-09-story-v3/
├── README.md
├── 提交说明.txt
└── 灯下百戏-火焚-V3.0.md
```

这个分支的父提交是 `main` 的 `62b2ab3`，**只有这一个提交**（`ec398fa`），
没有夹带任何成员四的灰盒、CAD 或渲染图。

## 如果你本地已经有 member-02 分支

**不要直接 `git push -f`**。你本地的分支和远端这个分支没有共同祖先，
强推会把这份剧本冲掉。

正确做法：

```bash
# 方案 A：直接切到远端版本（本地没有未提交改动时）
git fetch origin
git reset --hard origin/member-02

# 方案 B：保留你本地的工作，把它 rebase 到远端分支上
git fetch origin
git rebase origin/member-02
```

如果你本地 member-02 上已经有你自己的剧情文件，用方案 B。
有冲突的话按你自己文件的版本为准，剧本这三个文件保持原样即可。

## 提交信息

```
commit ec398fa
Author: 张天华
Date:   2026-12-09 02:02

docs(story): 新增剧本 V3.0《灯下百戏·戏中戏〈火焚〉》
```

提交信息用的是 `提交说明.txt` 里给的那份原文，没有改动。

---

有任何问题找成员四（张天华）。
