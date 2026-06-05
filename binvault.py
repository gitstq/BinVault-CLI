#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BinVault-CLI - Lightweight Terminal CLI Binary Intelligent Management Engine
轻量级终端CLI二进制文件智能管理引擎

A zero-dependency (core) tool for managing CLI binaries from multiple sources.
"""

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import urllib.error
import zipfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

__version__ = "1.0.0"
__author__ = "BinVault Team"

# ── Configuration ──────────────────────────────────────────────────────────

DEFAULT_CONFIG = """# BinVault Configuration File
# 配置格式: YAML-like, 实际使用JSON解析
{
  \"install_dir\": \"~/.local/bin\",
  \"sources\": {
    \"github\": {
      \"api_url\": \"https://api.github.com/repos/{owner}/{repo}/releases/latest\",
      \"download_url\": \"https://github.com/{owner}/{repo}/releases/download/{tag}/{asset}"
    },
    \"gitlab\": {
      \"api_url\": \"https://gitlab.com/api/v4/projects/{encoded_path}/releases/permalink/latest\",
      \"download_url\": \"https://gitlab.com/{owner}/{repo}/-/releases/{tag}/downloads/{asset}"
    }
  },
  \"tools\": {}
}
"""

# ── Platform Detection ─────────────────────────────────────────────────────

PLATFORM_MAP = {
    "linux": "linux",
    "darwin": "darwin",
    "win32": "windows",
}

ARCH_MAP = {
    "x86_64": "amd64",
    "amd64": "amd64",
    "i386": "386",
    "i686": "386",
    "aarch64": "arm64",
    "arm64": "arm64",
    "armv7l": "arm",
}


def get_platform() -> str:
    """Detect current platform (linux/darwin/windows)."""
    system = sys.platform.lower()
    return PLATFORM_MAP.get(system, system)


def get_arch() -> str:
    """Detect current architecture."""
    machine = platform.machine().lower()
    return ARCH_MAP.get(machine, machine)


def get_libc() -> str:
    """Detect libc type (glibc/musl) on Linux."""
    if sys.platform != "linux":
        return ""
    try:
        result = subprocess.run(
            ["ldd", "--version"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if "musl" in result.stderr.lower() or "musl" in result.stdout.lower():
            return "musl"
        return "glibc"
    except Exception:
        return "glibc"


# ── Asset Matching ─────────────────────────────────────────────────────────

class AssetMatcher:
    """Intelligent asset matching engine for release downloads."""

    def __init__(self, platform: str, arch: str, libc: str = ""):
        self.platform = platform
        self.arch = arch
        self.libc = libc
        self.score_weights = {
            "platform_exact": 100,
            "arch_exact": 80,
            "libc_match": 60,
            "format_preferred": 40,
            "not_source": -200,
        }

    def score_asset(self, asset_name: str) -> int:
        """Score an asset name for relevance to current platform."""
        name_lower = asset_name.lower()
        score = 0

        # Penalize source code archives
        if any(x in name_lower for x in ["source", "src", ".tar.gz", ".zip"]):
            if not any(x in name_lower for x in ["linux", "darwin", "windows", "amd64", "arm64"]):
                score += self.score_weights["not_source"]

        # Platform matching
        platform_aliases = {
            "linux": ["linux", "gnu", "unknown-linux"],
            "darwin": ["darwin", "macos", "osx", "mac"],
            "windows": ["windows", "win", "msys", "mingw"],
        }
        for alias in platform_aliases.get(self.platform, []):
            if alias in name_lower:
                score += self.score_weights["platform_exact"]
                break

        # Architecture matching
        arch_aliases = {
            "amd64": ["amd64", "x86_64", "x64", "64bit", "64-bit"],
            "arm64": ["arm64", "aarch64", "armv8"],
            "386": ["386", "i386", "i686", "x86", "32bit", "32-bit"],
            "arm": ["arm", "armv7"],
        }
        for alias in arch_aliases.get(self.arch, []):
            if alias in name_lower:
                score += self.score_weights["arch_exact"]
                break

        # libc matching (Linux only)
        if self.platform == "linux" and self.libc:
            if self.libc == "musl" and "musl" in name_lower:
                score += self.score_weights["libc_match"]
            elif self.libc == "glibc" and "musl" not in name_lower:
                score += self.score_weights["libc_match"]

        # Format preference
        if self.platform == "windows":
            if name_lower.endswith(".zip") or name_lower.endswith(".exe"):
                score += self.score_weights["format_preferred"]
        else:
            if any(name_lower.endswith(ext) for ext in [".tar.gz", ".tgz", ".tar.xz"]):
                score += self.score_weights["format_preferred"]

        return score

    def find_best_asset(self, assets: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Find the best matching asset from a list."""
        if not assets:
            return None

        scored = []
        for asset in assets:
            name = asset.get("name", "")
            score = self.score_asset(name)
            scored.append((score, asset))

        scored.sort(key=lambda x: x[0], reverse=True)
        best = scored[0]

        if best[0] <= 0:
            return None
        return best[1]


