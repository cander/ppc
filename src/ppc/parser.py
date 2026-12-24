from ppc.lexer import Lexer
from ppc.display import Display

class Parser:
    def __init__(self, lexer, display):
        self.lexer = lexer
        self.display = display

    # https://homepages.cwi.nl/~steven/pascal/book/pcom.html#p3566
    def block(self):
        pass
        # if sy = labelsy then
        #   begin insymbol; labeldeclaration end;
        # if sy = constsy then
        #   begin insymbol; constdeclaration end;
