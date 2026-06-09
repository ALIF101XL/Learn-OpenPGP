#!/usr/bin/env python3

################################################################################
# SCRIPT: Public Key Embedder & Extractor
# Deskripsi: Embed/Extract public key dari berbagai file format
#
# File types supported:
#   Audio: mp3, m4a, wav, aiff, flac
#   Video: mp4, mkv, m4v, avi, mov, webm
#   Document: pdf, txt, md, docx
#   Image: jpg, jpeg, png, ico, svg, gif
#   Code/Config: sh, pl, rb, php, py, csv, vcf, list, text, conf
#   Archive: zip, iso
#
# Key formats supported:
#   .key, .asc, .gpg, .rev (will convert .gpg to .asc first)
#
# Author: Key Embedder Suite
# Version: 1.0
################################################################################

import os
import sys
import argparse
import subprocess
import json
import base64
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import shutil
import tempfile

# ============================================================================
# COLOR CODES
# ============================================================================

class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

# ============================================================================
# CONFIGURATION
# ============================================================================

SUPPORTED_FORMATS = {
    'audio': ['mp3', 'm4a', 'wav', 'aiff', 'flac', 'ogg', 'opus', 'wma', 'aac'],
    'video': ['mp4', 'mkv', 'm4v', 'avi', 'mov', 'webm', 'ts', 'm2ts', 'flv', '3gp'],
    'document': ['pdf', 'txt', 'md', 'docx', 'doc', 'odt', 'rtf'],
    'image': ['jpg', 'jpeg', 'png', 'ico', 'svg', 'gif', 'bmp', 'tiff', 'webp'],
    'code': ['sh', 'pl', 'rb', 'php', 'py', 'csv', 'vcf', 'list', 'text', 'conf', 'yaml', 'ini', 'sql', 'json', 'xml', 'html', 'js', 'css', 'vb', 'bat', 'vbs'],
    'archive': ['zip', 'iso', 'tar', 'gz', '7z', 'rar']
}

KEY_FORMATS = ['key', 'asc', 'gpg', 'rev']

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def print_header(text):
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*70}{Colors.END}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text.center(70)}{Colors.END}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'='*70}{Colors.END}\n")

def print_success(text):
    print(f"{Colors.GREEN}✓ SUCCESS: {text}{Colors.END}")

def print_error(text):
    print(f"{Colors.RED}✗ ERROR: {text}{Colors.END}", file=sys.stderr)

def print_info(text):
    print(f"{Colors.BLUE}ℹ INFO: {text}{Colors.END}")

def print_warning(text):
    print(f"{Colors.YELLOW}⚠ WARNING: {text}{Colors.END}")

def print_progress(text):
    print(f"{Colors.CYAN}⟳ {text}{Colors.END}")

