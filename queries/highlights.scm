(comment) @comment
[(string) (multiline_string)] @string
(escape) @escape
(format_specifier) @string.special
[(number) (character) (boolean)] @constant.builtin
(variant) @constant.other
(label) @label
(directive) @keyword.directive

["fn" "macro"] @keyword.function
["type" "ability" "impl" "ns" "let" "context" "where" "builtin" "defer"] @keyword
"use" @keyword.import
["if" "else" "require"] @keyword.conditional
["for" "while" "loop" "in"] @keyword.repeat
["return" "break" "continue"] @keyword.return
["is" "and" "or" "not"] @keyword.operator
(operator) @operator
(annotation ["?" "*"] @operator)
(implementation ["?" "*"] @operator)
["(" ")" "[" "]" "{" "}"] @punctuation.bracket
["," ";" ":" "."] @punctuation.delimiter
(interpolation ["$" "${" "}"] @punctuation.special)

; A catch-all identifier capture can hide the styles of names in declarations.
(binding name: (identifier) @variable)
(interpolation (identifier) @variable)
((identifier) @constant.other (#match? @constant.other "^[A-Z][A-Z0-9_]+$"))
(member name: (identifier) @property)
(block (identifier) @property . (annotation))
; K1 infers names in record literals and types from bare fields.
(record_field . (identifier) @property .)
((type_declaration) . (operator) . (block (identifier) @type . ["," "}"]))
; Multiline records can omit commas between assignments.
((record_field (identifier) @property . (operator) @operator)
  (#eq? @operator "="))
(parameters (identifier) @variable.parameter)
(modifiers (identifier) @keyword.modifier)
(modifiers (call function: (identifier) @keyword.modifier))
(function_declaration name: (identifier) @function)
(type_declaration name: (identifier) @type)
(namespace_declaration name: (_) @module)
(namespace_declaration type: (identifier) @type)
(annotation type: (identifier) @type)
(annotation type: (path (identifier) @type .))
(type_parameters (identifier) @type.parameter)
(type_arguments (identifier) @type)
(type_arguments (path (identifier) @type .))
(type_arguments (call function: (identifier) @type !arguments))
(implementation (identifier) @type)
(implementation (path (identifier) @type .))
((operator) @operator . (parentheses (identifier) @type)
  (#eq? @operator "@"))
((identifier) @type . [(record) (zero_initializer)])
((path (identifier) @type .) . [(record) (zero_initializer)])
((identifier) @type.builtin
  (#match? @type.builtin "^(bool|char|byte|string|int|uint|size|ptr|[iu](8|16|32|64)|f(32|64)|list|span|array|buffer|opt|result)$"))

; Only tight slashes form paths. A spaced slash is a division operator.
(path (identifier) @module . (identifier))
(path "/" @punctuation.delimiter)
(call function: (identifier) @function.call (arguments))
(call function: (path (identifier) @function.call .) (arguments))
(method name: (identifier) @function.call)

; These words introduce a type only before a body.
((identifier) @keyword . (block)
  (#match? @keyword "^(either|union|packed)$"))
((call function: (identifier) @keyword) . (block)
  (#eq? @keyword "either"))
