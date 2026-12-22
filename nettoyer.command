#!/bin/bash
cd "$(dirname "$0")"
SSL_CERT_FILE=/etc/ssl/cert.pem python3 archiver.py --appliquer