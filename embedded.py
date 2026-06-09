#!/usr/bin/env python3

import os
import sys
import zipfile
import subprocess

PUBKEY = "public.asc"

if not os.path.isfile(PUBKEY):
    print("public.asc tidak ditemukan")
    sys.exit(1)


TEXT_TYPES = {
    "txt",
    "md",
    "csv",
    "vcf",
    "list",
    "text",
    "sh",
    "py",
    "php",
    "pl",
    "rb"
}

EXIF_TYPES = {
    "jpg",
    "jpeg",
    "png",
    "pdf",
    "mp4",
    "mkv",
    "svg",
    "m4a"
}


def embed_text(file_path):

    with open(PUBKEY, "r", encoding="utf-8") as pk:
        key_data = pk.read()

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        original = f.read()

    out_file = file_path + ".embedded"

    with open(out_file, "w", encoding="utf-8") as out:
        out.write(key_data)
        out.write("\n\n")
        out.write(original)

    print("[TEXT]", out_file)


def embed_zip(file_path):

    with zipfile.ZipFile(
        file_path,
        "a",
        compression=zipfile.ZIP_DEFLATED
    ) as zf:

        zf.write(PUBKEY)

    print("[ZIP]", file_path)


def embed_exif(file_path):

    cmd = [
        "exiftool",
        "-overwrite_original",
        f"-Comment<={PUBKEY}",
        file_path
    ]

    subprocess.run(cmd)

    print("[EXIF]", file_path)


def embed_mp3(file_path):

    with open(PUBKEY, "r", encoding="utf-8") as pk:
        key_data = pk.read()

    cmd = [
        "id3v2",
        "--comment",
        key_data,
        file_path
    ]

    subprocess.run(cmd)

    print("[MP3]", file_path)


def process_file(file_path):

    ext = os.path.splitext(file_path)[1].lower()

    if ext.startswith("."):
        ext = ext[1:]

    if ext in TEXT_TYPES:
        embed_text(file_path)

    elif ext == "zip":
        embed_zip(file_path)

    elif ext in EXIF_TYPES:
        embed_exif(file_path)

    elif ext == "mp3":
        embed_mp3(file_path)

    else:
        print("[SKIP]", file_path)


def main():

    if len(sys.argv) < 2:
        print("Usage:")
        print("python3 embed_key.py file1 file2 file3")
        sys.exit(1)

    for target in sys.argv[1:]:

        if os.path.isfile(target):
            process_file(target)

        else:
            print("[NOT FOUND]", target)


if __name__ == "__main__":
    main()