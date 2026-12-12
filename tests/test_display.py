import pytest

from ppc.display import Identifier, IdClass, IdKind, Display
import ppc.errors
from test_helpers import check_error, check_no_errors


def display():
    ppc.errors.reset_error_list()  # reset errors before creating a new lexer
    return Display()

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

    def test_enterid_duplicate(self):
        d = display()
        id1 = Identifier("x", IdClass.VARS, IdKind.ACTUAL, 0)
        d.enterid(id1)
        id2 = Identifier("x", IdClass.VARS, IdKind.ACTUAL, 0)
        d.enterid(id2)

        check_error(101)  # duplicate identifier
        
    def test_searchsection_not_found(self):
        d = Display()
        id1 = Identifier("x", IdClass.VARS, IdKind.ACTUAL, 0)

        found = d.searchsection(id1)
        assert found is None

    def test_searchsection_not_found_on_top(self):
        d = Display()
        id1 = Identifier("x", IdClass.VARS, IdKind.ACTUAL, 0)
        d.enterid(id1)
        d.push_section()

        found = d.searchsection(id1)
        assert found is None

    def test_seachid_simple(self):
        d = Display()
        id1 = Identifier("x", IdClass.VARS, IdKind.ACTUAL, 0)
        d.enterid(id1)

        found = d.searchid(id1)
        assert found is not None
        assert found.name == "x"
        assert found.id_class == IdClass.VARS
        assert found.id_kind == IdKind.ACTUAL
        assert found.vlevel == 0

    def test_searchid_not_found(self):
        d = display()
        id1 = Identifier("x", IdClass.VARS, IdKind.ACTUAL, 0)

        found = d.searchid(id1)
        assert found is None # eventually not None
        check_error(104)  # identifier not declared

    def test_searchid_different_sections(self):
        d = Display()
        id1 = Identifier("x", IdClass.VARS, IdKind.ACTUAL, 0)
        d.enterid(id1)
        d.push_section()
        id2 = Identifier("x", IdClass.KONST, IdKind.ACTUAL, 0)
        d.enterid(id2)

        found = d.searchid(id2)
        assert found is not None
        assert found.name == "x"
        assert found.id_class == IdClass.KONST
        assert found.id_kind == IdKind.ACTUAL
        assert found.vlevel == 0

    def test_enterid_different_sections(self):
        d = display()
        id1 = Identifier("x", IdClass.VARS, IdKind.ACTUAL, 0)
        d.enterid(id1)
        d.push_section()
        id2 = Identifier("x", IdClass.VARS, IdKind.ACTUAL, 0)
        d.enterid(id2)

        check_no_errors()

    def test_pop_last_section(self):
        # don't really need to test this - compiler shound't causee it
        d = Display()

        # try to pop the section
        with pytest.raises(AssertionError):
            d.pop_section()