
from ppc.errors import error
from enum import Enum, auto

class IdClass(Enum):
    TYPES = auto()
    KONST = auto()
    VARS = auto()
    FIELD = auto()
    PROC = auto()
    FUNC = auto()

class IdKind(Enum):
    ACTUAL = auto()
    FORMAL = auto()


# maybe Identifier should be declared somewhere else
# might want to have subclasses for different kinds of identifiers
class Identifier:
    # not sure how many more attributes we need
    # I see next and vlevel, but might not need next - maybe just local to
    # where ids are created b/c type is found later in declaration.
    # the level might just be the depths of the display, so it
    # might not need to be stored in the identifier itself.
    # Or, it's needed for code gen to find a variable 
    def __init__(self, name: str, id_class: IdClass, id_kind: IdKind,
                 vlevel: int):
        self.name = name
        self.id_class = id_class
        self.id_kind = id_kind
        self.vlevel = vlevel

# Table of known identifiers, called the display in the code
class Display:
    # The display is a stack of sections, each section is a dictionary of identifiers.
    def __init__(self):
        self.top = 0    # needed?
        self.sections = [ {}] # each section is a dict

    # Enter an identifier into the current section
    # https://homepages.cwi.nl/~steven/pascal/book/pcom.html#p551
    def enterid(self, id: Identifier):
        if id.name in self.sections[self.top]:
            error(101)  # duplicate identifier
        else:
            self.sections[self.top][id.name] = id

    # Search for an Id in all of the sections of the display.
    # Returns a special undecarled entry if not found.
    # https://homepages.cwi.nl/~steven/pascal/book/pcom.html#p588
    def searchid(self, id: Identifier) -> Identifier:
        for section in self.sections[::-1]:
            result = section.get(id.name)
            if result is not None:
                return result

        # No luck - return a special undeclared entry
        error(104)  # identifier not declared
        return None  # eventually return a special undeclared entry

    # Search for an identifier in the current section
    # Returns nil if not found
    # https://homepages.cwi.nl/~steven/pascal/book/pcom.html#p575
    def searchsection(self, id: Identifier) -> Identifier:
        return self.sections[self.top].get(id.name)

    # gonna want push and pop sections

    def push_section(self):
        self.sections.append({})
        self.top += 1

    def pop_section(self):
        assert len(self.sections) > 1
        self.sections.pop()
        self.top -= 1
