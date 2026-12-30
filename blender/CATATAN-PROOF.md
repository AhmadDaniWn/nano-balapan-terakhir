# Proof Blender NANO — BALAPAN TERAKHIR
Pipeline: Blender 5.3.1 bpy prosedural, aset dibuat sendiri, Cycles CPU 1080x1920, samples 12 adaptive + denoise, AgX.
Render terukur final: frame1 310.8s, frame2 254.3s, frame3 247.2s, frame4 176.0s, frame5 174.3s. Rata-rata 232.5s/frame.
Estimasi full 6300 frame kualitas ini: lokal 4vCPU ~407 jam (~17 hari). GitHub Actions runner 2-4 core per job, paralel matrix mis. 20 job: tetap orde hari (tiap job 6 jam batas), realistis beberapa hari + antrean, BUKAN 10-20 menit. Alternatif: turunkan resolusi/samples, Eevee (tidak jalan headless di VM ini), atau pipeline cepat background-still seperti sebelumnya.
Checklist nano2+nano3: thumbnail HP terbaca (siluet motor/polisi/IBU), tangan di stang, kaki napak, contact shadow ada, fog di belakang subjek, rim light motor hitam, lampu polisi rim+pantulan, teks JEMBATAN PELANGI & POLISI & IBU terbaca, subtitle aman (area bawah jalan kosong), motor hitam vs merah konsisten.
Gagal/kurang: wajah stylized sederhana bukan fotoreal, jari tidak detail (tangan bola), pohon blob, jembatan pendekatan bukan replika, emosi Ibu terbaca pose+HP tapi ekspresi halus terbatas, belum ada uji gerak 4-5 detik & close-up 3 detik, belum animatic suara/peta balapan.
Usulan nano3 (HP Ibu bergetar di motor, motor ditahan, ending tanpa motor) dicatat sebagai usulan, naskah Danz TIDAK diubah.
Pacing usulan nano2 (~40 shot) dicatat untuk tahap animatic, belum diterapkan ke naskah.
