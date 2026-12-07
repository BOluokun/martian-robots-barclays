from martian_robots.__main__ import main


def test_main_exits_successfully():
    assert main([]) == 0
