"""烤盤等同模式可跳過。步驟在 conftest.py。"""

from pytest_bdd import scenarios

scenarios("optional_skip_more.feature")
