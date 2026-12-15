# Pencari File Duplikat

CLI Python untuk menemukan file duplikat di sebuah folder — berdasarkan **isi file**, bukan cuma nama. Dua file dianggap duplikat kalau ukuran dan hash SHA-256-nya sama persis.

Berguna untuk membersihkan folder Unduhan, Foto, atau Dokumen yang isinya menumpuk dan memakan tempat tanpa disadari.

## Cara pakai

Tidak perlu instal apa pun, cukup Python 3.8+ (hanya memakai pustaka standar).

```bash
# Pindai seluruh folder (termasuk subfolder)
python duplikat.py ~/Unduhan

# Hanya periksa file gambar
python duplikat.py ~/Foto --ekstensi jpg png

# Abaikan file yang lebih kecil dari 1 MB
python duplikat.py ~/Musik --min-size 1048576

# Setelah laporan, tawarkan menghapus salinan duplikat
python duplikat.py ~/Dokumen --hapus
```

## Contoh keluaran

```
Memindai: /home/ardan/Unduhan
Ditemukan 2 grup duplikat (4 file):

Grup 1 — 2 salinan, masing-masing 1.2 MB:
  - /home/ardan/Unduhan/foto-liburan.jpg
  - /home/ardan/Unduhan/foto-liburan (1).jpg

Grup 2 — 2 salinan, masing-masing 850.0 KB:
  - /home/ardan/Unduhan/laporan.pdf
  - /home/ardan/Unduhan/Dokumen/laporan.pdf

Ruang yang bisa dihemat: 2.0 MB
```

Dengan `--hapus`, program meminta konfirmasi (ketik `ya`) lalu menghapus salinan duplikat dan **menyimpan satu file dari tiap grup** — jadi tidak ada data yang hilang seluruhnya.

## Cara kerja

1. Semua file dikumpulkan lalu dikelompokkan berdasarkan ukuran. File yang ukurannya unik langsung dilewati — hemat waktu karena tidak perlu dihitung hash-nya.
2. File yang ukurannya sama dihitung hash SHA-256-nya (dibaca per 1 MB supaya hemat RAM).
3. File dengan ukuran dan hash yang sama dilaporkan sebagai satu grup duplikat.

## Lisensi

MIT — bebas dipakai dan diubah, lihat file `LICENSE`.

## Versi Android

File Duplikat juga tersedia sebagai aplikasi Android. Unduh APK dari [GitHub Releases](https://github.com/indonlol123/pencari-file-duplikat/releases/latest), lalu pasang berkas `pencari-file-duplikat-v1.0.0.apk`. Kode sumber Android dan cara build ulang ada di folder [`android/`](android/).
