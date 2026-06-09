# Panduan Praktis: Public Key Embedder Script

## 🚀 Quick Start

### 1. Setup Script
```bash
# Download/copy script
cp key-embed-file.py ~/bin/
chmod 777 ~/bin/key-embed-file.py

# atau gunakan langsung
python3 key-embed-file.py --help
```

### 2. Cek Dependencies
```bash
# Script akan otomatis detect tools yang tersedia
# Minimal: Python3
# Recommended: ffmpeg, zip, unzip, file, gpg

# Install jika diperlukan:
sudo apt-get install ffmpeg zip unzip file gnupg
```

---

## 📖 Command Reference

### COMMAND 1: EMBED Public Key

**Syntax:**
```bash
python3 key-embed-file.py embed <input-file> <key-file> [options]
```

**Options:**
- `-o, --output FILE` : Specify output file
- `--method {append, zip, docx}` : Embedding method (default: append)
- `--verify` : Verify after embedding

**Examples:**

#### Embed video MP4
```bash
python3 key-embed-file.py embed video.mp4 public.asc
# Output: video_with_key.mp4

# Custom output filename
python3 key-embed-file.py embed video.mp4 public.asc -o shared_video.mp4

# Verify after embedding
python3 key-embed-file.py embed video.mp4 public.asc --verify
```

#### Embed audio MP3
```bash
python3 key-embed-file.py embed audio.mp3 public.asc
# Output: audio_with_key.mp3
```

#### Embed PDF document
```bash
python3 key-embed-file.py embed contract.pdf public.asc
# Output: contract_with_key.pdf
```

#### Embed text file
```bash
python3 key-embed-file.py embed readme.txt public.asc
# Output: readme_with_key.txt

# View the embedded key
tail readme_with_key.txt
```

#### Embed image
```bash
python3 key-embed-file.py embed photo.jpg public.asc
# Output: photo_with_key.jpg

# Image still viewable in image viewer!
```

#### Embed ZIP archive with key (ZIP Method)
```bash
python3 key-embed-file.py embed backup.zip public.asc --method zip
# Output: backup_with_key.zip

# This creates ZIP archive containing both files
# - backup.zip
# - public.asc

# Receiver extracts normally:
unzip backup_with_key.zip
```

#### Auto-convert binary GPG to ASCII
```bash
# If you have binary .gpg format, script auto-converts:
python3 key-embed-file.py embed video.mp4 public.gpg
# Script automatically converts .gpg to .asc format first
```

#### Batch embed multiple files
```bash
#!/bin/bash
# embed_all.sh

KEY_FILE="public.asc"

for file in *.mp4 *.pdf *.txt; do
    [ -f "$file" ] || continue
    python3 key-embed-file.py embed "$file" "$KEY_FILE" --verify
done
```

---

### COMMAND 2: EXTRACT Public Key

**Syntax:**
```bash
python3 key-embed-file.py extract <embedded-file> [options]
```

**Options:**
- `-o, --output FILE` : Specify output key file
- `--test` : Test file integrity after extraction

**Examples:**

#### Extract from embedded video
```bash
python3 key-embed-file.py extract video_with_key.mp4
# Output: video_with_key.extracted.asc

# Custom output filename
python3 key-embed-file.py extract video_with_key.mp4 -o public.asc

# Test file after extraction
python3 key-embed-file.py extract video_with_key.mp4 --test
```

#### Extract from PDF
```bash
python3 key-embed-file.py extract document_with_key.pdf
# Output: document_with_key.extracted.asc
```

#### Extract from ZIP archive
```bash
python3 key-embed-file.py extract backup_with_key.zip
# Output: backup_with_key.extracted.asc
```

#### Extract and import to GPG
```bash
# Extract key
python3 key-embed-file.py extract video_with_key.mp4 -o sender_public.asc

# Import ke GPG
gpg --import sender_public.asc

# Verify
gpg --list-keys
```

---