# ── Download & Extract ─────────────────────────────────────────────────────

class Downloader:
    """Handle downloads with progress tracking."""

    def __init__(self, timeout: int = 300):
        self.timeout = timeout
        self.chunk_size = 8192

    def download(self, url: str, dest: Path, headers: Optional[Dict] = None) -> Path:
        """Download a file from URL to destination."""
        req_headers = {
            "User-Agent": f"BinVault-CLI/{__version__}",
        }
        if headers:
            req_headers.update(headers)

        request = urllib.request.Request(url, headers=req_headers)

        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            total_size = int(response.headers.get("Content-Length", 0))
            downloaded = 0

            with open(dest, "wb") as f:
                while True:
                    chunk = response.read(self.chunk_size)
                    if not chunk:
                        break
                    f.write(chunk)
                    downloaded += len(chunk)

                    if total_size > 0:
                        percent = (downloaded / total_size) * 100
                        print(f"\r  📥 Downloading: {percent:.1f}%", end="", flush=True)

        print()  # newline after progress
        return dest

    def verify_checksum(self, file_path: Path, expected: str, algo: str = "sha256") -> bool:
        """Verify file checksum."""
        hash_obj = hashlib.new(algo)
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                hash_obj.update(chunk)
        return hash_obj.hexdigest().lower() == expected.lower()


class Extractor:
    """Extract various archive formats."""

    @staticmethod
    def extract(archive_path: Path, dest_dir: Path) -> List[Path]:
        """Extract archive and return list of extracted file paths."""
        dest_dir.mkdir(parents=True, exist_ok=True)
        extracted = []

        if archive_path.suffix == ".zip" or str(archive_path).endswith(".zip"):
            extracted = Extractor._extract_zip(archive_path, dest_dir)
        elif any(str(archive_path).endswith(ext) for ext in [".tar.gz", ".tgz", ".tar.xz", ".tar.bz2"]):
            extracted = Extractor._extract_tar(archive_path, dest_dir)
        else:
            # Single binary file
            dest_file = dest_dir / archive_path.name
            shutil.copy2(archive_path, dest_file)
            extracted = [dest_file]

        return extracted

    @staticmethod
    def _extract_zip(archive_path: Path, dest_dir: Path) -> List[Path]:
        extracted = []
        with zipfile.ZipFile(archive_path, "r") as zf:
            for member in zf.namelist():
                zf.extract(member, dest_dir)
                member_path = dest_dir / member
                if member_path.is_file():
                    extracted.append(member_path)
        return extracted

    @staticmethod
    def _extract_tar(archive_path: Path, dest_dir: Path) -> List[Path]:
        extracted = []
        mode = "r:gz" if str(archive_path).endswith(".gz") or str(archive_path).endswith(".tgz") else "r"
        if str(archive_path).endswith(".xz"):
            mode = "r:xz"
        elif str(archive_path).endswith(".bz2"):
            mode = "r:bz2"

        with tarfile.open(archive_path, mode) as tf:
            tf.extractall(dest_dir)
            for member in tf.getmembers():
                member_path = dest_dir / member.name
                if member_path.is_file():
                    extracted.append(member_path)
        return extracted


# ── GitHub API ──────────────────────────────────────────────────────────────

class GitHubSource:
    """GitHub Releases source handler."""

    def __init__(self, token: Optional[str] = None):
        self.token = token

    def get_latest_release(self, owner: str, repo: str) -> Dict[str, Any]:
        """Fetch latest release info from GitHub API."""
        url = f"https://api.github.com/repos/{owner}/{repo}/releases/latest"
        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": f"BinVault-CLI/{__version__}",
        }
        if self.token:
            headers["Authorization"] = f"token {self.token}"

        request = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.loads(response.read().decode("utf-8"))
        return data

    def list_releases(self, owner: str, repo: str, per_page: int = 10) -> List[Dict[str, Any]]:
        """List recent releases."""
        url = f"https://api.github.com/repos/{owner}/{repo}/releases?per_page={per_page}"
        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": f"BinVault-CLI/{__version__}",
        }
        if self.token:
            headers["Authorization"] = f"token {self.token}"

        request = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.loads(response.read().decode("utf-8"))
        return data


