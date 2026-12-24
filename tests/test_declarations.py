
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

class TestDeclarations:
    def test_label_declaration(self):
        parser = newParser("label 1;")
        assert parser.lexer.curr_sy.type == SymType.LABELSY
        assert parser.sy_type() == SymType.LABELSY
        parser.block()

        assert parser.display.has_label(1)

    def test_invalid_single_label_declaration(self):
        parser = newParser("label meow;")
        assert parser.lexer.curr_sy.type == SymType.LABELSY
        assert parser.sy_type() == SymType.LABELSY
        parser.block()

        check_error(15)