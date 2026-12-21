// K1 editing grammar. Track declaration heads and balanced expressions without
// imposing statement boundaries on unfinished code or macro arguments.
const name = /[A-Za-z_][A-Za-z0-9_-]*/;

module.exports = grammar({
  name: 'k1',
  extras: $ => [/\s/, $.comment],
  word: $ => $.identifier,

  // Wait for a complete declaration before preferring it over an expression.
  // For example, a bare fn can introduce a lambda or a function type.
  conflicts: $ => [
    [$._part, $.function_declaration],
    [$._part, $.type_declaration],
    [$._part, $.implementation],
    [$._part, $.annotation],
    [$._reference, $.path],
    [$.path],
  ],

  rules: {
    source_file: $ => repeat($._item),
    _item: $ => choice(',', $._part),
    _part: $ => choice(
      $.function_declaration, $.type_declaration, $.namespace_declaration, $.implementation,
      $.binding, $.annotation, $.call, $.member, $._reference,
      $.block, $.record, $.zero_initializer, $.parentheses, $.brackets,
      $.string, $.multiline_string, $.character, $.number, $.boolean,
      $.directive, $.variant, $.label, $.operator,
      // A tight slash without a following name can still be a macro token
      // (as in <br/>). Prefer a complete path whenever the next name fits.
      prec.dynamic(-1, alias(token.immediate('/'), $.operator)),
      'fn', 'macro', 'type', 'impl', 'use', 'where', 'context', 'builtin', 'for', 'in',
      'if', 'else', 'while', 'loop', 'return', 'break', 'continue',
      'defer', 'require', 'is', 'and', 'or', 'not',
      ';', ':', '.',
    ),

    function_declaration: $ => prec.dynamic(1, seq(
      choice('fn', 'macro'), optional(alias($.parentheses, $.modifiers)),
      field('name', $.identifier), optional($.type_parameters), $.parameters,
    )),
    type_declaration: $ => prec.dynamic(1, seq(
      choice('type', 'ability'), optional($.modifiers), field('name', $.identifier),
      optional($.type_parameters),
    )),
    implementation: $ => prec.dynamic(1, seq(
      'impl', optional($.type_parameters), field('ability', $._reference),
      optional($.type_arguments), 'for', repeat(choice('?', '*')),
      field('type', $._reference), optional($.type_arguments),
    )),
    namespace_declaration: $ => seq(
      'ns', optional($.modifiers), choice(
        seq('for', field('type', $.identifier)),
        field('name', $._reference),
      ),
    ),
    binding: $ => seq('let', optional($.modifiers), field('name', $.identifier)),
    modifiers: $ => seq(token.immediate('('), repeat($._item), ')'),
    parameters: $ => seq('(', repeat($._item), ')'),
    annotation: $ => prec.dynamic(1, seq(
      ':', repeat(choice('?', '*')), field('type', $._reference),
      optional($.type_arguments),
    )),

    // K1 distinguishes f(x) from f (x), and a/b from a / b.
    call: $ => prec.right(1, seq(
      field('function', choice($._reference, alias($.member, $.method))),
      choice(
        field('arguments', $.arguments),
        seq($.type_arguments, optional(field('arguments', $.arguments))),
      ),
    )),
    member: $ => prec(1, seq('.', field('name', alias(token.immediate(name), $.identifier)))),
    _reference: $ => choice($.identifier, $.path),
    path: $ => seq(
      $.identifier, repeat1(seq(token.immediate('/'), alias(token.immediate(name), $.identifier))),
    ),
    type_parameters: $ => seq(token.immediate('['), repeat($._item), ']'),
    type_arguments: $ => seq(token.immediate('['), repeat($._item), ']'),
    arguments: $ => seq(token.immediate('('), repeat($._item), ')'),
    zero_initializer: $ => prec(1, seq('.', alias(token.immediate('0'), $.number))),
    record: $ => prec(1, seq(
      '.', token.immediate('{'), optional($.record_field),
      repeat(seq(',', optional($.record_field))), '}',
    )),
    record_field: $ => repeat1($._part),
    block: $ => seq('{', repeat($._item), '}'),
    parentheses: $ => seq('(', repeat($._item), ')'),
    brackets: $ => seq('[', repeat($._item), ']'),

    comment: _ => token(seq('//', /[^\r\n]*/)),
    identifier: _ => name,
    boolean: _ => choice('true', 'false'),
    directive: _ => token(seq('#', name)),
    variant: _ => token(seq(':', name)),
    label: _ => token(seq('@', name)),
    number: _ => /[0-9][0-9A-Za-z_]*(\.[0-9][0-9A-Za-z_]*)?/,
    operator: _ => choice(
      '->', '==', '!=', '<=', '>=', '<<', '>>', '||', '&&',
      '+', '-', '*', '/', '%', '=', '<', '>', '!', '?', '|', '&', '^', '\\', '$', '@', '#', "'",
    ),

    // A lone apostrophe can also appear in a macro's input.
    character: _ => token(seq("'", choice(/\\./, /[^'\\\r\n]/), "'")),
    string: $ => seq('"', repeat(choice(
      alias(token.immediate(prec(1, /[^"$\\\r\n]+/)), $.string_content),
      $.escape, $.interpolation, '$', token.immediate('\\'),
    )), '"'),
    multiline_string: $ => seq('`', repeat(choice(
      alias(token.immediate(prec(1, /[^`$\\]+/)), $.string_content),
      $.escape, $.interpolation, '$', token.immediate('\\'),
    )), '`'),
    escape: _ => token.immediate(/\\[n0tr\\$"`]/),
    // Give the bare name priority over more string content. A final hyphen
    // stays in the string, as in "$year-$month".
    interpolation: $ => choice(
      seq('$', alias(token.immediate(prec(2, /[A-Za-z_]([-A-Za-z0-9_]*[A-Za-z0-9_])?/)), $.identifier)),
      seq('${', repeat($._item), optional($.format_specifier), '}'),
    ),
    // A format spec can start with a non-ASCII fill character, e.g. ${s:·>8}.
    format_specifier: _ => token(seq(
      ':', choice(
        seq(choice(/[^\r\n}]?[<>^][0-9]*,?/, /[0-9]+,?/, ','), optional(/\.[0-9]+/)),
        /\.[0-9]+/,
      ),
    )),
  },
});
