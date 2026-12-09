from easytype import autostart


def test_disabled_when_no_file(tmp_path):
    assert autostart.is_enabled(tmp_path / "easytype.desktop") is False


def test_enable_writes_desktop_entry(tmp_path):
    p = tmp_path / "easytype.desktop"
    autostart.set_enabled(True, p)
    assert autostart.is_enabled(p) is True
    assert "easytype-gui" in p.read_text()


def test_disable_removes_file(tmp_path):
    p = tmp_path / "easytype.desktop"
    autostart.set_enabled(True, p)
    autostart.set_enabled(False, p)
    assert autostart.is_enabled(p) is False


def test_disable_when_absent_is_noop(tmp_path):
    autostart.set_enabled(False, tmp_path / "nope.desktop")  # must not raise


def _exec_line(p):
    return next(l for l in p.read_text().splitlines() if l.startswith("Exec="))


def test_enable_writes_absolute_exec_path(tmp_path, monkeypatch):
    # systemd's XDG autostart generator skips entries whose Exec isn't on its
    # own PATH, which lacks ~/.local/bin, so the entry must name the full path.
    monkeypatch.setattr(autostart.shutil, "which",
                        lambda name: f"/home/u/.local/bin/{name}")
    p = tmp_path / "easytype.desktop"
    autostart.set_enabled(True, p)
    assert _exec_line(p) == "Exec=/home/u/.local/bin/easytype-gui"


def test_enable_quotes_exec_path_with_spaces(tmp_path, monkeypatch):
    monkeypatch.setattr(autostart.shutil, "which",
                        lambda name: f"/home/a user/bin/{name}")
    p = tmp_path / "easytype.desktop"
    autostart.set_enabled(True, p)
    assert _exec_line(p) == 'Exec="/home/a user/bin/easytype-gui"'


def test_enable_falls_back_to_bare_name_when_not_found(tmp_path, monkeypatch):
    monkeypatch.setattr(autostart.shutil, "which", lambda name: None)
    p = tmp_path / "easytype.desktop"
    autostart.set_enabled(True, p)
    assert _exec_line(p) == "Exec=easytype-gui"
