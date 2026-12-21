#!/bin/sh
# Restore the files over 50 MB that are stored gzip-compressed in this repository (GitHub limit 100 MB per file).
# The list and the SHA-256 of the original files are in COMPRESSED_FILES.sha256.  usage: sh restore_large_files.sh
set -e
cd "$(dirname "$0")"
while read -r sum path; do
    if [ ! -f "$path" ]; then gzip -dc "$path.gz" > "$path"; fi
done < COMPRESSED_FILES.sha256
sha256sum -c COMPRESSED_FILES.sha256
