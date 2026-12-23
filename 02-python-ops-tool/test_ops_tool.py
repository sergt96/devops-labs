from unittest.mock import patch

 

import pytest

import requests

 

from ops_tool import check_http, check_log

 

 

def test_http_success():

    with patch("ops_tool.requests.get") as get:

        get.return_value.__enter__.return_value.status_code = 200

assert check_http("http://example.com", 5) == 200
 

 

@pytest.mark.parametrize("error", [requests.Timeout, requests.ConnectionError])

def test_http_failure(error):

    with patch("ops_tool.requests.get", side_effect=error) as get:

        with pytest.raises(error):

            check_http("https://example.com", 5)

        assert get.call_count == 2


def test_invalid_log(tmp_path):

    log = tmp_path / "sample.log"

    log.write_text("BROKEN")

    with pytest.raises(ValueError, match="Invalid log line"):

        check_log(log)
