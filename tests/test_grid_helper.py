"""Test row lookup without starting a browser."""

import unittest
from unittest.mock import Mock

from pyseext.grid_helper import GridHelper


class GridHelperTest(unittest.TestCase):
    def setUp(self):
        self.grid = GridHelper.__new__(GridHelper)
        self.grid._driver = Mock()
        self.grid._cq = Mock()
        self.grid.ensure_javascript_loaded = Mock()

    def test_row_lookups_pass_typed_arguments_to_webdriver(self):
        query = "gridpanel[title='Transfers']"
        for lookup, method in (
            (self.grid.get_row, "getRow"),
            (self.grid.get_row_data, "getRowData"),
        ):
            for criteria in ({"active": True}, {"active": False, "name": "O'Neil"}, 0):
                with self.subTest(method=method, criteria=criteria):
                    execute = self.grid._driver.execute_script
                    execute.reset_mock()
                    self.assertIs(lookup(query, criteria), execute.return_value)
                    execute.assert_called_once_with(
                        f"return globalThis.PySeExt.GridHelper.{method}(arguments[0], arguments[1])",
                        query,
                        criteria,
                    )

    def test_missing_row_can_still_be_polled(self):
        self.grid._driver.execute_script.return_value = None
        for lookup in (self.grid.get_row, self.grid.get_row_data):
            self.assertIsNone(lookup("gridpanel", {"active": False}, False))
            with self.assertRaises(GridHelper.RowNotFoundException):
                lookup("gridpanel", {"active": False})
