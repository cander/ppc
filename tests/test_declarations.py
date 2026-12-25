
from ppc.parser import Parser
from ppc.lexer import Lexer, LexerInput
from ppc.display import Display
import ppc.errors
from test_helpers import check_error, check_no_errors
import io

from ppc.symbol import SymType

def newParser(input: str):
    ppc.errors.reset_error_list()  # reset errors before creating a new lexer
    lexer = Lexer(LexerInput(io.StringIO(input)))
    display = Display()

    return Parser(lexer, display)

class TestLabelDeclarations:
    def test_single_declaration(self):
        parser = newParser("label 1;")
        assert parser.lexer.curr_sy.type == SymType.LABELSY
        assert parser.sy_type() == SymType.LABELSY
        parser.block(set())

        assert parser.display.has_label(1)

    def test_invalid_single_label_declaration(self):
        parser = newParser("label meow;")
        assert parser.lexer.curr_sy.type == SymType.LABELSY
        assert parser.sy_type() == SymType.LABELSY
        parser.block(set())

        check_error(15)

    def test_multiple_declarations(self):
        parser = newParser("label 1, 2;")
        parser.block(set())
        assert parser.display.has_label(1)
        assert parser.display.has_label(2)

    def test_missing_comma(self):
        parser = newParser("label 1 2;")
        parser.block(set())

        check_error(6)
        assert parser.display.has_label(1)
        # should skip to semicolon and swallow it
        assert parser.sy_type() != SymType.INTCONST
        assert parser.sy_type() != SymType.SEMICOLON

    def test_missing_semicolon(self):
        parser = newParser("label 1 meow")
        parser.block(set())
        check_error(14)
        assert parser.display.has_label(1)

