import pytest

from amazon_captcha import clean_answer, is_captcha_page, parse_captcha_page, require_api_key

PAGE = """<html><body>
<h4>Enter the characters you see below</h4>
<form method="get" action="/errors/validateCaptcha" name="">
  <input type=hidden name="amzn" value="dQw4w9WgXcQ==" /><input type=hidden name="amzn-r" value="&#047;" />
  <div class="a-row a-text-center"><img src="https://images-na.ssl-images-amazon.com/captcha/abc/Captcha_xyz.jpg"></div>
  <input autocomplete="off" spellcheck="false" placeholder="Type characters" id="captchacharacters"
         name="field-keywords" type="text">
  <button type="submit" class="a-button-text">Continue shopping</button>
</form></body></html>"""


def test_detects_and_parses_captcha_page():
    assert is_captcha_page(PAGE)
    f = parse_captcha_page(PAGE, "https://www.amazon.com/errors/validateCaptcha")
    assert f["image_url"].endswith("/Captcha_xyz.jpg")
    assert f["action"] == "https://www.amazon.com/errors/validateCaptcha"
    assert f["fields"] == {"amzn": "dQw4w9WgXcQ==", "amzn-r": "/"}
    assert f["answer_field"] == "field-keywords"


def test_normal_page_is_not_a_captcha():
    assert not is_captcha_page("<html><title>Amazon.com</title></html>")
    with pytest.raises(ValueError, match="not show a captcha"):
        parse_captcha_page("<form action='/s'></form>", "https://www.amazon.com/")


def test_answer_cleanup_and_key():
    assert clean_answer(" kxm r1a ") == "KXMRA"
    with pytest.raises(SystemExit):
        require_api_key({})
