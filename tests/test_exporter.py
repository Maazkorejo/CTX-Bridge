from pathlib import Path
from ctx_tool.config import init_ctx_dir
from ctx_tool.exporter import export_context
from ctx_tool.session import log_entry


def test_export_context(tmp_path: Path):
    init_ctx_dir("export-test-proj", "Python", root=tmp_path)
    log_entry("Initial setup finished", root=tmp_path)

    md, out_file, _ = export_context(
        template_name="cursor",
        root_path=tmp_path,
        save_to_file=True,
        copy_to_clipboard=False,
    )

    assert "# 🔄 Context Handoff — export-test-proj" in md
    assert "[CURSOR HANDOFF SESSION]" in md
    assert "Initial setup finished" in md
    assert out_file is not None
    assert out_file.exists()
