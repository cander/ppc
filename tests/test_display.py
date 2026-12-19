import pytest

from ppc.display import ConstId, Identifier, VarId, IdClass, IdKind, Display
import ppc.errors
from test_helpers import check_error, check_no_errors


# Create a Display and put an Identifier in it
def display():
    ppc.errors.reset_error_list()  # reset errors before creating a new lexer
    result =  Display()
    result.enterid(VarId("x", IdKind.ACTUAL, 0))
    return result

class TestDisplay:
    def test_enterid(self):
        d = Display()
        id = VarId("x", IdKind.ACTUAL, 0)
        d.enterid(id)

        found = d.searchsection("x")
        assert found is not None
        assert found.name == "x"
        assert found.id_class == IdClass.VARS
        assert found.id_kind == IdKind.ACTUAL
        assert found.vlevel == 0

    def test_enterid_duplicate(self):
        d = display()
        id2 = VarId("x", IdKind.ACTUAL, 0)
        d.enterid(id2)

        check_error(101)  # duplicate identifier
        
    def test_searchsection_not_found(self):
        d = Display()

        found = d.searchsection("y")
        assert found is None

    def test_searchsection_not_found_on_top(self):
        d = Display()
        d.push_section()

        found = d.searchsection("x")
        assert found is None

    def test_seachid_simple(self):
        d = display()

        found = d.searchid("x", {IdClass.VARS})
        assert found is not None
        assert found.name == "x"
        assert found.id_class == IdClass.VARS
        assert found.id_kind == IdKind.ACTUAL
        assert found.vlevel == 0

    def test_searchid_not_found(self):
        from ppc.display import undef_var
        d = display()

        found = d.searchid("y", {IdClass.VARS})
        assert found is not None
        assert found == undef_var
        check_error(104)  # identifier not declared

    def test_searchid_wrong_class(self):
        d = display()

        found = d.searchid("x", {IdClass.KONST})
        assert found is None # eventually not None
        check_error(103)  # identifier not right class

    def test_searchid_different_sections(self):
        d = Display()
        d.push_section()
        id2 = ConstId("x")
        d.enterid(id2)

        found = d.searchid("x", {IdClass.KONST})
        assert found is not None
        assert found.name == "x"
        assert found.id_class == IdClass.KONST

    def test_enterid_different_sections(self):
        d = display()
        d.push_section()
        id2 = VarId("x", IdKind.ACTUAL, 0)
        d.enterid(id2)

        check_no_errors()

    def test_pop_last_section(self):
        # don't really need to test this - compiler shound't causee it
        d = Display()

        # try to pop the section
        with pytest.raises(AssertionError):
            d.pop_section()

    def test_insert_label_ok(self):
        d = Display()
        result = d.insert_label(1, 100)

        assert result == True
        # peek inside Dispaly and section - gross
        assert 1 in d.sections[-1].labels

    def test_insert_label_duplicate(self):
        d = Display()
        d.insert_label(1, 100)
        result = d.insert_label(1, 100)

        assert result == False
        # peek inside Dispaly and section - gross
        assert len(d.sections[-1].labels) == 1

    def test_insert_label_different_sections(self):
        d = Display()
        d.insert_label(1, 100)
        d.push_section()
        result = d.insert_label(1, 200)

        assert result == True
        # peek inside Dispaly and section - gross
        assert 1 in d.sections[-1].labels
        assert len(d.sections[-1].labels) == 1