# ── Tool Manager ────────────────────────────────────────────────────────────

class ToolManager:
    """Main tool management engine."""

    def __init__(self, install_dir: Optional[Path] = None, config_path: Optional[Path] = None):
        self.install_dir = install_dir or Path.home() / ".local" / "bin"
        self.config_path = config_path or Path.home() / ".config" / "binvault" / "config.json"
        self.vault_dir = Path.home() / ".config" / "binvault" / "vault"
        self.manifest_path = self.vault_dir / "manifest.json"

        self.install_dir.mkdir(parents=True, exist_ok=True)
        self.vault_dir.mkdir(parents=True, exist_ok=True)

        self.downloader = Downloader()
        self.extractor = Extractor()
        self.github = GitHubSource()

        self.manifest = self._load_manifest()

    def _load_manifest(self) -> Dict[str, Any]:
        """Load installed tools manifest."""
        if self.manifest_path.exists():
            with open(self.manifest_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"tools": {}, "version": "1.0"}

    def _save_manifest(self):
        """Save tools manifest."""
        with open(self.manifest_path, "w", encoding="utf-8") as f:
            json.dump(self.manifest, f, indent=2, ensure_ascii=False)

    def install_from_github(self, owner: str, repo: str, tag: Optional[str] = None,
                           asset_name: Optional[str] = None, tool_name: Optional[str] = None) -> bool:
        """Install a tool from GitHub Releases."""
        tool_name = tool_name or repo.lower()

        print(f"🔍 Fetching release info for {owner}/{repo}...")

        try:
            if tag and tag != "latest":
                # Fetch specific release
                releases = self.github.list_releases(owner, repo, per_page=30)
                release = next((r for r in releases if r["tag_name"] == tag), None)
                if not release:
                    print(f"❌ Release {tag} not found")
                    return False
            else:
                release = self.github.get_latest_release(owner, repo)
        except urllib.error.HTTPError as e:
            print(f"❌ GitHub API error: {e.code} - {e.reason}")
            return False
        except Exception as e:
            print(f"❌ Failed to fetch release: {e}")
            return False

        tag_name = release["tag_name"]
        assets = release.get("assets", [])

        if not assets:
            print("❌ No assets found in release")
            return False

        # Select asset
        if asset_name:
            asset = next((a for a in assets if a["name"] == asset_name), None)
            if not asset:
                print(f"❌ Asset '{asset_name}' not found")
                return False
        else:
            matcher = AssetMatcher(get_platform(), get_arch(), get_libc())
            asset = matcher.find_best_asset(assets)
            if not asset:
                print("❌ No matching asset found for current platform")
                print("   Available assets:")
                for a in assets:
                    print(f"     - {a['name']}")
                return False

        asset_name = asset["name"]
        download_url = asset["browser_download_url"]

        print(f"📦 Selected asset: {asset_name}")
        print(f"🏷️  Version: {tag_name}")

        # Download
        tool_vault = self.vault_dir / tool_name / tag_name
        tool_vault.mkdir(parents=True, exist_ok=True)

        archive_path = tool_vault / asset_name

        try:
            self.downloader.download(download_url, archive_path)
        except Exception as e:
            print(f"❌ Download failed: {e}")
            return False

        # Extract
        extract_dir = tool_vault / "extracted"
        if extract_dir.exists():
            shutil.rmtree(extract_dir)

        print(f"📂 Extracting...")
        extracted_files = self.extractor.extract(archive_path, extract_dir)

        # Find executable
        executable = self._find_executable(extracted_files, tool_name)
        if not executable:
            print("❌ No executable found in archive")
            return False

        # Install
        dest_path = self.install_dir / tool_name
        if sys.platform != "win32":
            # Make executable
            os.chmod(executable, 0o755)

        if dest_path.exists() or dest_path.is_symlink():
            # Backup existing
            backup_path = self.vault_dir / tool_name / "backup" / f"{tool_name}.old"
            backup_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dest_path, backup_path)

        if sys.platform == "win32":
            shutil.copy2(executable, dest_path)
        else:
            if dest_path.exists():
                dest_path.unlink()
            os.symlink(executable, dest_path)

        # Update manifest
        self.manifest["tools"][tool_name] = {
            "name": tool_name,
            "source": "github",
            "owner": owner,
            "repo": repo,
            "version": tag_name,
            "asset": asset_name,
            "installed_at": subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"]).decode().strip(),
            "path": str(dest_path),
            "vault_path": str(tool_vault),
        }
        self._save_manifest()

        print(f"✅ Installed {tool_name}@{tag_name} -> {dest_path}")
        return True

    def _find_executable(self, files: List[Path], tool_name: str) -> Optional[Path]:
        """Find the main executable from extracted files."""
        if not files:
            return None

        # Direct match
        for f in files:
            if f.name.lower() == tool_name.lower():
                return f
            if sys.platform == "win32" and f.name.lower() == f"{tool_name.lower()}.exe":
                return f

        # Look for executables
        executables = []
        for f in files:
            if f.is_file():
                if sys.platform == "win32":
                    if f.suffix.lower() in [".exe", ".bat", ".cmd"]:
                        executables.append(f)
                else:
                    # Check if file has executable bit
                    try:
                        mode = f.stat().st_mode
                        if mode & 0o111:
                            executables.append(f)
                    except Exception:
                        pass

        if executables:
            # Prefer shorter names, avoid common non-executable files
            ignore_names = ["readme", "license", "copying", "notice", "changelog"]
            filtered = [e for e in executables if e.stem.lower() not in ignore_names]
            if filtered:
                return filtered[0]
            return executables[0]

        # Fallback: return first file
        return files[0] if files else None

    def list_installed(self) -> List[Dict[str, Any]]:
        """List all installed tools."""
        return list(self.manifest.get("tools", {}).values())

    def uninstall(self, tool_name: str) -> bool:
        """Uninstall a tool."""
        if tool_name not in self.manifest["tools"]:
            print(f"❌ Tool '{tool_name}' is not installed")
            return False

        tool_info = self.manifest["tools"][tool_name]
        dest_path = Path(tool_info["path"])

        if dest_path.exists():
            dest_path.unlink()

        # Clean vault
        vault_path = Path(tool_info["vault_path"])
        if vault_path.exists():
            shutil.rmtree(vault_path.parent)

        del self.manifest["tools"][tool_name]
        self._save_manifest()

        print(f"✅ Uninstalled {tool_name}")
        return True

    def update(self, tool_name: Optional[str] = None) -> bool:
        """Update installed tool(s) to latest version."""
        tools = self.manifest.get("tools", {})

        if tool_name:
            if tool_name not in tools:
                print(f"❌ Tool '{tool_name}' is not installed")
                return False
            to_update = {tool_name: tools[tool_name]}
        else:
            to_update = tools

        if not to_update:
            print("ℹ️  No tools installed")
            return True

        success_count = 0
        for name, info in to_update.items():
            if info.get("source") != "github":
                print(f"⏭️  Skipping {name} (non-GitHub source)")
                continue

            print(f"\n🔄 Updating {name}...")
            if self.install_from_github(
                info["owner"],
                info["repo"],
                tool_name=name,
            ):
                success_count += 1

        print(f"\n📊 Updated {success_count}/{len(to_update)} tools")
        return success_count > 0

    def show_info(self, tool_name: str) -> bool:
        """Show detailed info about an installed tool."""
        if tool_name not in self.manifest["tools"]:
            print(f"❌ Tool '{tool_name}' is not installed")
            return False

        info = self.manifest["tools"][tool_name]
        print(f"\n📋 Tool: {info['name']}")
        print(f"   Source: {info['source']}")
        print(f"   Repository: {info['owner']}/{info['repo']}")
        print(f"   Version: {info['version']}")
        print(f"   Asset: {info['asset']}")
        print(f"   Installed: {info['installed_at']}")
        print(f"   Path: {info['path']}")
        print(f"   Vault: {info['vault_path']}")
        return True


