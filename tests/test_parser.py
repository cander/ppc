
from ppc.parser import Parser
from ppc.lexer import Lexer, LexerInput
from ppc.display import Display
import ppc.errors
import io

def newParser(input: str):
    ppc.errors.reset_error_list()  # reset errors before creating a new lexer
    lexer = Lexer(LexerInput(io.StringIO(input)))
    display = Display()

    return Parser(lexer, display)

def test_label_declaration():
    parser = newParser("label 1;")
    assert parser is not None