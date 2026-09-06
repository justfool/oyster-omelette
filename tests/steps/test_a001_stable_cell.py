"""A001 指定畜舍格必須在放工人前驗證。步驟在 conftest.py。"""

from pytest_bdd import scenarios

scenarios("a001_stable_cell.feature")
