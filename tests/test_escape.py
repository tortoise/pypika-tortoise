import unittest

from pypika_tortoise.context import DEFAULT_SQL_CONTEXT
from pypika_tortoise.enums import Dialects
from pypika_tortoise.terms import ValueWrapper


class EscapeTests(unittest.TestCase):
    def _ctx(self, dialect):
        return DEFAULT_SQL_CONTEXT.copy(dialect=dialect, secondary_quote_char="'")

    def test_mysql_backslash_escaped(self):
        ctx = self._ctx(Dialects.MYSQL)
        self.assertEqual("'a\\\\b'", ValueWrapper.get_formatted_value("a\\b", ctx))

    def test_mysql_trailing_backslash(self):
        ctx = self._ctx(Dialects.MYSQL)
        # trailing backslash must not escape the closing quote
        self.assertEqual("'trailing\\\\'", ValueWrapper.get_formatted_value("trailing\\", ctx))

    def test_mysql_quote_and_backslash(self):
        ctx = self._ctx(Dialects.MYSQL)
        self.assertEqual("'it''s\\\\'", ValueWrapper.get_formatted_value("it's\\", ctx))

    def test_postgres_backslash_not_escaped(self):
        ctx = self._ctx(Dialects.POSTGRESQL)
        self.assertEqual("'a\\b'", ValueWrapper.get_formatted_value("a\\b", ctx))

    def test_sqlite_backslash_not_escaped(self):
        ctx = self._ctx(Dialects.SQLITE)
        self.assertEqual("'a\\b'", ValueWrapper.get_formatted_value("a\\b", ctx))