### COMMAND 3: VERIFY Embedding

**Syntax:**
```bash
python3 key-embed-file.py verify <embedded-file> <original-key-file> [options]
```

**Options:**
- `--test-integrity` : Also test file integrity

**Examples:**

#### Verify embedding
```bash
python3 key-embed-file.py verify video_with_key.mp4 public.asc
# Check if key properly embedded

# With integrity test
python3 key-embed-file.py verify video_with_key.mp4 public.asc --test-integrity
```

---

### COMMAND 4: INFO File Information

**Syntax:**
```bash
python3 key-embed-file.py info <file>
```

**Examples:**

#### Show file info
```bash
python3 key-embed-file.py info video.mp4
# Output:
# Filename: video.mp4
# Path: /home/user/video.mp4
# Size: 52,428,800 bytes (51.20 MB)
# Category: video
# Modified: 2024-01-15 14:30:45
```

#### Check if file has embedded key
```bash
python3 key-embed-file.py info video_with_key.mp4
# Output will show: "✓ Embedded key detected at offset..."
```

---

### COMMAND 5: CONVERT Key Format

**Syntax:**
```bash
python3 key-embed-file.py convert <key-file> [--to {asc,key,bin}]
```

**Examples:**

#### Convert GPG binary to ASCII
```bash
python3 key-embed-file.py convert public.gpg --to asc
# Output: public.asc

# Now can be used with embedder
python3 key-embed-file.py embed video.mp4 public.asc
```

---

## 💡 Real-World Examples

### Skenario 1: Share Video dengan Public Key

**Step 1: Prepare files**
```bash
# Punya:
# - presentation.mp4 (50 MB)
# - public.asc (2 KB - public key)

ls -lh
# presentation.mp4
# public.asc
```

**Step 2: Embed key**
```bash
python3 key-embed-file.py embed presentation.mp4 public.asc --verify

# Output: presentation_with_key.mp4 (50 MB + 2 KB)
```

**Step 3: Share file**
```bash
# Send presentation_with_key.mp4 via email, cloud, etc
# File tetap playable di video player!

# Check size
ls -lh presentation_with_key.mp4
```

**Step 4: Receiver extract key**
```bash
# Received: presentation_with_key.mp4

# Extract public key
python3 key-embed-file.py extract presentation_with_key.mp4 -o sender_key.asc

# Import ke GPG
gpg --import sender_key.asc

# Verify sender
gpg --list-keys
```

**Step 5: Verify authenticity**
```bash
# Sekarang receiver punya public key dari sender
# Bisa verify file signature (jika di-sign)
# Bisa send encrypted reply

# Example: encrypt response
echo "Thank you for presentation" | \
    gpg --encrypt --recipient "Sender Name" > response.gpg
```

---

### Skenario 2: Secure Document Sharing

**Step 1: Embed key ke PDF**
```bash
python3 key-embed-file.py embed contract.pdf public.asc
# Output: contract_with_key.pdf
```

**Step 2: Share & sign (optional)**
```bash
# Sign the PDF (so receiver knows it's authentic)
gpg --sign --armor contract_with_key.pdf

# Now have:
# - contract_with_key.pdf (original)
# - contract_with_key.pdf.asc (signature)
```

**Step 3: Receiver verify**
```bash
# Received: contract_with_key.pdf.asc

# Verify signature
gpg --verify contract_with_key.pdf.asc

# Extract key
python3 key-embed-file.py extract contract_with_key.pdf -o contract_key.asc

# Import key
gpg --import contract_key.asc
```

---

### Skenario 3: Backup dengan Embedded Key

**Step 1: Create backup**
```bash
# Backup important files
tar czf backup.tar.gz ~/important/

# Or use ZIP
zip -r backup.zip ~/important/
```

**Step 2: Embed public key**
```bash
python3 key-embed-file.py embed backup.zip public.asc

# Output: backup_with_key.zip
```

