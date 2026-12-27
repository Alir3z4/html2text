import pytest

from html2text import HTML2Text


def test_mathml_is_opt_in():
    converter = HTML2Text(bodywidth=0)
    source = (
        '<math><mi>x</mi><annotation encoding="application/x-tex">x</annotation></math>'
    )
    assert converter.handle(source) == "xx\n"


@pytest.mark.parametrize(
    "markup, expected",
    [
        (
            '<math display="block" alttext="fallback">'
            '<annotation encoding="application/x-tex"> </annotation>'
            '<annotation encoding="Application/X-TeX"> x_1 &lt; y^2 </annotation>'
            '<annotation encoding="application/x-tex">other</annotation></math>',
            "$$x_1 < y^2$$",
        ),
        (
            r'<math display="inline" alttext="\displaystyle a*b"></math>',
            r"$\displaystyle a*b$",
        ),
        (
            "<math><mi>x</mi><mo>+</mo><mi>y</mi>"
            '<annotation encoding="text/plain">duplicate</annotation>'
            "<annotation-xml><math><mi>ignored</mi></math></annotation-xml></math>",
            "x+y",
        ),
        (
            '<a href="/path"><math alttext="x_1"><mi>x</mi></math></a>',
            "[$x_1$](/path)",
        ),
        ("<math><mtext>x_y</mtext><script>hidden</script></math>", r"x\_y"),
        ("<code><math alttext='x'>literal</math></code>", "`literal`"),
        ("before<math/>after", "beforeafter"),
        ('<em><math alttext="x">x</math></em> and more', "_$x$_ and more"),
        (
            "<math><mi>x</mi><math><mi>y</mi>"
            '<annotation encoding="application/x-tex">y</annotation></math></math>',
            "xy",
        ),
        (
            '<math><annotation encoding="application/x-latex">'
            "x&nbsp;=  &#x00b1;2</annotation></math>",
            "$x\u00a0=  ±2$",
        ),
    ],
)
def test_mathml(markup, expected):
    converter = HTML2Text(bodywidth=0)
    converter.mathml = True
    converter.escape_snob = True
    assert converter.handle(markup) == expected + "\n"


def test_mathml_wrap_and_reuse():
    converter = HTML2Text(bodywidth=9)
    converter.mathml = True
    markup = '<p>See <math alttext="x + y + z"></math>.</p><p>alpha beta gamma</p>'
    assert converter.handle(markup) == "See $x + y + z$.\n\nalpha\nbeta\ngamma\n\n"
    assert converter.handle("alpha beta") == "alpha\nbeta\n\n"


def test_mathml_incremental_input():
    chunks = []
    converter = HTML2Text(out=chunks.append)
    converter.mathml = True
    for char in (
        '<math><annotation encoding="application/x-tex">'
        r"\begin{matrix}a &amp; b \\ c &#38; d\end{matrix}</annotation></math>"
    ):
        converter.feed(char)
    converter.finish()
    assert "".join(chunks) == r"$\begin{matrix}a & b \\ c & d\end{matrix}$" + "\n"


def test_unclosed_math_does_not_capture_next_document():
    converter = HTML2Text(bodywidth=0)
    converter.mathml = True
    assert converter.handle("<math><mi>x</mi>") == "x\n"
    assert converter.handle('<math alttext="x">x then more') == "x then more\n"
    assert converter.handle("<strong>next</strong>") == "**next**\n"
