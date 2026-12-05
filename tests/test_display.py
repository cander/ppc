import pytest

from ppc.display import Identifier, IdClass, IdKind, Display

class TestDisplay:
    def test_enterid(self):
        d = Display()
        id1 = Identifier("x", IdClass.VARS, IdKind.ACTUAL, 0)
        d.enterid(id1)

        found = d.searchsection(id1)
        assert found is not None
        assert found.name == "x"
        assert found.id_class == IdClass.VARS
        assert found.id_kind == IdKind.ACTUAL
        assert found.vlevel == 0

    def test_searchsection_not_found(self):
        d = Display()
        id1 = Identifier("x", IdClass.VARS, IdKind.ACTUAL, 0)

        found = d.searchsection(id1)
        assert found is None