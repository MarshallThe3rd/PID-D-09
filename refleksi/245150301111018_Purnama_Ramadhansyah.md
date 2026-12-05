# Refleksi - Purnama Ramadhansyah (NIM: 245150301111018)

## 1. Kontribusi saya

Saya berkontribusi pada perancangan logika pengolahan data dan sistem irigasi sesuai pembagian pada rencana awal (25 tiket), di mana saya mendapatkan bagian untuk `TICKET-003` terkait penyusunan kontrak perhitungan evapotranspirasi FAO-56 beserta catatan verifikasinya (`feature/TICKET-003-fao56-calculation`), `TICKET-004` terkait draf kebijakan urutan waktu event (`feature/TICKET-004-event-time-ordering`), serta `TICKET-013` hingga `TICKET-017` yang mencakup pemrosesan data *streaming*, perhitungan evapotranspirasi, *water balance*, dan siklus rekomendasi irigasi, sekaligus turut menyiapkan data peserta pada `README.md`.

Setelah proyek beralih ke sistem versi ringkas sebagai implementasi final, saya menyesuaikan peran pada tahap akhir dengan menyusun `slides.pdf` (12 slide *landscape* yang menekankan *workflow* sistem end-to-end berdasarkan dokumentasi dan aset yang ada) serta melengkapi refleksi akhir ini dengan bantuan AI untuk merapikan draf dan struktur, sambil tetap memeriksa kesesuaian hasilnya dengan spesifikasi proyek.

## 2. Kendala yang dihadapi

Kendala utama yang saya hadapi adalah beberapa keputusan teknis pada rancangan awal belum sepenuhnya final dan masih menunggu kesepakatan bersama, terutama terkait kontrak perhitungan, toleransi, dan kebijakan urutan waktu event. Akibatnya, kelanjutan komponen pada jalur `TICKET-013`–`TICKET-017` tidak dapat langsung diselesaikan ke tahap implementasi penuh sebelum keputusan desainnya tuntas.

Selain itu, cakupan rencana awal (25 tiket) cukup luas untuk waktu yang tersedia sehingga tim memutuskan beralih ke versi sistem ringkas. Pada tahap akhir, saya juga mengalami penyesuaian alur penyusunan slide agar lebih menonjolkan *workflow* sistem serta perlu memastikan kebersihan file dan status Git sebelum melakukan *commit* dan *push*.

## 3. Pembelajaran dan Evaluasi

Dari pengerjaan proyek ini, saya belajar bahwa perancangan logika data dan irigasi membutuhkan penetapan keputusan teknis yang jelas, pembagian prioritas, dan ruang lingkup yang realistis agar komponen inti bisa segera berjalan dan teruji.

Saya juga memahami pentingnya menyederhanakan alur kerja ketika cakupan terlalu besar, serta lebih teliti memeriksa status file di Git sebelum *commit* agar perubahan tetap rapi dan tidak tertukar. Untuk proyek berikutnya, saya akan lebih memprioritaskan target yang langsung menopang implementasi, memperjelas asumsi sejak awal, dan memastikan seluruh dokumen maupun presentasi selaras dengan sistem akhir.

## 4. Penggunaan AI

Saya menggunakan AI (seperti GitHub Copilot dan asisten AI) sebagai alat bantu untuk memahami konsep evapotranspirasi FAO-56, mengeksplorasi draf kebijakan urutan waktu event (`TICKET-004`), membantu analisis kebutuhan pada rancangan awal (`TICKET-003`, `TICKET-004`, dan `TICKET-013`–`TICKET-017`), serta merapikan struktur teks dan draf `slides.pdf` di tahap akhir. AI digunakan sebagai pendukung proses kerja, sedangkan saya tetap memeriksa, menyesuaikan dengan spesifikasi dan data sistem proyek, serta memutuskan hasil akhirnya sendiri.