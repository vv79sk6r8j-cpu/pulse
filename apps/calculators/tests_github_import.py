import io
from email.message import Message
from unittest.mock import patch, MagicMock
from urllib.error import HTTPError

from django.core.exceptions import ValidationError
from django.test import SimpleTestCase
from .github_import import download_artifact, import_github_artifact


class GithubImportTests(SimpleTestCase):
    def redirect(self, url):
        headers = Message()
        headers["Location"] = url
        return HTTPError("https://api.github.com", 302, "Found", headers, io.BytesIO())

    def test_signed_download_does_not_forward_token(self):
        with patch("apps.calculators.github_import.build_opener") as factory:
            opener = factory.return_value
            response = MagicMock()
            response.__enter__.return_value.read.return_value = b"zip"
            opener.open.side_effect = [
                self.redirect("https://example.blob.core.windows.net/container/file?sig=test"),
                response,
            ]
            self.assertEqual(download_artifact(123, "secret"), b"zip")
            first, second = [call.args[0] for call in opener.open.call_args_list]
            self.assertEqual(first.get_header("Authorization"), "Bearer secret")
            self.assertIsNone(second.get_header("Authorization"))

    def test_rejects_untrusted_redirects(self):
        for url in ("http://example.blob.core.windows.net/file",
                    "https://evil.example/file",
                    "https://example.blob.core.windows.net.evil.example/file",
                    "https://user@example.blob.core.windows.net/file"):
            with self.subTest(url=url), patch("apps.calculators.github_import.build_opener") as factory:
                opener = factory.return_value
                opener.open.side_effect = self.redirect(url)
                with self.assertRaises(ValidationError):
                    download_artifact(123, "secret")
                self.assertEqual(opener.open.call_count, 1)


    def test_signed_download_retries_temporary_503_without_token(self):
        with patch("apps.calculators.github_import.build_opener") as factory, patch(
            "apps.calculators.github_import.time.sleep"
        ) as sleep:
            opener = factory.return_value
            response = MagicMock()
            response.__enter__.return_value.read.return_value = b"zip"
            transient = HTTPError("https://example.blob.core.windows.net", 503, "Over limit", Message(), io.BytesIO())
            opener.open.side_effect = [
                self.redirect("https://example.blob.core.windows.net/container/file?sig=test"),
                transient, response,
            ]
            self.assertEqual(download_artifact(123, "secret"), b"zip")
            sleep.assert_called_once_with(1)
            calls = [call.args[0] for call in opener.open.call_args_list]
            self.assertEqual(len(calls), 3)
            self.assertIsNone(calls[1].get_header("Authorization"))
            self.assertIsNone(calls[2].get_header("Authorization"))

    def test_signed_download_rejects_nontransient_http_error_without_retry(self):
        with patch("apps.calculators.github_import.build_opener") as factory, patch(
            "apps.calculators.github_import.time.sleep"
        ) as sleep:
            opener = factory.return_value
            bad = HTTPError("https://example.blob.core.windows.net", 403, "Forbidden", Message(), io.BytesIO())
            opener.open.side_effect = [
                self.redirect("https://example.blob.core.windows.net/container/file?sig=test"),
                bad,
            ]
            with self.assertRaises(ValidationError):
                download_artifact(123, "secret")
            sleep.assert_not_called()
            self.assertEqual(opener.open.call_count, 2)

    def test_import_uses_verified_artifact_id(self):
        with patch("apps.calculators.github_import.verify_ci_run", return_value=456) as verify, patch(
            "apps.calculators.github_import.download_artifact", return_value=b"zip"
        ) as download, patch("apps.calculators.github_import.import_verified_archive") as register:
            result = import_github_artifact(123, "a" * 40, "secret")
            verify.assert_called_once_with(123, "a" * 40, "secret")
            download.assert_called_once_with(456, "secret")
            register.assert_called_once_with(b"zip", verified_run_id=123, verified_commit="a" * 40)
            self.assertIs(result, register.return_value)

    def test_failed_verification_prevents_download(self):
        with patch("apps.calculators.github_import.verify_ci_run", side_effect=ValidationError("invalid")), patch(
            "apps.calculators.github_import.download_artifact"
        ) as download:
            with self.assertRaises(ValidationError):
                import_github_artifact(123, "a" * 40, "secret")
            download.assert_not_called()
