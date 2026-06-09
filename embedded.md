#### *embedded.py*

```
sudo apt update
sudo apt install \
python3 \
python3-pip \
exiftool \
id3v2 \
zip \
unzip
```

---

```
pkg update
pkg install \
python \
perl \
zip \
unzip
```

---

```
python3 embedded.py \
lagu.mp3 \
video.mp4 \
gambar.jpg \
arsip.zip \
dokumen.pdf \
script.py
```

---

```
Output :
public.asc
lagu.mp3
video.mp4
gambar.jpg
arsip.zip
dokumen.pdf
script.py.embedded
```

---

```
gpg --detach-sign file.ext
sha256sum file.ext > SHA256SUMS
gpg --detach-sign SHA256SUMS
```