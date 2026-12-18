package dev.example.fixture;

import java.util.List;
import java.util.Map;

/// G-10.11: a type imported and named only in a Markdown doc comment, [Map], is reported:
/// Checkstyle reads links in `/** */` comments only.
final class UnusedImportsMarkdownBad {
    private final List<String> names = List.of();

    List<String> names() {
        return names;
    }
}
