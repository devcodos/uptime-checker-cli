import pytest

from uptime_checker.checks import check_http, check_tcp, run_target


def test_tcp_open(web_server):
    port = int(web_server.rsplit(":", 1)[1])
    assert check_tcp("127.0.0.1", port, timeout=2).ok


def test_tcp_closed(closed_port):
    result = check_tcp("127.0.0.1", closed_port, timeout=2)
    assert not result.ok


def test_http_200(web_server):
    result = check_http(f"{web_server}/ok", timeout=2)
    assert result.ok
    assert result.detail == "HTTP 200"


def test_http_404_is_down(web_server):
    result = check_http(f"{web_server}/missing", timeout=2)
    assert not result.ok
    assert result.detail == "HTTP 404"


def test_http_refused_is_down(closed_port):
    assert not check_http(f"http://127.0.0.1:{closed_port}/", timeout=2).ok


@pytest.mark.parametrize(
    "bad",
    [
        "hello",
        "ftp://example.com",
        "tcp:host",
        "tcp::80",
        "tcp:host:0",
        "tcp:host:99999",
        "tcp:host:abc",
    ],
)
def test_run_target_rejects_bad_input(bad):
    with pytest.raises(ValueError):
        run_target(bad, timeout=1)
