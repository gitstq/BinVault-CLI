<div align="center">

# 🗄️ BinVault-CLI

**Lightweight Terminal CLI Binary Intelligent Management Engine**

*轻量级终端CLI二进制文件智能管理引擎*

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey)](https://github.com/gitstq/BinVault-CLI)
[![Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen)](requirements.txt)

[English](#english) | [简体中文](#简体中文) | [繁體中文](#繁體中文)

</div>

---

## <a name="english"></a> 🎉 English

### Introduction

**BinVault-CLI** is a lightweight, zero-dependency terminal tool that intelligently manages CLI binaries from GitHub Releases. It automatically detects your platform, architecture, and libc type, then downloads and installs the best-matching binary with a single command.

**Inspired by** the pain of manually downloading and managing CLI tools across different platforms, BinVault brings the convenience of package managers to GitHub Releases without requiring any external dependencies.

### ✨ Core Features

- **🧠 Smart Asset Matching** — Automatically scores and selects the best binary for your platform (Linux/macOS/Windows × amd64/arm64/386/arm)
- **🔍 Auto Platform Detection** — Detects OS, architecture, and libc type (glibc/musl) automatically
- **📦 GitHub Releases Integration** — Install any tool published on GitHub Releases with one command
- **🔄 One-Command Updates** — Update all installed tools to their latest versions instantly
- **🐚 Shell Completion** — Generate completion scripts for bash, zsh, and fish
- **⚡ Zero Dependencies** — Pure Python standard library, no pip install required for core functionality
- **🛡️ Safe Installation** — Automatic backup before updates, easy rollback
- **📊 Manifest Tracking** — Track all installed tools with versions and metadata

### 🚀 Quick Start

#### Requirements
- Python 3.8+
- Internet connection

#### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/BinVault-CLI.git
cd BinVault-CLI

# Run directly (no install needed)
python binvault.py --help

# Or install via pip
pip install -e .
```

#### Usage

```bash
# Install a tool from GitHub Releases
binvault install junegunn fzf

# Install specific version
binvault install sharkdp bat --tag v0.24.0

# List installed tools
binvault list

# Update all tools
binvault update

# Update specific tool
binvault update fzf

# Show tool info
binvault info fzf

# Uninstall a tool
binvault uninstall fzf

# Generate shell completion
binvault completion bash > ~/.bash_completion.d/binvault
```

### 📖 Detailed Usage Guide

#### Install Command

```bash
binvault install <owner> <repo> [options]
```

Options:
- `--tag <tag>` — Install specific release tag (default: latest)
- `--asset <name>` — Specify exact asset name
- `--name <name>` — Custom tool name alias

#### Examples

```bash
# Install ripgrep
binvault install BurntSushi ripgrep

# Install fd with custom name
binvault install sharkdp fd --name fd-find

# Install specific version of bat
binvault install sharkdp bat --tag v0.23.0
```

### 💡 Design Philosophy

**Why BinVault?**

Many awesome CLI tools distribute binaries via GitHub Releases, but installing them requires:
1. Finding the correct release page
2. Identifying the right asset for your platform
3. Downloading and extracting manually
4. Moving to PATH and making executable

BinVault automates all of this with intelligent platform detection and asset scoring.

**Technical Choices:**
- **Python standard library only** — Maximum portability, no dependency hell
- **Frecency-based asset scoring** — Platform + arch + libc + format weighted matching
- **Symlink-based installation** — Clean installs with easy version switching

### 📦 Packaging & Deployment

```bash
# Run tests
make test

# Build distribution
make build

# Install locally
make install
```

### 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feat/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feat/amazing-feature`)
5. Open a Pull Request

### 📄 License

This project is licensed under the MIT License.

---

## <a name="简体中文"></a> 🎉 简体中文

### 项目介绍

**BinVault-CLI** 是一款轻量级、零依赖的终端工具，用于智能管理 GitHub Releases 上的 CLI 二进制文件。它能自动检测您的平台、架构和 libc 类型，然后通过一条命令下载并安装最佳匹配的二进制文件。

**灵感来源**：在不同平台手动下载和管理 CLI 工具的痛点，BinVault 将包管理器的便利性带到了 GitHub Releases，且不需要任何外部依赖。

### ✨ 核心特性

- **🧠 智能资源匹配** — 自动评分并为您的平台选择最佳二进制文件（Linux/macOS/Windows × amd64/arm64/386/arm）
- **🔍 自动平台检测** — 自动检测操作系统、架构和 libc 类型（glibc/musl）
- **📦 GitHub Releases 集成** — 一条命令安装任何发布在 GitHub Releases 上的工具
- **🔄 一键更新** — 瞬间将所有已安装工具更新到最新版本
- **🐚 Shell 补全** — 为 bash、zsh 和 fish 生成补全脚本
- **⚡ 零依赖** — 纯 Python 标准库，核心功能无需 pip 安装
- **🛡️ 安全安装** — 更新前自动备份，轻松回滚
- **📊 清单追踪** — 追踪所有已安装工具的版本和元数据

### 🚀 快速开始

#### 环境要求
- Python 3.8+
- 网络连接

#### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/BinVault-CLI.git
cd BinVault-CLI

# 直接运行（无需安装）
python binvault.py --help

# 或通过 pip 安装
pip install -e .
```

#### 使用

```bash
# 从 GitHub Releases 安装工具
binvault install junegunn fzf

# 安装特定版本
binvault install sharkdp bat --tag v0.24.0

# 列出已安装工具
binvault list

# 更新所有工具
binvault update

# 更新特定工具
binvault update fzf

# 显示工具信息
binvault info fzf

# 卸载工具
binvault uninstall fzf

# 生成 Shell 补全
binvault completion bash > ~/.bash_completion.d/binvault
```

### 📖 详细使用指南

#### 安装命令

```bash
binvault install <所有者> <仓库> [选项]
```

选项：
- `--tag <标签>` — 安装特定发布标签（默认：最新版）
- `--asset <名称>` — 指定确切的资源名称
- `--name <名称>` — 自定义工具名称别名

#### 示例

```bash
# 安装 ripgrep
binvault install BurntSushi ripgrep

# 使用自定义名称安装 fd
binvault install sharkdp fd --name fd-find

# 安装特定版本的 bat
binvault install sharkdp bat --tag v0.23.0
```

### 💡 设计理念

**为什么选择 BinVault？**

许多优秀的 CLI 工具通过 GitHub Releases 分发二进制文件，但安装它们需要：
1. 找到正确的发布页面
2. 识别适合您平台的资源
3. 手动下载和解压
4. 移动到 PATH 并赋予执行权限

BinVault 通过智能平台检测和资源评分自动化所有这些步骤。

**技术选型：**
- **仅 Python 标准库** — 最大可移植性，无依赖地狱
- **基于评分的资源匹配** — 平台 + 架构 + libc + 格式加权匹配
- **基于符号链接的安装** — 清洁安装，轻松切换版本

### 📦 打包与部署

```bash
# 运行测试
make test

# 构建分发包
make build

# 本地安装
make install
```

### 🤝 贡献指南

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feat/ amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送到分支 (`git push origin feat/amazing-feature`)
5. 打开 Pull Request

### 📄 开源协议

本项目采用 MIT 协议开源。

---

## <a name="繁體中文"></a> 🎉 繁體中文

### 專案介紹

**BinVault-CLI** 是一款輕量級、零依賴的終端工具，用於智慧管理 GitHub Releases 上的 CLI 二進位檔案。它能自動檢測您的平台、架構和 libc 類型，然後透過一條命令下載並安裝最佳匹配的二進位檔案。

**靈感來源**：在不同平台手動下載和管理 CLI 工具的痛點，BinVault 將套件管理器的便利性帶到了 GitHub Releases，且不需要任何外部依賴。

### ✨ 核心特性

- **🧠 智慧資源匹配** — 自動評分並為您的平台選擇最佳二進位檔案（Linux/macOS/Windows × amd64/arm64/386/arm）
- **🔍 自動平台檢測** — 自動檢測作業系統、架構和 libc 類型（glibc/musl）
- **📦 GitHub Releases 整合** — 一條命令安裝任何發布在 GitHub Releases 上的工具
- **🔄 一鍵更新** — 瞬間將所有已安裝工具更新到最新版本
- **🐚 Shell 補全** — 為 bash、zsh 和 fish 生成補全腳本
- **⚡ 零依賴** — 純 Python 標準庫，核心功能無需 pip 安裝
- **🛡️ 安全安裝** — 更新前自動備份，輕鬆回滾
- **📊 清單追蹤** — 追蹤所有已安裝工具的版本和元資料

### 🚀 快速開始

#### 環境要求
- Python 3.8+
- 網路連線

#### 安裝

```bash
# 克隆倉庫
git clone https://github.com/gitstq/BinVault-CLI.git
cd BinVault-CLI

# 直接執行（無需安裝）
python binvault.py --help

# 或透過 pip 安裝
pip install -e .
```

#### 使用

```bash
# 從 GitHub Releases 安裝工具
binvault install junegunn fzf

# 安裝特定版本
binvault install sharkdp bat --tag v0.24.0

# 列出已安裝工具
binvault list

# 更新所有工具
binvault update

# 更新特定工具
binvault update fzf

# 顯示工具資訊
binvault info fzf

# 解除安裝工具
binvault uninstall fzf

# 生成 Shell 補全
binvault completion bash > ~/.bash_completion.d/binvault
```

### 📖 詳細使用指南

#### 安裝命令

```bash
binvault install <擁有者> <倉庫> [選項]
```

選項：
- `--tag <標籤>` — 安裝特定發布標籤（預設：最新版）
- `--asset <名稱>` — 指定確切的資源名稱
- `--name <名稱>` — 自訂工具名稱別名

#### 範例

```bash
# 安裝 ripgrep
binvault install BurntSushi ripgrep

# 使用自訂名稱安裝 fd
binvault install sharkdp fd --name fd-find

# 安裝特定版本的 bat
binvault install sharkdp bat --tag v0.23.0
```

### 💡 設計理念

**為什麼選擇 BinVault？**

許多優秀的 CLI 工具透過 GitHub Releases 分發二進位檔案，但安裝它們需要：
1. 找到正確的發布頁面
2. 識別適合您平台的資源
3. 手動下載和解壓
4. 移動到 PATH 並賦予執行權限

BinVault 透過智慧平台檢測和資源評分自動化所有這些步驟。

**技術選型：**
- **僅 Python 標準庫** — 最大可移植性，無依賴地獄
- **基於評分的資源匹配** — 平台 + 架構 + libc + 格式加權匹配
- **基於符號連結的安裝** — 清潔安裝，輕鬆切換版本

### 📦 打包與部署

```bash
# 執行測試
make test

# 構建分發包
make build

# 本地安裝
make install
```

### 🤝 貢獻指南

1. Fork 本倉庫
2. 建立功能分支 (`git checkout -b feat/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送到分支 (`git push origin feat/amazing-feature`)
5. 開啟 Pull Request

### 📄 開源協議

本專案採用 MIT 協議開源。

---

<div align="center">

**Made with ❤️ by the BinVault Team**

[⭐ Star us on GitHub](https://github.com/gitstq/BinVault-CLI) | [🐛 Report Issues](https://github.com/gitstq/BinVault-CLI/issues)

</div>
