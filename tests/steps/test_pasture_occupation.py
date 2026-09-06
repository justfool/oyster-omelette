"""牧場格不能改成田或房間。步驟在 conftest.py。"""

from pytest_bdd import scenarios

scenarios("pasture_occupation.feature")
