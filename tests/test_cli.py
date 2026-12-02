import json

from uptime_checker.cli import main


def test_all_up_exits_0(web_server, capsys):
    assert main([f"{web_server}/ok"]) == 0
    assert "UP" in capsys.readouterr().out


def test_something_down_exits_1(web_server, closed_port):
    assert main([f"{web_server}/ok", f"tcp:127.0.0.1:{closed_port}", "-t", "2"]) == 1


def test_json_output(web_server, capsys):
    main(["--json", f"{web_server}/ok"])
    data = json.loads(capsys.readouterr().out)
    assert data[0]["ok"] is True


def test_no_targets_exits_2():
    assert main([]) == 2


def test_bad_target_exits_2():
    assert main(["nonsense"]) == 2


def test_targets_file(tmp_path, web_server):
    targets = tmp_path / "targets.txt"
    targets.write_text(f"# comment\n\n{web_server}/ok\n")
    assert main(["-f", str(targets)]) == 0


def test_missing_file_exits_2(tmp_path):
    assert main(["-f", str(tmp_path / "nope.txt")]) == 2
