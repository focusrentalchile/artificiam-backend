import pytest
from pydantic import ValidationError

from app.core.html import html_to_text, sanitize_html, summarize_html
from app.schemas.post import PostCreate, normalize_keywords


@pytest.mark.parametrize(
    ("dirty", "clean"),
    [
        ("<p>Hola<script>alert(1)</script></p>", "<p>Hola</p>"),
        ('<p onclick="steal()">Hola</p>', "<p>Hola</p>"),
        ('<a href="javascript:alert(1)">x</a>', '<a rel="noopener noreferrer nofollow">x</a>'),
        ("<iframe src='https://evil.test'></iframe><p>ok</p>", "<p>ok</p>"),
        (
            '<p style="font-size: 2rem; position: fixed; color: red">t</p>',
            '<p style="font-size:2rem;color:red">t</p>',
        ),
    ],
)
def test_sanitize_html_removes_executable_markup(dirty, clean):
    assert sanitize_html(dirty) == clean


def test_sanitize_html_keeps_editor_formatting():
    html = '<h2>Título</h2><p style="text-align:center"><strong>a</strong> <em>b</em> <u>c</u></p>'
    html += "<ul><li>uno</li></ul><blockquote>cita</blockquote>"
    assert sanitize_html(html) == html


def test_sanitize_html_keeps_tables():
    html = (
        "<table><thead><tr><th>Tarea</th><th>Minutos</th></tr></thead>"
        "<tbody><tr><td>Copiar solicitudes</td><td>3</td></tr></tbody></table>"
    )
    assert sanitize_html(html) == html


def test_html_to_text_separates_blocks_and_decodes_entities():
    assert html_to_text("<h2>Uno</h2><p>Dos &amp; tres<br>cuatro</p>") == "Uno Dos & tres cuatro"


def test_summarize_html_cuts_on_a_word_boundary():
    summary = summarize_html("<p>" + "palabra " * 50 + "</p>", max_length=30)
    assert summary == "palabra palabra palabra…"


def test_keywords_are_trimmed_and_deduplicated_ignoring_case():
    assert normalize_keywords(" IA ,ia, pymes ,, Automatización  total ") == (
        "IA, pymes, Automatización total"
    )


def test_post_body_must_have_visible_text():
    with pytest.raises(ValidationError):
        PostCreate(title="Hola", body="<p><br></p><script>x</script>")