**Step 3: Store securely**
```bash
# Copy ke cloud, external drive, etc
cp backup_with_key.zip /media/external/

# File tetap berfungsi normal:
unzip backup_with_key.zip
# Extract normally, akan dapat backup.zip + public.asc di dalamnya
```

**Step 4: Later, restore & verify**
```bash
# Extract zip
unzip backup_with_key.zip

# Get both:
# - backup.zip (original backup)
# - public.asc (public key untuk verify)

# Optional: verify dengan signature
gpg --verify backup.zip.sig
```

---

### Skenario 4: Code Repository Distribution

**Step 1: Prepare code**
```bash
# Package code
tar czf myproject.tar.gz src/
```

**Step 2: Embed your public key**
```bash
python3 key-embed-file.py embed myproject.tar.gz public.asc

# Output: myproject_with_key.tar.gz
```

**Step 3: Share dengan users**
```bash
# Upload ke GitHub, website, etc
# Users dapat file dengan built-in public key

# User instructions:
# 1. Extract: tar xzf myproject_with_key.tar.gz
# 2. Verify files
# 3. Get public key dari archive (di-embed)
# 4. Verify future updates dgn key tersebut
```

---

### Skenario 5: Batch Embed Multiple Files

**Create batch script:**
```bash
#!/bin/bash
# batch_embed.sh

KEY_FILE="$1"
OUTPUT_DIR="${2:-.}"

if [ $# -lt 1 ]; then
    echo "Usage: $0 <key-file> [output-dir]"
    exit 1
fi

echo "Batch embedding key into files..."
echo "Key: $KEY_FILE"
echo "Output: $OUTPUT_DIR"
echo

# Embed key ke semua file
for file in *.{mp4,mp3,pdf,docx,txt,zip}; do
    [ -f "$file" ] || continue
    
    echo -n "Processing: $file ... "
    
    if python3 key-embed-file.py embed "$file" "$KEY_FILE" -o "$OUTPUT_DIR/${file%.}__with_key.${file##*.}" --verify &>/dev/null; then
        echo "✓ OK"
    else
        echo "✗ FAILED"
    fi
done

echo "Done!"
ls -lh "$OUTPUT_DIR"/*__with_key*
```

**Run:**

```bash
chmod +x batch_embed.sh
./batch_embed.sh public.asc ./embedded_files/
```

---

## 🔍 Troubleshooting

### Error: "File not found"
```bash
# Make sure file exists
ls -la filename

# Use absolute path
python3 key-embed-file.py embed /full/path/to/file.mp4 public.asc
```

### Error: "Unsupported file format"
```bash
# Check if format is supported
python3 key-embed-file.py info yourfile

# Supported formats:
# Audio: mp3, m4a, wav, aiff, flac, ogg, opus, wma, aac
# Video: mp4, mkv, m4v, avi, mov, webm, ts, m2ts, flv, 3gp
# Document: pdf, txt, md, docx, doc, odt, rtf
# Image: jpg, jpeg, png, ico, svg, gif, bmp, tiff, webp
# Code: sh, pl, rb, php, py, csv, vcf, list, text, conf, yaml, ini, sql, json, xml, html, js, css
# Archive: zip, iso, tar, gz, 7z, rar
```

### Error: "Key file doesn't contain valid PGP key"
```bash
# Verify key file content
head public.asc
# Should show: -----BEGIN PGP PUBLIC KEY BLOCK-----

# Or convert from GPG format
python3 key-embed-file.py convert public.gpg --to asc

# Then try again
python3 key-embed-file.py embed file.mp4 public.asc
```

### Video file won't play after embedding
```bash
# This is rare with append method, but test:
python3 key-embed-file.py extract video_with_key.mp4 -o extracted_key.asc

# Try different method (ZIP):
python3 key-embed-file.py embed video.mp4 public.asc --method zip

# Or verify file integrity
ffmpeg -v error -i video_with_key.mp4 -f null -
```

