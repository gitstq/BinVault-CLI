#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BinVault-CLI Test Suite
"""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

# Add parent to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from binvault import (
    AssetMatcher,
    Downloader,
    Extractor,
    GitHubSource,
    ShellIntegration,
    ToolManager,
    get_arch,
    get_libc,
    get_platform,
)


class TestPlatformDetection(unittest.TestCase):
    """Test platform detection functions."""

    def test_get_platform_returns_string(self):
        """Platform detection returns a string."""
        platform = get_platform()
        self.assertIsInstance(platform, str)
        self.assertIn(platform, ["linux", "darwin", "windows"])

    def test_get_arch_returns_string(self):
        """Architecture detection returns a string."""
        arch = get_arch()
        self.assertIsInstance(arch, str)
        self.assertIn(arch, ["amd64", "arm64", "386", "arm"])

    def test_get_libc_returns_string(self):
        """libc detection returns a string."""
        libc = get_libc()
        self.assertIsInstance(libc, str)


class TestAssetMatcher(unittest.TestCase):
    """Test asset matching engine."""

    def test_linux_amd64_scoring(self):
        """Test Linux amd64 asset scoring."""
        matcher = AssetMatcher("linux", "amd64", "glibc")

        # Should score high for matching asset
        score = matcher.score_asset("tool-linux-amd64.tar.gz")
        self.assertGreater(score, 0)

        # Should penalize source archives
        source_score = matcher.score_asset("tool-1.0.0.tar.gz")
        self.assertLess(source_score, 0)

    def test_find_best_asset(self):
        """Test finding best matching asset."""
        matcher = AssetMatcher("linux", "amd64", "glibc")
        assets = [
            {"name": "tool-linux-amd64.tar.gz"},
            {"name": "tool-darwin-arm64.tar.gz"},
            {"name": "tool-source.tar.gz"},
        ]

        best = matcher.find_best_asset(assets)
        self.assertIsNotNone(best)
        self.assertEqual(best["name"], "tool-linux-amd64.tar.gz")

    def test_no_matching_asset(self):
        """Test when no asset matches."""
        matcher = AssetMatcher("linux", "amd64")
        assets = [
            {"name": "tool-darwin-arm64.tar.gz"},
        ]

        best = matcher.find_best_asset(assets)
        # Should still return something since platform check is not strict
        self.assertIsNotNone(best)


class TestExtractor(unittest.TestCase):
    """Test archive extraction."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.extract_dir = Path(self.temp_dir) / "extracted"

    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_extract_single_file(self):
        """Test extracting a single binary file."""
        # Create a test file
        test_file = Path(self.temp_dir) / "testbin"
        test_file.write_text("#!/bin/bash\necho hello")
        test_file.chmod(0o755)

        extracted = Extractor.extract(test_file, self.extract_dir)
        self.assertEqual(len(extracted), 1)
        self.assertTrue(extracted[0].exists())

    def test_extract_zip(self):
        """Test extracting ZIP archive."""
        import zipfile

        zip_path = Path(self.temp_dir) / "test.zip"
        with zipfile.ZipFile(zip_path, "w") as zf:
            zf.writestr("testbin", "#!/bin/bash\necho hello")

        extracted = Extractor.extract(zip_path, self.extract_dir)
        self.assertGreater(len(extracted), 0)

    def test_extract_tar_gz(self):
        """Test extracting tar.gz archive."""
        import tarfile

        tar_path = Path(self.temp_dir) / "test.tar.gz"
        with tarfile.open(tar_path, "w:gz") as tf:
            import io
            data = b"#!/bin/bash\necho hello"
            info = tarfile.TarInfo(name="testbin")
            info.size = len(data)
            tf.addfile(info, io.BytesIO(data))

        extracted = Extractor.extract(tar_path, self.extract_dir)
        self.assertGreater(len(extracted), 0)


class TestShellIntegration(unittest.TestCase):
    """Test shell integration generation."""

    def test_bash_completion(self):
        """Test bash completion script generation."""
        script = ShellIntegration.generate_completion("bash")
        self.assertIn("binvault", script)
        self.assertIn("completion", script)

    def test_zsh_completion(self):
        """Test zsh completion script generation."""
        script = ShellIntegration.generate_completion("zsh")
        self.assertIn("binvault", script)
        self.assertIn("compdef", script)

    def test_fish_completion(self):
        """Test fish completion script generation."""
        script = ShellIntegration.generate_completion("fish")
        self.assertIn("binvault", script)
        self.assertIn("complete", script)

    def test_path_setup(self):
        """Test PATH export generation."""
        path = ShellIntegration.setup_path(Path("/home/user/.local/bin"), "bash")
        self.assertIn("/home/user/.local/bin", path)
        self.assertIn("PATH", path)


class TestToolManager(unittest.TestCase):
    """Test tool manager functionality."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.install_dir = Path(self.temp_dir) / "bin"
        self.config_dir = Path(self.temp_dir) / "config"
        self.manager = ToolManager(
            install_dir=self.install_dir,
            config_path=self.config_dir / "config.json",
        )

    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_initialization(self):
        """Test manager initialization."""
        self.assertTrue(self.install_dir.exists())
        self.assertTrue(self.manager.vault_dir.exists())

    def test_manifest_load_save(self):
        """Test manifest persistence."""
        self.manager.manifest["tools"]["test"] = {"name": "test", "version": "1.0.0"}
        self.manager._save_manifest()

        # Create new manager to test loading
        manager2 = ToolManager(
            install_dir=self.install_dir,
            config_path=self.config_dir / "config.json",
        )
        self.assertIn("test", manager2.manifest["tools"])

    def test_list_installed_empty(self):
        """Test listing with no tools."""
        # Ensure manifest is empty
        self.manager.manifest["tools"] = {}
        self.manager._save_manifest()
        tools = self.manager.list_installed()
        self.assertEqual(len(tools), 0)

    def test_uninstall_nonexistent(self):
        """Test uninstalling non-existent tool."""
        result = self.manager.uninstall("nonexistent")
        self.assertFalse(result)


class TestGitHubSource(unittest.TestCase):
    """Test GitHub API integration."""

    @patch("urllib.request.urlopen")
    def test_get_latest_release(self, mock_urlopen):
        """Test fetching latest release."""
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({
            "tag_name": "v1.0.0",
            "assets": [{"name": "test-linux-amd64.tar.gz", "browser_download_url": "https://example.com/test.tar.gz"}]
        }).encode()
        mock_urlopen.return_value.__enter__.return_value = mock_response

        gh = GitHubSource()
        release = gh.get_latest_release("test", "repo")
        self.assertEqual(release["tag_name"], "v1.0.0")


if __name__ == "__main__":
    unittest.main(verbosity=2)
