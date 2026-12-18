package dev.example.fixture;

import java.util.List;

/// G-10.11: a type named only in a Markdown doc comment is linked by its full name,
/// [java.util.Map], and not imported.
final class UnusedImportsMarkdownOk {
    private final List<String> names = List.of();

    List<String> names() {
        return names;
    }
}