### Can't extract key from file
```bash
# Verify key exists in file
python3 key-embed-file.py info file_with_key

# Try with different method
python3 key-embed-file.py extract file_with_key.zip -o key.asc

# Search manually
grep -a "-----BEGIN PGP" file_with_key.mp4
```

---

## 📊 Supported File Types & Methods

### Append Method (Recommended)
✅ Works for: All file types
✅ File playable: Yes (for audio/video/image)
✅ Easy extraction: Yes
```bash
python3 key-embed-file.py embed file.mp4 public.asc
```

### ZIP Method
✅ Best for: Archives, multiple files
✅ File playable: Need to extract first
✅ Easy extraction: Yes
```bash
python3 key-embed-file.py embed backup.zip public.asc --method zip
```

### DOCX Method
✅ Best for: DOCX documents
✅ File playable: Yes
✅ Easy extraction: Yes
```bash
python3 key-embed-file.py embed document.docx public.asc --method docx
```

---

## 🎯 Best Practices

### 1. Always use ASCII format (.asc)
```bash
# Good
python3 key-embed-file.py embed file.mp4 public.asc

# Not recommended (binary)
python3 key-embed-file.py embed file.mp4 public.gpg  # Will auto-convert
```

### 2. Verify before sharing
```bash
python3 key-embed-file.py embed file.mp4 public.asc --verify
```

### 3. Keep originals
```bash
# Original file tetap intact
# Output: file_with_key.mp4 (baru)
```

### 4. Test extraction
```bash
# Test bisa extract key dari embedded file
python3 key-embed-file.py extract file_with_key.mp4 --test

# Verify extracted key is valid
gpg --import extracted_key.asc
```

### 5. Document the process
```bash
# Add comment/notes
echo "Sender: John Doe" > INSTRUCTIONS.txt
echo "Key embedded in: video_with_key.mp4" >> INSTRUCTIONS.txt
echo "To extract: python3 key-embed-file.py extract video_with_key.mp4" >> INSTRUCTIONS.txt

# Include instructions with shared file
```

---

## 📝 Batch Processing Example

```bash
#!/bin/bash
# Archive and embed key for multiple projects

PROJECTS=(project1 project2 project3)
KEY_FILE="company_public.asc"
OUTPUT_DIR="secure_distribution"

mkdir -p "$OUTPUT_DIR"

for project in "${PROJECTS[@]}"; do
    echo "Processing: $project"
    
    # Create archive
    tar czf "${project}.tar.gz" "${project}/"
    
    # Embed key
    python3 key-embed-file.py embed "${project}.tar.gz" "$KEY_FILE" \
        -o "$OUTPUT_DIR/${project}_signed.tar.gz"
    
    # Verify
    python3 key-embed-file.py info "$OUTPUT_DIR/${project}_signed.tar.gz"
done

echo "All done! Files ready in: $OUTPUT_DIR"
```

---

## 🔗 Integration dengan GPG Workflow

```bash
# Complete workflow

# 1. Encrypt file dengan private key
gpg --symmetric --cipher-algo AES256 video.mp4

# 2. Embed public key
python3 key-embed-file.py embed video.mp4.gpg public.asc -o video.mp4.gpg__shared

# 3. Share: video.mp4.gpg__shared
# Recipient bisa:

# 4. Extract key
python3 key-embed-file.py extract video.mp4.gpg__shared -o sender_key.asc

# 5. Import key
gpg --import sender_key.asc

# 6. Decrypt file
gpg --decrypt video.mp4.gpg > video.mp4
```

---

**Happy secure sharing! 🔐**

##### *Follow Me :*

- [Twitt-X](https://x.com/ALIF101XL)
- [Instagram](https://instagram.com/alif101xl)
- [Facebook](https://facebook.com/ALIF101XL)
- [TikTok](https://tiktok.com/@alif101xl)
- [GitHub Pages](https://alif101xl.github.io)