# ── Shell Integration ────────────────────────────────────────────────────────

class ShellIntegration:
    """Generate shell integration scripts."""

    @staticmethod
    def generate_completion(shell: str) -> str:
        """Generate shell completion script."""
        if shell == "bash":
            return '''_binvault_completion() {
    local cur prev opts
    COMPREPLY=()
    cur="${COMP_WORDS[COMP_CWORD]}"
    prev="${COMP_WORDS[COMP_CWORD-1]}"
    opts="install uninstall update list info completion --help --version"

    case "${prev}" in
        install|uninstall|update|info)
            ;;
        *)
            COMPREPLY=( $(compgen -W "${opts}" -- ${cur}) )
            ;;
    esac
}
complete -F _binvault_completion binvault
'''
        elif shell == "zsh":
            return '''#compdef binvault

_binvault() {
    local curcontext="$curcontext" state line
    typeset -A opt_args

    _arguments -C \\
        '(-h --help)'{-h,--help}'[Show help]' \\
        '(-v --version)'{-v,--version}'[Show version]' \\
        '1: :->command' \\
        '*: :->args'

    case "$state" in
        command)
            _values "command" \\
                "install[Install tool from GitHub]" \\
                "uninstall[Uninstall tool]" \\
                "update[Update tool(s)]" \\
                "list[List installed tools]" \\
                "info[Show tool info]" \\
                "completion[Generate shell completion]"
            ;;
    esac
}

compdef _binvault binvault
'''
        elif shell == "fish":
            return '''complete -c binvault -f
complete -c binvault -n "__fish_use_subcommand" -a "install" -d "Install tool from GitHub"
complete -c binvault -n "__fish_use_subcommand" -a "uninstall" -d "Uninstall tool"
complete -c binvault -n "__fish_use_subcommand" -a "update" -d "Update tool(s)"
complete -c binvault -n "__fish_use_subcommand" -a "list" -d "List installed tools"
complete -c binvault -n "__fish_use_subcommand" -a "info" -d "Show tool info"
complete -c binvault -n "__fish_use_subcommand" -a "completion" -d "Generate shell completion"
'''
        return ""

    @staticmethod
    def setup_path(install_dir: Path, shell: str) -> str:
        """Generate PATH export for shell rc file."""
        path_line = f'export PATH="{install_dir}:$PATH"'
        if shell == "fish":
            path_line = f'set -x PATH {install_dir} $PATH'
        return path_line


