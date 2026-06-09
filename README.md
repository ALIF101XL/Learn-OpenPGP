# Tutorial Lengkap: Menyisipkan Kunci Publik ke File

## 📋 Daftar Isi
1. [Konsep Dasar](#konsep-dasar)
2. [Cara Kerja Teknis](#cara-kerja-teknis)
3. [Format Kunci yang Didukung](#format-kunci-yang-didukung)
4. [Metode Penyisipan](#metode-penyisipan)
5. [Implementasi untuk Setiap File Type](#implementasi-untuk-setiap-file-type)
6. [Cara Ekstraksi Kunci](#cara-ekstraksi-kunci)
7. [Best Practices](#best-practices)
8. [Contoh Lengkap](#contoh-lengkap)

---

## 🎯 Konsep Dasar

### Apa itu Embedding Public Key?

**Embedding** adalah proses menyisipkan (memasukkan) public key ke dalam file sehingga:

1. **File tetap bisa digunakan normally** (playable, readable, etc)
2. **Public key tersimpan di dalam file** (tidak perlu share terpisah)
3. **Penerima bisa ekstrak public key** dari file yang diterima
4. **Penerima bisa verify/dekripsi** menggunakan key yang di-embed

### Keuntungan

✅ **All-in-one**: File + public key dalam satu paket
✅ **Convenience**: Penerima tidak perlu mencari key terpisah
✅ **Verification**: Membuktikan authenticity file
✅ **Trust**: Establish trust relationship tanpa channel terpisah

### Use Case

```
Skenario 1: Share encrypted file
  1. Anda membuat file (misal: video.mp4)
  2. Anda embed public key ke video.mp4
  3. Anda share video_with_key.mp4 ke orang lain
  4. Orang lain bisa extract public key dari file
  5. Orang lain bisa verify keaslian file

Skenario 2: Kontrak digital
  1. Anda punya file contract.pdf
  2. Anda embed public key ke dalamnya
  3. Receiver bisa verify bahwa PDF original dari Anda
  4. Receiver bisa extract key untuk komunikasi terenkripsi

Skenario 3: Backup terverifikasi
  1. Backup data (backup.zip)
  2. Embed public key ke backup.zip
  3. Kirim backup ke cloud
  4. Nanti bisa verify backup adalah original
```

---

## 🔧 Cara Kerja Teknis

### Metode Embedding yang Berbeda

#### Metode 1: Append (Menambahkan di Akhir File)
```
Original File: [File Data...................]
+
Public Key: [PUBLIC KEY ASCII ARMORED]
=
Result: [File Data...................PUBLIC KEY]
```

**Kelebihan:**
- Sederhana
- File tetap bisa dibuka
- Public key bisa di-extract dengan mudah

**Kekurangan:**
- Beberapa aplikasi mungkin error membaca file
- File size bertambah

#### Metode 2: Metadata/Header (Menambahkan di Awal File)
```
Result: [PUBLIC KEY | File Data......................]
```

**Kelebihan:**
- Key dapat diakses lebih cepat

**Kekurangan:**
- File mungkin tidak bisa dibuka
- Lebih kompleks untuk parse

#### Metode 3: Container/Wrapper (Membuat Envelope)
```
Result: [ZIP: file.mp4 + public.key]
```

**Kelebihan:**
- Terstruktur
- Mudah ekstrak
- File tetap intact

**Kekurangan:**
- File harus di-extract untuk digunakan

#### Metode 4: Comment Field (Di Comment/Metadata)
```
Hanya untuk file yang support comment:
- ZIP: comment field
- PDF: metadata
- MP4: atom/box
```

**Kelebihan:**
- File tidak berubah size signifikan
- Tidak mengganggu file content

**Kekurangan:**
- Tidak semua file format support
- Tergantung aplikasi untuk read comment

### Kami akan gunakan: **Metode 1 (Append)** karena:
✅ Sederhana dan reliable
✅ Bekerja untuk semua file type
✅ File tetap bisa dibuka dengan aplikasi normal
✅ Public key mudah di-extract

---

## 📄 Format Kunci yang Didukung

### 1. Format `.key` (OpenSSH/PEM format)
```
-----BEGIN RSA PUBLIC KEY-----
MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA...
...
-----END RSA PUBLIC KEY-----
```

### 2. Format `.asc` (ASCII-armored format - PALING UMUM)
```
-----BEGIN PGP PUBLIC KEY BLOCK-----
Version: GnuPG v2

mI0EXtQ5ZQEEAKcHT2gGvd...
...
=ABC1
-----END PGP PUBLIC KEY BLOCK-----
```

### 3. Format `.gpg` (Binary GPG format)
- Binary format (tidak human readable)
- Harus dikonversi ke ASCII format

### 4. Format `.rev` (GPG revocation certificate)
```
-----BEGIN PGP PUBLIC KEY BLOCK-----
Version: GnuPG v2
Comment: This is a revocation certificate

iEYEoBABCAAGBQJf...
...
-----END PGP PUBLIC KEY BLOCK-----
```

---

## 📊 Implementasi untuk Setiap File Type

### AUDIO FILES (mp3, m4a, wav, aiff, flac, etc)

#### Cara 1: Append Method (Recommended)
```bash
# Append public key ke MP3
cat audio.mp3 public.asc > audio_with_key.mp3

# File tetap playable di most players
# Public key terletak di akhir file (bisa di-extract)
```

**Cara Ekstraksi:**
```bash
# Cari separator
grep -b "-----BEGIN PGP" audio_with_key.mp3

# Extract public key (offset bisa dilihat dari grep)
tail -c +[OFFSET] audio_with_key.mp3 > extracted.asc
```

#### Cara 2: Metadata (ID3 Tags untuk MP3)
```bash
# Menggunakan eyeD3 library
# Store public key di ID3 comment
pip install eyed3

eyed3 --comment "$(cat public.asc)" audio.mp3
```

### VIDEO FILES (mp4, mkv, m4v, avi, mov, webm, etc)

#### Cara 1: Append Method
```bash
# MP4
cat video.mp4 public.asc > video_with_key.mp4

# MKV (Matroska)
cat video.mkv public.asc > video_with_key.mkv

# Tetap playable
```

#### Cara 2: FFmpeg Metadata
```bash
# Embed ke dalam metadata MP4
ffmpeg -i video.mp4 \
  -metadata "public_key=$(base64 -w0 < public.asc)" \
  -codec copy \
  video_with_key.mp4
```

#### Cara 3: MKV Attachment (Best for MKV)
```bash
# Tambah attachment ke MKV
mkvmerge -o video_with_key.mkv \
  video.mkv \
  --attachment-mime-type text/plain \
  --attachment-name public.key \
  --attach-file public.asc
```

### DOCUMENT FILES (pdf, docx, txt, md, etc)

#### PDF - Cara 1: Append
```bash
cat document.pdf public.asc > document_with_key.pdf
```

#### PDF - Cara 2: Metadata
```bash
# Menggunakan exiftool
exiftool -Subject="$(cat public.asc)" document.pdf
```

#### DOCX - Cara 1: As Attachment dalam ZIP
```bash
# DOCX adalah ZIP file, bisa tambah file
unzip -q document.docx -d temp_docx
cp public.asc temp_docx/word/
zip -qr document_with_key.docx temp_docx/*
rm -rf temp_docx
```

#### TXT/MD - Langsung append
```bash
# Append di akhir file
cat document.txt >> document_with_key.txt
echo "-----BEGIN PGP PUBLIC KEY BLOCK-----" >> document_with_key.txt
cat public.asc >> document_with_key.txt
echo "-----END PGP PUBLIC KEY BLOCK-----" >> document_with_key.txt
```

### ARCHIVE FILES (zip, iso, tar, etc)

#### ZIP - Cara 1: Sebagai File Terpisah
```bash
# Add public key sebagai file di dalam ZIP
zip archive.zip public.asc
# Atau
zip -j archive.zip public.asc  # tanpa path

# Hasil: archive.zip berisi file public.asc
```

#### ZIP - Cara 2: Append Method
```bash
# Append binary data (works tapi kurang clean)
cat archive.zip public.asc > archive_with_key.zip
```

#### ISO - Append Method
```bash
# Karena ISO read-only, gunakan container
zip iso_with_key.zip image.iso public.asc
```

### IMAGE FILES (jpg, png, ico, svg, gif, etc)

#### JPG/JPEG - Cara 1: Append
```bash
cat image.jpg public.asc > image_with_key.jpg
# Tetap bisa dibuka di image viewer
```

#### JPG/JPEG - Cara 2: EXIF Metadata
```bash
# Menggunakan exiftool
exiftool -Comment="$(cat public.asc | base64 -w0)" image.jpg -o image_with_key.jpg
```

#### PNG - Cara 1: Append
```bash
cat image.png public.asc > image_with_key.png
```

#### PNG - Cara 2: Metadata Chunk
```bash
# PNG support text chunks
# Gunakan pngquant atau similar tools
exiftool -Comment="$(cat public.asc | base64 -w0)" image.png
```

#### SVG - Direct Append
```bash
cat image.svg public.asc > image_with_key.svg
# SVG adalah text-based, bisa dibaca langsung
```

#### GIF - Append
```bash
cat image.gif public.asc > image_with_key.gif
```

### CODE/CONFIG FILES (sh, pl, rb, php, py, csv, vcf, list, text, etc)

#### Shebanged Scripts (sh, pl, rb, php, py)
```bash
# Append di akhir file (setelah selesai script)
echo "" >> script.sh
echo "# Public Key Below" >> script.sh
echo "# $(cat public.asc | base64 -w0)" >> script.sh
```

Atau lebih rapi:
```bash
cat script.sh > script_with_key.sh
echo "" >> script_with_key.sh
echo "# ===== PUBLIC KEY =====" >> script_with_key.sh
cat public.asc >> script_with_key.sh
echo "# ===== END PUBLIC KEY =====" >> script_with_key.sh
```

#### CSV/VCF/LIST/TEXT - Append
```bash
# Append dengan separator
echo "" >> file.csv
echo "# PUBLIC KEY BLOCK" >> file.csv
cat public.asc >> file.csv
```

---

## 🔓 Cara Ekstraksi Kunci

### Metode Umum (Works for semua file yang di-append)

#### Cara 1: Cari dan Extract
```bash
# Find offset of BEGIN PGP block
offset=$(grep -bob "-----BEGIN PGP PUBLIC KEY BLOCK-----" file_with_key.mp3 | cut -d: -f1)

# Extract dari offset tersebut
tail -c +$((offset + 1)) file_with_key.mp3 > extracted_key.asc

# Verify
cat extracted_key.asc
```

#### Cara 2: Gunakan Script Helper
```bash
#!/bin/bash
# extract_key.sh

if [ $# -ne 1 ]; then
    echo "Usage: $0 <file_with_key>"
    exit 1
fi

file=$1

# Check if file contains PGP key
if grep -q "-----BEGIN PGP PUBLIC KEY BLOCK-----" "$file"; then
    # Find line number
    line_num=$(grep -n "-----BEGIN PGP PUBLIC KEY BLOCK-----" "$file" | cut -d: -f1)
    
    # Extract from that line onwards
    tail -n +$line_num "$file" > "${file%.}.key.asc"
    
    echo "✓ Key extracted: ${file%.}.key.asc"
else
    echo "✗ No PGP key found in file"
    exit 1
fi
```

#### Cara 3: Menggunakan Hexdump (untuk binary data)
```bash
# Cari byte signature dari PGP block
hexdump -C file_with_key | grep "BEGIN PGP"

# Setelah ketemu offset, extract dengan dd
dd if=file_with_key of=extracted_key.asc bs=1 skip=<offset> 2>/dev/null
```

### Untuk File Format Khusus

#### Extract dari ZIP
```bash
unzip -l archive.zip | grep "\.asc\|\.key"
unzip -p archive.zip public.asc > extracted.asc
```

#### Extract dari MKV
```bash
# List attachments
mkvmerge -i video.mkv

# Extract attachment
mkvextract video.mkv attachments 1:public.asc
```

#### Extract dari MP3 ID3 Tag
```bash
# Menggunakan eyeD3
eyed3 audio.mp3 | grep -A 20 "Comments:"
```

#### Extract dari PNG/JPG EXIF
```bash
# Menggunakan exiftool
exiftool -Comment image.jpg | base64 -d > extracted.asc
```

---

## 💡 Best Practices

### 1. Gunakan ASCII-Armored Format (.asc)
**BAIK:**
```bash
# ASCII format (human readable, universal)
cat file.mp4 public.asc > file_with_key.mp4
```

**TIDAK BAIK:**
```bash
# Binary format (.gpg) (tidak readable, bisa corrupt)
cat file.mp4 public.gpg > file_with_key.mp4
```

### 2. Konversi Jika Perlu
```bash
# Jika punya .gpg, convert ke .asc dulu
gpg --export -a your-email@example.com > public.asc

# Jika punya .key binary, convert ke ASCII
openssl rsa -pubin -in public.key -outform PEM
```

### 3. Gunakan Separator yang Jelas
```bash
# Lebih baik pakai marker yang jelas
cat file.txt > file_with_key.txt
echo "" >> file_with_key.txt
echo "# ===== EMBEDDED PUBLIC KEY BELOW =====" >> file_with_key.txt
echo "# WARNING: Do not edit above this line" >> file_with_key.txt
echo "# Extract this section to: public.asc" >> file_with_key.txt
echo "" >> file_with_key.txt
cat public.asc >> file_with_key.txt
```

### 4. Verifikasi Setelah Embedding
```bash
# Verify file masih bisa digunakan
file file_with_key.mp4

# Test play (untuk audio/video)
ffprobe file_with_key.mp4

# Test ekstraksi key
grep "-----BEGIN PGP PUBLIC KEY BLOCK-----" file_with_key.mp4
```

### 5. Backup Original
```bash
# Selalu keep original
cp document.pdf document.pdf.backup
cat document.pdf public.asc > document_with_key.pdf
```

### 6. Document Metadata
```bash
# Add note tentang embedded key
exiftool -Description="This file contains embedded PGP public key. Extract from end of file." file.mp4
```

---

## 📋 Contoh Lengkap Step-by-Step

### Skenario: Share Encrypted Video dengan Public Key

#### Step 1: Prepare Files
```bash
# Struktur directory
mkdir secure_share
cd secure_share

# Punya files:
# - video.mp4 (file yang mau di-share)
# - public.asc (public key dalam ASCII format)

ls -la
# video.mp4 (50 MB)
# public.asc (2 KB)
```

#### Step 2: Verify Public Key Format
```bash
# Cek format public key
head -1 public.asc
# Output: -----BEGIN PGP PUBLIC KEY BLOCK-----

# Validate GPG format
gpg --import --dry-run public.asc

# Output:
# gpg: key ABC123DEF456: public key "Your Name <your@email.com>" imported
# gpg: Total number processed: 1
```

#### Step 3: Embed Public Key
```bash
# Method: Append ke akhir file
cat video.mp4 public.asc > video_shared.mp4

# Verify size
ls -lh
# video.mp4: 50 MB
# video_shared.mp4: 50 MB + 2 KB = 50.002 MB

# Verify file still readable
file video_shared.mp4
# Output: video_shared.mp4: ISO Media, MP4 v2 [ISO 14496-14]

# Test with ffmpeg
ffprobe video_shared.mp4 | head -20
# Output: Stream information should be visible
```

#### Step 4: Share File
```bash
# Compress for faster sharing
zip -j secure_video.zip video_shared.mp4

# Share via email, cloud, etc
scp secure_video.zip user@remote:/downloads/
```

#### Step 5: Recipient Extract Key
```bash
# Receiver punya: video_shared.mp4

# Method 1: Direct grep (find line number)
grep -n "-----BEGIN PGP PUBLIC KEY BLOCK-----" video_shared.mp4
# Output: 1048576:-----BEGIN PGP PUBLIC KEY BLOCK-----

# Extract (starting from that line)
tail -n +1048576 video_shared.mp4 > received_public.asc

# Method 2: Using Script (automatic)
# Lihat script helper di bawah

# Verify key
gpg --import received_public.asc
# Output: gpg: key ABC123DEF456: public key "Your Name <your@email.com>" imported

# List keys
gpg --list-keys
# Output: Shows imported key
```

#### Step 6: Verify File Integrity
```bash
# Sekarang receiver punya:
# - video_shared.mp4 (dengan embedded key)
# - received_public.asc (extracted key)

# Verify signature (jika file di-sign)
gpg --verify file.sig video_shared.mp4

# Or encrypt communication balik
gpg --encrypt --recipient "Your Name" response.txt
```

---

## 🔐 Advanced: Encrypt File THEN Embed Key

### Workflow
```
Original File
    ↓
Encrypt dengan Private Key → file.mp4.gpg
    ↓
Embed Public Key → file.mp4.gpg.shared
    ↓
Share
    ↓
Receiver Extract Key
    ↓
Decrypt dengan Public Key
```

### Implementation
```bash
#!/bin/bash
# encrypt_and_embed.sh

INPUT_FILE=$1
RECIPIENT_EMAIL=$2

if [ $# -ne 2 ]; then
    echo "Usage: $0 <input-file> <recipient-email>"
    exit 1
fi

# Step 1: Export public key
gpg --armor --export $RECIPIENT_EMAIL > public.asc

# Step 2: Encrypt file
gpg --encrypt --recipient $RECIPIENT_EMAIL \
    --output ${INPUT_FILE}.gpg \
    ${INPUT_FILE}

# Step 3: Embed public key
cat ${INPUT_FILE}.gpg public.asc > ${INPUT_FILE}.gpg.shared

# Step 4: Verify
ls -lh ${INPUT_FILE}.gpg.shared

echo "✓ File encrypted and embedded with public key"
echo "✓ Share: ${INPUT_FILE}.gpg.shared"
```

---

## Kesimpulan

**Embedding public key ke file adalah cara yang elegant untuk:**
1. Share file + key dalam satu paket
2. Establish trust relationships
3. Enable verification tanpa channel terpisah
4. Maintain file usability

**Key points:**
- Use ASCII-armored format (.asc)
- Append method paling reliable
- Works untuk semua file types
- Easy to extract dan verify
- Backward compatible dengan existing tools

---

##### *Tambahan, silahkan baca :*

- [PANDUAN_KEY_EMBEDDER](PANDUAN_KEY_EMBEDDER.md)
- [Embed File](embedded.md)

---

##### *Follow Me :*

- [Twitt-X](https://x.com/ALIF101XL)
- [Instagram](https://instagram.com/alif101xl)
- [Facebook](https://facebook.com/ALIF101XL)
- [TikTok](https://tiktok.com/@alif101xl)
- [GitHub Pages](https://alif101xl.github.io)