"""OAuth 2.0 helper untuk menghasilkan refresh_token dan file google-ads.yaml."""

from __future__ import annotations

import argparse
from pathlib import Path

import yaml
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/adwords"]
BASE_DIR = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Buat refresh_token OAuth 2.0 dan simpan ke google-ads.yaml"
    )
    parser.add_argument(
        "--client-secrets",
        required=True,
        help="Path ke file client_secret_*.json yang diunduh dari Google Cloud Console",
    )
    parser.add_argument(
        "--output",
        default=str(BASE_DIR / "google-ads.yaml"),
        help="Path output file google-ads.yaml (default: ./google-ads.yaml)",
    )
    parser.add_argument(
        "--login-customer-id",
        default="",
        help="Opsional: Customer ID akun Manager (MCC), hanya angka tanpa strip",
    )
    parser.add_argument(
        "--developer-token",
        default="",
        help="Opsional: Developer token (kosongkan jika memakai akses Google Cloud Project)",
    )
    args = parser.parse_args()

    secrets_path = Path(args.client_secrets).expanduser().resolve()
    if not secrets_path.exists():
        raise SystemExit(f"File client secrets tidak ditemukan: {secrets_path}")

    flow = InstalledAppFlow.from_client_secrets_file(str(secrets_path), scopes=SCOPES)
    creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")

    if not creds.refresh_token:
        raise SystemExit(
            "Gagal mendapatkan refresh_token. Pastikan Anda memilih 'Allow' pada layar consent."
        )

    config: dict[str, object] = {
        "developer_token": args.developer_token,
        "client_id": creds.client_id,
        "client_secret": creds.client_secret,
        "refresh_token": creds.refresh_token,
        "use_proto_plus": True,
    }
    if args.login_customer_id:
        config["login_customer_id"] = args.login_customer_id.replace("-", "").strip()

    output_path = Path(args.output).expanduser().resolve()
    output_path.write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")

    print(f"Berhasil! Konfigurasi disimpan ke: {output_path}")
    print("Langkah berikutnya: uji koneksi dengan tool list_accessible_customers di MCP.")


if __name__ == "__main__":
    main()