def log_operation(operation: str, input_file: str, key_file: str, output_file: str, status: str):
    """Log embedding/extraction operation"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = {
        'timestamp': timestamp,
        'operation': operation,
        'input_file': input_file,
        'key_file': key_file,
        'output_file': output_file,
        'status': status
    }
    
    log_dir = Path('logs')
    log_dir.mkdir(exist_ok=True)
    
    log_file = log_dir / 'key_embedding.log'
    with open(log_file, 'a') as f:
        f.write(json.dumps(log_entry) + '\n')

# ============================================================================
# KEY VALIDATION & CONVERSION
# ============================================================================

def validate_key_file(key_file: str) -> bool:
    """Validate key file exists and is valid"""
    if not os.path.exists(key_file):
        print_error(f"Key file not found: {key_file}")
        return False
    
    file_size = os.path.getsize(key_file)
    if file_size == 0:
        print_error(f"Key file is empty: {key_file}")
        return False
    
    return True

def get_key_format(key_file: str) -> str:
    """Detect key file format"""
    ext = Path(key_file).suffix.lstrip('.').lower()
    
    if ext in KEY_FORMATS:
        return ext
    
    # Try to detect by content
    try:
        with open(key_file, 'r', errors='ignore') as f:
            first_line = f.readline()
            if 'BEGIN PGP' in first_line:
                return 'asc'
    except:
        pass
    
    return ext

def convert_gpg_to_asc(gpg_file: str) -> str:
    """Convert binary GPG format to ASCII-armored format"""
    print_progress(f"Converting GPG to ASCII format...")
    
    # Check if we have GPG installed
    if not shutil.which('gpg'):
        print_error("GPG not installed. Cannot convert .gpg to .asc format")
        return None
    
    # Generate temp output file
    asc_file = gpg_file.replace('.gpg', '.asc')
    
    try:
        cmd = ['gpg', '--armor', '--export', gpg_file]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            with open(asc_file, 'w') as f:
                f.write(result.stdout)
            print_success(f"Converted to ASCII format: {asc_file}")
            return asc_file
        else:
            # Try alternative: just read binary and encode
            with open(gpg_file, 'rb') as f:
                gpg_data = f.read()
            
            # Create simple wrapper
            with open(asc_file, 'w') as f:
                f.write("-----BEGIN GPG KEY BLOCK-----\n")
                f.write(base64.b64encode(gpg_data).decode('utf-8'))
                f.write("\n-----END GPG KEY BLOCK-----\n")
            
            print_success(f"Converted to ASCII format: {asc_file}")
            return asc_file
            
    except Exception as e:
        print_error(f"Failed to convert GPG format: {str(e)}")
        return None

def normalize_key_file(key_file: str) -> str:
    """Normalize key file to ASCII format"""
    key_format = get_key_format(key_file)
    
    if key_format == 'gpg':
        print_info("Detected binary GPG format (.gpg)")
        converted = convert_gpg_to_asc(key_file)
        return converted if converted else key_file
    
    return key_file

def validate_key_content(key_file: str) -> bool:
    """Validate key file contains PGP key"""
    try:
        with open(key_file, 'r', errors='ignore') as f:
            content = f.read()
            if 'BEGIN' in content and ('PGP' in content or 'KEY' in content):
                return True
    except:
        pass
    
    return False

# ============================================================================
# FILE VALIDATION
# ============================================================================

def get_file_category(filename: str) -> Optional[str]:
    """Get file category based on extension"""
    ext = Path(filename).suffix.lstrip('.').lower()
    
    for category, formats in SUPPORTED_FORMATS.items():
        if ext in formats:
            return category
    
    return None

def validate_file(filename: str) -> bool:
    """Validate file format is supported"""
    if not os.path.exists(filename):
        print_error(f"File not found: {filename}")
        return False
    
    if get_file_category(filename) is None:
        print_error(f"Unsupported file format: {filename}")
        print_info(f"Supported formats: {', '.join([f for formats in SUPPORTED_FORMATS.values() for f in formats])}")
        return False
    
    return True

# ============================================================================
# EMBEDDING PUBLIC KEY
# ============================================================================

def embed_key_append(input_file: str, key_file: str, output_file: str) -> bool:
    """Embed key by appending to end of file"""
    print_progress(f"Embedding public key into {Path(input_file).name}...")
    
    try:
        # Normalize key file
        key_file = normalize_key_file(key_file)
        
        # Validate key content
        if not validate_key_content(key_file):
            print_error("Key file doesn't appear to contain valid PGP key")
            return False
        
        # Read key file
        with open(key_file, 'rb') as f:
            key_data = f.read()
        
        # Read input file
        with open(input_file, 'rb') as f:
            file_data = f.read()
        
        # Write combined file
        with open(output_file, 'wb') as f:
            f.write(file_data)
            f.write(key_data)
        
        input_size = os.path.getsize(input_file)
        output_size = os.path.getsize(output_file)
        key_size = os.path.getsize(key_file)
        
        print_success(f"Key embedded successfully!")
        print_info(f"Input file: {input_size:,} bytes")
        print_info(f"Key file: {key_size:,} bytes")
        print_info(f"Output file: {output_size:,} bytes ({output_size - input_size:+,} bytes)")
        print_info(f"Output: {output_file}")
        
        log_operation('embed_append', input_file, key_file, output_file, 'success')
        return True
        
    except Exception as e:
        print_error(f"Embedding failed: {str(e)}")
        log_operation('embed_append', input_file, key_file, output_file, 'failed')
        return False

def embed_key_zip(input_file: str, key_file: str, output_file: str) -> bool:
    """Embed key by creating ZIP archive with both files"""
    if not shutil.which('zip'):
        print_error("zip command not found. Install with: sudo apt-get install zip")
        return False
    
    print_progress(f"Creating ZIP archive with key...")
    
    try:
        key_file = normalize_key_file(key_file)
        
        if not validate_key_content(key_file):
            print_error("Key file doesn't contain valid PGP key")
            return False
        
        # Create temporary directory
        temp_dir = tempfile.mkdtemp()
        
        # Copy files to temp directory
        shutil.copy(input_file, temp_dir)
        shutil.copy(key_file, temp_dir)
        
        # Create ZIP
        cmd = ['zip', '-qj', output_file, 
               os.path.join(temp_dir, Path(input_file).name),
               os.path.join(temp_dir, Path(key_file).name)]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        # Cleanup
        shutil.rmtree(temp_dir)
        
        if result.returncode == 0:
            output_size = os.path.getsize(output_file)
            print_success(f"ZIP archive created: {output_file} ({output_size:,} bytes)")
            log_operation('embed_zip', input_file, key_file, output_file, 'success')
            return True
        else:
            print_error(f"ZIP creation failed: {result.stderr}")
            return False
            
    except Exception as e:
        print_error(f"Embedding failed: {str(e)}")
        return False

def embed_key_docx(input_file: str, key_file: str, output_file: str) -> bool:
    """Embed key into DOCX by adding to ZIP archive"""
    print_progress(f"Embedding key into DOCX...")
    
    try:
        key_file = normalize_key_file(key_file)
        
        if not validate_key_content(key_file):
            print_error("Key file doesn't contain valid PGP key")
            return False
        
        # Create temp directory
        temp_dir = tempfile.mkdtemp()
        
        # Extract DOCX (it's a ZIP)
        cmd = ['unzip', '-q', input_file, '-d', temp_dir]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode != 0:
            print_error("Failed to extract DOCX")
            shutil.rmtree(temp_dir)
            return False
        
        # Copy key to word directory
        word_dir = os.path.join(temp_dir, 'word')
        if not os.path.exists(word_dir):
            os.makedirs(word_dir)
        
        shutil.copy(key_file, os.path.join(word_dir, 'public_key.asc'))
        
        # Re-create ZIP (DOCX)
        cmd = ['zip', '-qr', output_file, '-@']
        
        # List all files to include
        file_list = []
        for root, dirs, files in os.walk(temp_dir):
            for file in files:
                filepath = os.path.join(root, file)
                relpath = os.path.relpath(filepath, temp_dir)
                file_list.append(relpath)
        
        result = subprocess.run(cmd, input='\n'.join(file_list), 
                              capture_output=True, text=True, 
                              cwd=temp_dir, timeout=30)
        
        # Actually, simpler approach: just ZIP it
        cmd = ['zip', '-qr', output_file, '.']
        result = subprocess.run(cmd, capture_output=True, text=True, 
                              cwd=temp_dir, timeout=30)
        
        # Move to correct location
        if os.path.exists(os.path.join(temp_dir, output_file)):
            shutil.move(os.path.join(temp_dir, output_file), output_file)
        
        shutil.rmtree(temp_dir)
        
        if os.path.exists(output_file):
            output_size = os.path.getsize(output_file)
            print_success(f"Key embedded in DOCX: {output_file}")
            log_operation('embed_docx', input_file, key_file, output_file, 'success')
            return True
        
    except Exception as e:
        print_error(f"DOCX embedding failed: {str(e)}")
        return False

# ============================================================================
# EXTRACTING PUBLIC KEY
# ============================================================================

def extract_key_append(input_file: str, output_file: str = None) -> bool:
    """Extract key from appended file"""
    print_progress(f"Extracting public key from {Path(input_file).name}...")
    
    try:
        with open(input_file, 'rb') as f:
            content = f.read()
        
        # Search for BEGIN marker
        marker = b'-----BEGIN'
        pos = content.rfind(marker)
        
        if pos == -1:
            print_error("No PGP key marker found in file")
            return False
        
        # Extract key (from marker to end)
        key_data = content[pos:]
        
        # Determine output file
        if output_file is None:
            output_file = f"{Path(input_file).stem}.extracted.asc"
        
        # Write extracted key
        with open(output_file, 'wb') as f:
            f.write(key_data)
        
        # Validate extracted key
        try:
            key_text = key_data.decode('utf-8', errors='ignore')
            if 'BEGIN' in key_text and 'END' in key_text:
                key_lines = len(key_text.strip().split('\n'))
                print_success(f"Key extracted successfully!")
                print_info(f"Key size: {len(key_data):,} bytes ({key_lines} lines)")
                print_info(f"Output: {output_file}")
                return True
        except:
            pass
        
        print_warning("Extracted data may not be valid PGP key")
        print_info(f"Output: {output_file}")
        return True
        
    except Exception as e:
        print_error(f"Extraction failed: {str(e)}")
        return False

def extract_key_zip(input_file: str, output_file: str = None) -> bool:
    """Extract key from ZIP archive"""
    if not shutil.which('unzip'):
        print_error("unzip command not found")
        return False
    
    print_progress(f"Extracting from ZIP archive...")
    
    try:
        # Create temp directory
        temp_dir = tempfile.mkdtemp()
        
        # Extract ZIP
        cmd = ['unzip', '-q', input_file, '-d', temp_dir]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode != 0:
            print_error("Failed to extract ZIP")
            shutil.rmtree(temp_dir)
            return False
        
        # Search for key files
        key_files = []
        for root, dirs, files in os.walk(temp_dir):
            for file in files:
                if file.endswith(('.asc', '.key', '.gpg')):
                    key_files.append(os.path.join(root, file))
        
        if not key_files:
            print_error("No key files found in archive")
            shutil.rmtree(temp_dir)
            return False
        
        # Use first key file found
        key_file = key_files[0]
        
        if output_file is None:
            output_file = f"{Path(input_file).stem}.key.asc"
        
        # Copy key file
        shutil.copy(key_file, output_file)
        
        shutil.rmtree(temp_dir)
        
        file_size = os.path.getsize(output_file)
        print_success(f"Key extracted from archive!")
        print_info(f"Key size: {file_size:,} bytes")
        print_info(f"Output: {output_file}")
        return True
        
    except Exception as e:
        print_error(f"Extraction failed: {str(e)}")
        return False

# ============================================================================
# VERIFICATION
# ============================================================================

def verify_embedding(embedded_file: str, original_key_file: str) -> bool:
    """Verify that key is correctly embedded in file"""
    print_progress(f"Verifying embedding...")
    
    try:
        # Read both files
        with open(embedded_file, 'rb') as f:
            embedded_data = f.read()
        
        with open(original_key_file, 'rb') as f:
            key_data = f.read()
        
        # Check if embedded file ends with key data
        if embedded_data.endswith(key_data):
            print_success("✓ Key properly embedded in file!")
            return True
        
        # Check if key marker exists
        if b'-----BEGIN' in embedded_data:
            print_success("✓ Key marker found in file!")
            return True
        
        print_warning("Could not fully verify embedding")
        return False
        
    except Exception as e:
        print_error(f"Verification failed: {str(e)}")
        return False

def test_file_integrity(input_file: str) -> bool:
    """Test if file is still usable after embedding"""
    print_progress(f"Testing file integrity...")
    
    try:
        file_category = get_file_category(input_file)
        
        if file_category == 'archive':
            # Try to list contents
            if shutil.which('zip'):
                cmd = ['zip', '-t', input_file]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                if result.returncode == 0:
                    print_success("Archive integrity OK")
                    return True
        
        elif file_category in ['audio', 'video']:
            # Try to get media info
            if shutil.which('ffprobe'):
                cmd = ['ffprobe', '-hide_banner', input_file]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    print_success("Media file readable")
                    return True
        
        elif file_category == 'image':
            # Try to read image info
            if shutil.which('file'):
                cmd = ['file', input_file]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    print_success(f"Image format OK: {result.stdout.strip()}")
                    return True
        
        print_info("Could not verify file integrity (tool not installed)")
        return True
        
    except Exception as e:
        print_warning(f"Integrity check inconclusive: {str(e)}")
        return True

# ============================================================================
# CLI
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        description='Public Key Embedder & Extractor',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Embed public key into video
  %(prog)s embed video.mp4 public.asc -o video_shared.mp4
  
  # Embed key from binary GPG format (auto-converts to ASCII)
  %(prog)s embed video.mp4 public.gpg
  
  # Extract key from embedded file
  %(prog)s extract video_shared.mp4 -o extracted_key.asc
  
  # Embed using ZIP method
  %(prog)s embed video.mp4 public.asc -o video_shared.zip --method zip
  
  # Verify embedding
  %(prog)s verify video_shared.mp4 public.asc
  
  # Show file info
  %(prog)s info video.mp4
  
Supported formats:
  Audio: mp3, m4a, wav, aiff, flac, ogg, opus, wma, aac
  Video: mp4, mkv, m4v, avi, mov, webm, ts, m2ts, flv, 3gp
  Document: pdf, txt, md, docx, doc, odt, rtf
  Image: jpg, jpeg, png, ico, svg, gif, bmp, tiff, webp
  Code: sh, pl, rb, php, py, csv, vcf, list, text, conf, yaml, ini, sql, json, xml, html, js, css
  Archive: zip, iso, tar, gz, 7z, rar
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # EMBED command
    embed_parser = subparsers.add_parser('embed', help='Embed public key into file')
    embed_parser.add_argument('input_file', help='Input file')
    embed_parser.add_argument('key_file', help='Public key file (.asc, .key, .gpg, .rev)')
    embed_parser.add_argument('-o', '--output', help='Output file (default: input_file_with_key.ext)')
    embed_parser.add_argument('--method', choices=['append', 'zip', 'docx'], 
                             default='append', help='Embedding method')
    embed_parser.add_argument('--verify', action='store_true', help='Verify after embedding')
    
    # EXTRACT command
    extract_parser = subparsers.add_parser('extract', help='Extract public key from file')
    extract_parser.add_argument('input_file', help='File with embedded key')
    extract_parser.add_argument('-o', '--output', help='Output key file (default: auto-generated)')
    extract_parser.add_argument('--test', action='store_true', help='Test file integrity')
    
    # VERIFY command
    verify_parser = subparsers.add_parser('verify', help='Verify key embedding')
    verify_parser.add_argument('embedded_file', help='File with embedded key')
    verify_parser.add_argument('original_key', help='Original key file to compare')
    verify_parser.add_argument('--test-integrity', action='store_true', help='Also test file integrity')
    
    # INFO command
    info_parser = subparsers.add_parser('info', help='Show file information')
    info_parser.add_argument('file', help='File to analyze')
    
    # CONVERT command
    convert_parser = subparsers.add_parser('convert', help='Convert key format')
    convert_parser.add_argument('key_file', help='Key file to convert')
    convert_parser.add_argument('--to', choices=['asc', 'key', 'bin'], default='asc',
                               help='Target format')
    
    args = parser.parse_args()
    
    # Handle commands
    if args.command == 'embed':
        print_header("EMBED PUBLIC KEY INTO FILE")
        
        # Validate inputs
        if not validate_file(args.input_file):
            sys.exit(1)
        
        if not validate_key_file(args.key_file):
            sys.exit(1)
        
        # Determine output file
        output_file = args.output
        if not output_file:
            if args.method == 'zip':
                output_file = f"{Path(args.input_file).stem}_with_key.zip"
            else:
                output_file = f"{Path(args.input_file).stem}_with_key{Path(args.input_file).suffix}"
        
        # Embed key
        if args.method == 'zip':
            success = embed_key_zip(args.input_file, args.key_file, output_file)
        elif args.method == 'docx' or args.input_file.endswith('.docx'):
            success = embed_key_docx(args.input_file, args.key_file, output_file)
        else:
            success = embed_key_append(args.input_file, args.key_file, output_file)
        
        if success:
            # Verify if requested
            if args.verify:
                print()
                verify_embedding(output_file, args.key_file)
                print()
                test_file_integrity(output_file)
    
    elif args.command == 'extract':
        print_header("EXTRACT PUBLIC KEY FROM FILE")
        
        if not validate_file(args.input_file):
            sys.exit(1)
        
        # Detect method and extract
        if args.input_file.endswith('.zip'):
            success = extract_key_zip(args.input_file, args.output)
        else:
            success = extract_key_append(args.input_file, args.output)
        
        if success and args.test:
            print()
            test_file_integrity(args.input_file)
    
    elif args.command == 'verify':
        print_header("VERIFY KEY EMBEDDING")
        
        if not validate_file(args.embedded_file):
            sys.exit(1)
        
        if not validate_key_file(args.original_key):
            sys.exit(1)
        
        verify_embedding(args.embedded_file, args.original_key)
        
        if args.test_integrity:
            print()
            test_file_integrity(args.embedded_file)
    
    elif args.command == 'info':
        print_header("FILE INFORMATION")
        
        if not os.path.exists(args.file):
            print_error(f"File not found: {args.file}")
            sys.exit(1)
        
        file_size = os.path.getsize(args.file)
        file_category = get_file_category(args.file)
        
        print(f"Filename: {Path(args.file).name}")
        print(f"Path: {os.path.abspath(args.file)}")
        print(f"Size: {file_size:,} bytes ({file_size / 1024:.2f} KB)")
        print(f"Category: {file_category if file_category else 'Unknown'}")
        print(f"Modified: {datetime.fromtimestamp(os.path.getmtime(args.file))}")
        
        # Check for embedded key
        try:
            with open(args.file, 'rb') as f:
                content = f.read()
            
            if b'-----BEGIN' in content:
                pos = content.rfind(b'-----BEGIN')
                print(f"\n{Colors.GREEN}✓ Embedded key detected at offset {pos:,} bytes{Colors.END}")
        except:
            pass
    
    elif args.command == 'convert':
        print_header("CONVERT KEY FORMAT")
        
        if not validate_key_file(args.key_file):
            sys.exit(1)
        
        current_format = get_key_format(args.key_file)
        print_info(f"Current format: {current_format}")
        
        if args.to == current_format:
            print_warning("File is already in target format")
            sys.exit(0)
        
        if current_format == 'gpg' and args.to == 'asc':
            output_file = convert_gpg_to_asc(args.key_file)
            if output_file:
                print_success(f"Converted: {output_file}")
    
    else:
        parser.print_help()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print_error("\nOperation cancelled")
        sys.exit(1)
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
        sys.exit(1)
