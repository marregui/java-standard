package dev.example.fixture.with.a.name.that.is.wide.enough.to.run.past.a.line.limit.of.one.hundred.chars;

import dev.example.fixture.with.a.name.that.is.wide.enough.to.run.past.a.line.limit.of.one.hundred.chars.Chars;

// G-10.8 with lineLimit=100: package and import lines over it are exempt; a line of 100 passes.
final class LineLengthOk {
    String text() {
        return "a string literal that fills this line to the limit of 100, ok, exact" + Chars.class;
    }
}
