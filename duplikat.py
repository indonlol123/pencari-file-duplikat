#!/usr/bin/env python3
"""Pencari File Duplikat.

Memindai sebuah folder (rekursif) dan menemukan file yang isinya sama persis.
Dua file dianggap duplikat kalau ukuran dan hash SHA-256-nya sama.

Cara pakai:
    python duplikat.py <folder> [opsi]

Contoh:
    python duplikat.py ~/Unduhan
    python duplikat.py ~/Foto --ekstensi jpg png
    python duplikat.py ~/Dokumen --hapus
    python duplikat.py ~/Musik --min-size 1048576

Hanya memakai pustaka standar Python, jadi tidak perlu instal apa pun.
"""

import argparse
import hashlib
import os
import sys
from collections import defaultdict


def hitung_hash(path, ukuran_chunk=1024 * 1024):
    """Hitung hash SHA-256 dari isi file, dibaca per potongan supaya hemat RAM."""
    sha = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            potongan = f.read(ukuran_chunk)
            if not potongan:
                break
            sha.update(potongan)
    return sha.hexdigest()


def kumpulkan_file(folder, ekstensi=None, min_size=1):
    """Kumpulkan semua file di folder (rekursif), dikelompokkan menurut ukuran.

    Hanya file dengan ukuran sama yang mungkin duplikat, jadi pengelompokan
    ini menghemat waktu: file yang ukurannya unik langsung dilewati tanpa
    perlu dihitung hash-nya.
    """
    per_ukuran = defaultdict(list)
    for akar, _dirs, nama_file in os.walk(folder):
        for nama in nama_file:
            path = os.path.join(akar, nama)
            if ekstensi:
                akhiran = os.path.splitext(nama)[1].lstrip(".").lower()
                if akhiran not in ekstensi:
                    continue
            try:
                ukuran = os.path.getsize(path)
            except OSError:
                continue
            if ukuran < min_size:
                continue
            per_ukuran[ukuran].append(path)
    return per_ukuran


def cari_duplikat(folder, ekstensi=None, min_size=1):
    """Kembalikan daftar grup duplikat; tiap grup berisi path file yang sama isinya."""
    per_ukuran = kumpulkan_file(folder, ekstensi, min_size)
    per_hash = defaultdict(list)
    for ukuran, daftar_path in per_ukuran.items():
        if len(daftar_path) < 2:
            continue
        for path in daftar_path:
            try:
                per_hash[(ukuran, hitung_hash(path))].append(path)
            except OSError as e:
                print(f"  ! Tidak bisa dibaca, dilewati: {path} ({e})", file=sys.stderr)
    return [sorted(grup) for grup in per_hash.values() if len(grup) > 1]


def format_ukuran(jumlah_byte):
    """Format ukuran byte jadi satuan yang mudah dibaca manusia."""
    for satuan in ("B", "KB", "MB", "GB"):
        if jumlah_byte < 1024:
            return f"{jumlah_byte:.1f} {satuan}" if satuan != "B" else f"{jumlah_byte} B"
        jumlah_byte /= 1024
    return f"{jumlah_byte:.1f} TB"


def tampilkan_laporan(grup_duplikat):
    """Tampilkan hasil pemindaian dan kembalikan total ruang yang terbuang."""
    if not grup_duplikat:
        print("Tidak ada file duplikat yang ditemukan.")
        return 0

    total_file = sum(len(g) for g in grup_duplikat)
    ruang_terbuang = 0
    print(f"Ditemukan {len(grup_duplikat)} grup duplikat ({total_file} file):\n")
    for i, grup in enumerate(grup_duplikat, 1):
        ukuran = os.path.getsize(grup[0])
        ruang_terbuang += ukuran * (len(grup) - 1)
        print(f"Grup {i} — {len(grup)} salinan, masing-masing {format_ukuran(ukuran)}:")
        for path in grup:
            print(f"  - {path}")
        print()
    print(f"Ruang yang bisa dihemat: {format_ukuran(ruang_terbuang)}")
    return ruang_terbuang


def hapus_duplikat(grup_duplikat):
    """Hapus salinan duplikat (simpan satu file per grup) setelah konfirmasi."""
    korban = [p for grup in grup_duplikat for p in grup[1:]]
    if not korban:
        return
    print(f"\nAkan menghapus {len(korban)} salinan (satu file per grup tetap disimpan).")
    jawaban = input("Lanjutkan? Ketik 'ya' untuk menghapus: ").strip().lower()
    if jawaban != "ya":
        print("Dibatalkan, tidak ada file yang dihapus.")
        return
    berhasil = 0
    for path in korban:
        try:
            os.remove(path)
            berhasil += 1
        except OSError as e:
            print(f"  ! Gagal menghapus {path}: {e}", file=sys.stderr)
    print(f"Selesai: {berhasil} file duplikat dihapus.")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Cari file duplikat di sebuah folder berdasarkan isi (ukuran + hash SHA-256)."
    )
    parser.add_argument("folder", help="Folder yang dipindai (dicari sampai ke subfolder).")
    parser.add_argument(
        "--ekstensi", nargs="+", metavar="EXT",
        help="Hanya periksa ekstensi tertentu, contoh: --ekstensi jpg png mp4",
    )
    parser.add_argument(
        "--min-size", type=int, default=1, metavar="BYTE",
        help="Abaikan file yang lebih kecil dari ukuran ini (byte). Default: 1.",
    )
    parser.add_argument(
        "--hapus", action="store_true",
        help="Setelah laporan, tawarkan menghapus salinan duplikat (simpan satu per grup).",
    )
    args = parser.parse_args(argv)

    folder = os.path.abspath(args.folder)
    if not os.path.isdir(folder):
        print(f"Folder tidak ditemukan: {folder}", file=sys.stderr)
        return 1

    ekstensi = {e.lower().lstrip(".") for e in args.ekstensi} if args.ekstensi else None
    print(f"Memindai: {folder}")
    grup_duplikat = cari_duplikat(folder, ekstensi, args.min_size)
    tampilkan_laporan(grup_duplikat)
    if args.hapus and grup_duplikat:
        hapus_duplikat(grup_duplikat)
    return 0


if __name__ == "__main__":
    sys.exit(main())
