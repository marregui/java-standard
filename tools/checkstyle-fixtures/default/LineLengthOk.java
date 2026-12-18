package dev.example.fixture.with.a.name.that.is.wide.enough.to.run.past.the.line.limit.of.one.hundred.and.twenty.characters;

import dev.example.fixture.with.a.name.that.is.wide.enough.to.run.past.the.line.limit.of.one.hundred.and.twenty.characters.Chars;

// G-10.8 with no lineLimit set: package and import lines over it are exempt, and a line of 120 characters passes.
final class LineLengthOk {
    String text() {
        return "a string literal that fills this statement to exactly the default limit of 120 chars, ok" + Chars.class;
    }
}
