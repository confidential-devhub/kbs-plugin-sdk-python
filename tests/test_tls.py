import pytest
from unittest.mock import patch
from kbs_plugin_sdk.tls import TlsConfig


def test_server_tls_creates_config():
    cfg = TlsConfig.server_tls("cert.pem", "key.pem")
    assert cfg.server_cert == "cert.pem"
    assert cfg.server_key == "key.pem"


def test_tls_config_is_immutable():
    cfg = TlsConfig.server_tls("cert.pem", "key.pem")
    with pytest.raises(Exception):
        cfg.server_cert = "other.pem"


def test_tls_config_has_no_mutual_tls():
    assert not hasattr(TlsConfig, "mutual_tls")


def test_tls_config_has_no_mode_field():
    cfg = TlsConfig.server_tls("cert.pem", "key.pem")
    assert not hasattr(cfg, "mode")


def test_tls_config_has_no_client_ca_field():
    cfg = TlsConfig.server_tls("cert.pem", "key.pem")
    assert not hasattr(cfg, "client_ca")


def test_to_server_credentials_returns_ssl_credentials(tmp_path):
    key_file = tmp_path / "server.key"
    cert_file = tmp_path / "server.crt"
    key_file.write_bytes(b"fake-key")
    cert_file.write_bytes(b"fake-cert")

    cfg = TlsConfig.server_tls(str(cert_file), str(key_file))

    with patch("grpc.ssl_server_credentials") as mock_creds:
        cfg.to_server_credentials()
        mock_creds.assert_called_once_with([(b"fake-key", b"fake-cert")])
