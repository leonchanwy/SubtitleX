import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import ai_subtitle_generator as gen


def test_safe_stem_drops_directories():
    assert gen.safe_stem("../../tmp/pwn.mp3") == "pwn"
    assert gen.safe_stem("/etc/passwd") == "passwd"
    assert gen.safe_stem("..\\..\\Windows\\evil.mp4") == "evil"


def test_safe_stem_keeps_normal_names():
    assert gen.safe_stem("EP01 訪問.mp3") == "EP01 訪問"


def test_safe_stem_falls_back_when_empty():
    assert gen.safe_stem("") == "subtitle"
    assert gen.safe_stem(None) == "subtitle"
    assert gen.safe_stem("../") == "subtitle"


def test_gdrive_download_uses_private_temp_dir(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    seen = {}

    def fake_download(url, output, quiet, fuzzy):
        seen["output"] = output
        with open(output, "wb") as f:
            f.write(b"audio-bytes")

    data = gen.download_gdrive_to_memory("https://example.invalid/file", downloader=fake_download)

    assert data.read() == b"audio-bytes"
    # 不再寫進目前工作目錄（多位使用者共用），而且用完就刪掉
    assert not os.path.exists(tmp_path / "gdrive_file")
    assert os.path.dirname(seen["output"]) != str(tmp_path)
    assert not os.path.exists(seen["output"])
