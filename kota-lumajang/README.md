# Kota Lumajang 3D

Diorama 3D pusat Kota Lumajang dibuat prosedural dengan Blender Python:
Alun-Alun Lumajang, Masjid Agung KH Anas Mahfudz, Pendopo Arya Wiraraja,
Kantor Bupati, Jembatan Pelangi di atas Kali Asem, Plaza Lumajang,
deretan ruko, jalan-jalan utama, dan Gunung Semeru di latar belakang.

## Render di GitHub Actions
Tab **Actions → Render Kota Lumajang → Run workflow**. Hasil render
(`kota_lumajang.png` dan `kota_lumajang.blend`) tersedia sebagai artifact.

## Render di Codespaces
**Code → Codespaces → Create codespace**. Devcontainer memasang Blender
otomatis, lalu jalankan:

```bash
blender -b --factory-startup -P lumajang.py
```

## Render lokal
```bash
blender -b --factory-startup -P lumajang.py
```