# ── CLI Interface ────────────────────────────────────────────────────────────

def create_parser() -> argparse.ArgumentParser:
    """Create argument parser."""
    parser = argparse.ArgumentParser(
        prog="binvault",
        description="🗄️  BinVault-CLI - Lightweight Terminal CLI Binary Intelligent Management Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  binvault install junegunn fzf              Install fzf from GitHub
  binvault install sharkdp bat --tag v0.24.0 Install specific version
  binvault list                              List installed tools
  binvault update                            Update all tools
  binvault uninstall fzf                     Remove fzf
  binvault completion bash                   Generate bash completion
        """,
    )

    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"BinVault-CLI {__version__}",
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # install
    install_parser = subparsers.add_parser("install", help="Install tool from GitHub Releases")
    install_parser.add_argument("owner", help="GitHub repository owner")
    install_parser.add_argument("repo", help="GitHub repository name")
    install_parser.add_argument("--tag", help="Specific release tag (default: latest)")
    install_parser.add_argument("--asset", help="Specific asset name")
    install_parser.add_argument("--name", help="Custom tool name")

    # uninstall
    uninstall_parser = subparsers.add_parser("uninstall", help="Uninstall a tool")
    uninstall_parser.add_argument("tool_name", help="Name of the tool to uninstall")

    # update
    update_parser = subparsers.add_parser("update", help="Update installed tool(s)")
    update_parser.add_argument("tool_name", nargs="?", help="Specific tool to update (default: all)")

    # list
    subparsers.add_parser("list", help="List installed tools")

    # info
    info_parser = subparsers.add_parser("info", help="Show tool information")
    info_parser.add_argument("tool_name", help="Name of the tool")

    # completion
    completion_parser = subparsers.add_parser("completion", help="Generate shell completion script")
    completion_parser.add_argument("shell", choices=["bash", "zsh", "fish"], help="Shell type")

    return parser


def main():
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    # Initialize manager
    manager = ToolManager()

    if args.command == "install":
        success = manager.install_from_github(
            owner=args.owner,
            repo=args.repo,
            tag=args.tag,
            asset_name=args.asset,
            tool_name=args.name,
        )
        sys.exit(0 if success else 1)

    elif args.command == "uninstall":
        success = manager.uninstall(args.tool_name)
        sys.exit(0 if success else 1)

    elif args.command == "update":
        success = manager.update(args.tool_name)
        sys.exit(0 if success else 1)

    elif args.command == "list":
        tools = manager.list_installed()
        if not tools:
            print("ℹ️  No tools installed")
        else:
            print(f"\n📦 Installed Tools ({len(tools)}):\n")
            print(f"{'Name':<20} {'Version':<15} {'Source':<20} {'Installed':<20}")
            print("-" * 80)
            for tool in tools:
                source = f"{tool['owner']}/{tool['repo']}" if "owner" in tool else tool.get("source", "unknown")
                print(f"{tool['name']:<20} {tool['version']:<15} {source:<20} {tool['installed_at']:<20}")
        sys.exit(0)

    elif args.command == "info":
        success = manager.show_info(args.tool_name)
        sys.exit(0 if success else 1)

    elif args.command == "completion":
        script = ShellIntegration.generate_completion(args.shell)
        print(script)
        sys.exit(0)

    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
