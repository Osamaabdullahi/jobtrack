import ipaddress
import socket
from urllib.parse import urljoin, urlparse

import requests


class PageFetchError(Exception):
    pass


class PageFetcher:

    USER_AGENT = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/151.0.0.0 Safari/537.36"
    )

    TIMEOUT = 10
    MAX_REDIRECTS = 5
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024

    ALLOWED_SCHEMES = {"http", "https"}

    @classmethod
    def fetch(cls, url):
        current_url = url

        session = requests.Session()

        session.headers.update(
            {
                "User-Agent": cls.USER_AGENT,
                "Accept": "text/html,application/xhtml+xml",
            }
        )

        for _ in range(cls.MAX_REDIRECTS + 1):
            cls.validate_url(current_url)

            try:
                response = session.get(
                    current_url,
                    timeout=cls.TIMEOUT,
                    allow_redirects=False,
                    stream=True,
                )
            except requests.RequestException as exc:
                raise PageFetchError(
                    "Unable to fetch the webpage."
                ) from exc

            if response.is_redirect or response.is_permanent_redirect:
                location = response.headers.get("Location")

                if not location:
                    raise PageFetchError(
                        "The webpage returned an invalid redirect."
                    )

                current_url = urljoin(
                    current_url,
                    location,
                )

                response.close()

                continue

            return cls.process_response(response)

        raise PageFetchError(
            "Too many redirects."
        )

    @classmethod
    def process_response(cls, response):
        if response.status_code >= 400:
            raise PageFetchError(
                f"The webpage returned HTTP {response.status_code}."
            )

        content_type = response.headers.get(
            "Content-Type",
            "",
        ).lower()

        if (
            "text/html" not in content_type
            and "application/xhtml+xml" not in content_type
        ):
            response.close()

            raise PageFetchError(
                "The provided URL does not point to an HTML webpage."
            )

        content_length = response.headers.get(
            "Content-Length"
        )

        if content_length:
            try:
                if int(content_length) > cls.MAX_CONTENT_LENGTH:
                    response.close()

                    raise PageFetchError(
                        "The webpage is too large to process."
                    )
            except ValueError:
                pass

        try:
            content = response.content
        except requests.RequestException as exc:
            raise PageFetchError(
                "Unable to read the webpage."
            ) from exc
        finally:
            response.close()

        if len(content) > cls.MAX_CONTENT_LENGTH:
            raise PageFetchError(
                "The webpage is too large to process."
            )

        response.encoding = response.encoding or "utf-8"

        return content.decode(
            response.encoding,
            errors="replace",
        )

    @classmethod
    def validate_url(cls, url):
        parsed = urlparse(url)

        if parsed.scheme.lower() not in cls.ALLOWED_SCHEMES:
            raise PageFetchError(
                "Only HTTP and HTTPS URLs are supported."
            )

        if not parsed.hostname:
            raise PageFetchError(
                "Invalid URL."
            )

        hostname = parsed.hostname.lower()

        if hostname in {
            "localhost",
            "localhost.localdomain",
        }:
            raise PageFetchError(
                "Local URLs are not allowed."
            )

        try:
            addresses = socket.getaddrinfo(
                hostname,
                None,
                type=socket.SOCK_STREAM,
            )
        except socket.gaierror as exc:
            raise PageFetchError(
                "Unable to resolve the hostname."
            ) from exc

        for address in addresses:
            ip = ipaddress.ip_address(
                address[4][0]
            )

            if cls.is_blocked_ip(ip):
                raise PageFetchError(
                    "URLs pointing to private or internal networks are not allowed."
                )

    @staticmethod
    def is_blocked_ip(ip):
        return (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_reserved
            or ip.is_multicast
        )