# Solver Pertidaksamaan

Aplikasi untuk menyelesaikan pertidaksamaan linear dan harga mutlak.

## Cara Menjalankan

Pastikan Python sudah terpasang. Buka terminal di folder proyek (folder yang berisi `streamlit_app.py`), lalu jalankan:

```powershell
python -m pip install -r requirements.txt
streamlit run streamlit_app.py
```

Perintah pertama menginstal Streamlit dan library lain yang dibutuhkan aplikasi. Setelah aplikasi berjalan, buka alamat yang muncul di terminal, biasanya `http://localhost:8501`.

## Format Input

Masukkan pertidaksamaan dengan variabel `x` di ruas kiri dan angka di ruas kanan. Contoh:

```text
3x-2>=4
-2x+4>0
|x-2|<3
|2x+1|>=5
```

Gunakan salah satu tanda `<`, `<=`, `>`, atau `>=`. Tanda `≤` dan `≥` juga bisa digunakan. Untuk pertidaksamaan harga mutlak, apit bentuk linear dengan tanda `|`, seperti `|x-2|<3`.
