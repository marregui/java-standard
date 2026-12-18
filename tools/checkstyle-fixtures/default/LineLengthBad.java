package dev.example.fixture;

// G-10.8 with no lineLimit set: every line over 120 characters is reported, whatever it holds.
final class LineLengthBad {
    String text() {
        return "a string literal that fills this statement to one past the default limit, 121 chars, padded to it" + "x";
    }

    // a comment that explains why the code does what it does and runs to one character past the line limit set here: 121
    static String signatureOverTheLineLimitUnwrapped(final String firstParameterName, final String secondParameterName) {
        return firstParameterName + secondParameterName;
    }
}
