# Диаграмма классов

```mermaid
classDiagram
    class Sea {
        +name
        +depth
        +salinity
        +validate_number(number, field_name)$
        +__str__() str
    }
    class SeaParser {
        +parse(text) Sea
        -_split(text) list
        -_to_number(text) float
        -_validate_parts(parts, names, numbers, identifiers)
    }
    class SeaFileReader {
        +parser
        +read(file_path) tuple
        -_read_lines(lines) tuple
    }
    class SeaConsole {
        +show_menu()
        +read_choice() str
        +read_salinity(prompt) float
        +show_message(message)
        +show_errors(errors)
        +show_table(seas)
        -_print_rows(seas, name_width)
    }
    class SeaApp {
        +reader
        +console
        +run(file_path)
        -_start(file_path)
        -_run_menu(seas)
        -_execute(choice, seas)
        -_show_filtered_seas(seas)
    }
    class SeaError {
        <<exception>>
    }
    class SeaFormatError {
        <<exception>>
    }
    class SeaFileError {
        <<exception>>
    }
    SeaApp o-- SeaFileReader : reader
    SeaApp o-- SeaConsole : console
    SeaFileReader o-- SeaParser : parser
    SeaParser ..> Sea : creates
    SeaConsole ..> Sea : displays
    SeaError <|-- SeaFormatError
    SeaError <|-- SeaFileError
    SeaApp ..> Sea : filters by salinity
```
