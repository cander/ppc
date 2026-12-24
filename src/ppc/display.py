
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
    # not sure how many more attributes we need in base class
    # There is a next field that points to another Identifier in a linked
    # list. I'll see if I can make do with a list of ids.
    # idtype is a pointer to a structure, which is a variant record that
    # describes the type of the id.
    def __init__(self, name: str, id_class: IdClass):
        self.name = name
        self.id_class = id_class

    def __str__(self):
        return f"Identifier(\"{self.name}\", {self.id_class})"

# The original code uses a variant record based on the id klass. We'll
# create subclasses for this, each with its own specific attributes. The
# id_class (nee klass) is possibly not even needed in Python with separate
# subclasses.
class TypeId(Identifier):
    def __init__(self, name: str):
        super().__init__(name, IdClass.TYPES)

class ConstId(Identifier):
    def __init__(self, name: str):
        super().__init__(name, IdClass.KONST)

class VarId(Identifier):
    def __init__(self, name: str, id_kind: IdKind, vlevel: int):
        super().__init__(name, IdClass.VARS)
        self.id_kind = id_kind
        self.vlevel = vlevel

class FieldId(Identifier):
    def __init__(self, name: str):
        super().__init__(name, IdClass.FIELD)
        self.fldaddr = 0 # TBD

# procedure and function identifiers seem to be structurally
# the same. Maybe just one subclass for them?
class ProcId(Identifier):
    def __init__(self, name: str):
        super().__init__(name, IdClass.PROC)

class FuncId(Identifier):
    def __init__(self, name: str):
        super().__init__(name, IdClass.FUNC)


undef_type = TypeId("       ")
undef_const = ConstId("       ")
undef_var = VarId("       ", IdKind.ACTUAL, 0)
undef_field = FieldId("       ")
undef_proc = ProcId("       ")
undef_func = FuncId("       ")


# Information about a label in a block
# https://homepages.cwi.nl/~steven/pascal/book/pcom.html#p184
class Label:
    def __init__(self, labval: int, labname: int):
        self.labval = labval
        self.labname = labname
        self.defined = False

# The book refers to a block in the symbol tables as a section.
# These are the records in the display, although they aren't named.
# More elements to follow.
# https://homepages.cwi.nl/~steven/pascal/book/pcom.html#p252
class Section:
    def __init__(self):
        self.identifiers = {}
        self.labels = {}

    def contains_id(self, id: str) -> bool:
        return id in self.identifiers

    def insert_id(self, id: Identifier):
        self.identifiers[id.name] = id

    def get_id(self, id: str) -> Identifier:
        return self.identifiers.get(id)

    # try to insert a label.
    # Return false if it already exists
    # https://homepages.cwi.nl/~steven/pascal/book/pcom.html#p1393
    def insert_label(self, labval: int, labname: int) -> bool:
        if labval in self.labels:
            # should this call error directly?
            return False
        else:
            self.labels[labval] = Label(labval, labname)
            return True

    def has_label(self, labval: int):
        return labval in self.labels

# Table of known identifiers, called the display in the code
# https://homepages.cwi.nl/~steven/pascal/book/pcom.html#p250
class Display:
    # The display is a stack of sections, each section is a dictionary of identifiers.
    def __init__(self):
        self.top = 0    # needed? trying not to use it
        self.sections = [ Section() ] # list of Sections

    # Enter an identifier into the current section
    # https://homepages.cwi.nl/~steven/pascal/book/pcom.html#p551
    def enterid(self, id: Identifier):
        top = self.sections[-1]
        if top.contains_id(id.name):
            error(101)  # duplicate identifier
        else:
            top.insert_id(id)

    # Search for an Id in all of the sections of the display.
    # Original implementation uses the global id to hold the name
    # to search for. It uses an output parameter for the result,
    # but we'll just return an object reference.
    # Returns a special undecarled entry if not found.
    # Also, original code leaves disx set - might need to save that on Display
    # https://homepages.cwi.nl/~steven/pascal/book/pcom.html#p588
    def searchid(self, id: str, id_class: set) -> Identifier:
        for section in self.sections[::-1]:
            result = section.get_id(id)
            # check class of id
            if result is not None:
                if result.id_class in id_class:
                    return result
                else:
                    error(103)  # identifier not right class
                    # want to break out of loop, but dont want error(104) below
                    return None # for now

        # No luck 
        error(104)  # identifier not declared
        # Return a special undeclared entry rather than None
        if IdClass.TYPES in id_class:
            return undef_type
        elif IdClass.KONST in id_class:
            return undef_const
        elif IdClass.VARS in id_class:
            return undef_var
        elif IdClass.FIELD in id_class:
            return undef_field
        elif IdClass.PROC in id_class:
            return undef_proc
        elif IdClass.FUNC in id_class:
            return undef_func

    # Search for an identifier in the current section
    # Returns nil if not found
    # The original uses the global id to hold the name to search for
    # https://homepages.cwi.nl/~steven/pascal/book/pcom.html#p575
    def searchsection(self, id: str) -> Identifier:
        return self.sections[-1].get_id(id)

    def insert_label(self, labval: int, labname: int) -> bool:
        return self.sections[-1].insert_label(labval, labname)

    def has_label(self, labval: int):
        return self.sections[-1].has_label(labval)

    # Push a new section onto the display stack. In the original
    # implementation, this is just incrementing the top index.
    def push_section(self):
        self.sections.append(Section())
        self.top += 1

    # Pop the top section off the display stack.
    # In the original, this is decrementing the top index
    def pop_section(self):
        assert len(self.sections) > 1
        self.sections.pop()
        self.top -= 1
