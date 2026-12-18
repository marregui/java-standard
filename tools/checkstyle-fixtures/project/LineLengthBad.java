package dev.example.fixture;

// G-10.8 with lineLimit=100: a line of 101 characters is reported, though the default is 120.
final class LineLengthBad {
    String text() {
        return "a string literal that fills this line to one past the limit of 100, padded it" + "x";
    }
}
