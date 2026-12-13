import streamlit as st
import os
import json
import pandas as pd
from datetime import datetime

# --- MODUL UNTUK EXCEL ---
import openpyxl

st.set_page_config(page_title="Tracker Proyek RS", page_icon="🏗️", layout="wide")

# ==========================================
# 1. PERSIAPAN FOLDER & FILE DATABASE
# ==========================================
DIR_SAAT_INI = os.path.dirname(os.path.abspath(__file__))
FILE_DATABASE = os.path.join(DIR_SAAT_INI, "database_proyek.json")

def simpan_database():
    with open(FILE_DATABASE, 'w') as f:
        json.dump({
            "tasks": st.session_state.database_tasks,
            "workers": st.session_state.database_workers
        }, f, indent=4)

def muat_database():
    if os.path.exists(FILE_DATABASE):
        try:
            with open(FILE_DATABASE, 'r') as f:
                data = json.load(f)
                if "tasks" not in data:
                    return {"tasks": data, "workers": {}}
                return data
        except:
            return {"tasks": {}, "workers": {}}
    else:
        return {"tasks": {}, "workers": {}}

if 'db_loaded' not in st.session_state:
    db = muat_database()
    st.session_state.database_tasks = db["tasks"]
    st.session_state.database_workers = db["workers"]
    st.session_state.db_loaded = True
    simpan_database()


# ==========================================
# 2. SIDEBAR (PANEL INPUT, HAPUS, & RESTORE)
# ==========================================
with st.sidebar:
    st.header("➕ Manajemen Data")

    with st.expander("1. Tambah Area Baru"):
        with st.form("form_area"):
            area_baru = st.text_input("Nama Area")
            if st.form_submit_button("Tambah Area") and area_baru:
                if area_baru not in st.session_state.database_tasks:
                    st.session_state.database_tasks[area_baru] = {}
                    simpan_database()
                    st.success("Berhasil! Refresh halaman.")

    with st.expander("2. Tambah Pekerjaan Utama"):
        if st.session_state.database_tasks:
            pilih_area_1 = st.selectbox("Pilih Area", list(st.session_state.database_tasks.keys()), key="sb_area_pek")
            with st.form("form_pekerjaan"):
                pekerjaan_baru = st.text_input("Nama Pekerjaan")
                if st.form_submit_button("Tambah Pekerjaan") and pekerjaan_baru:
                    if pekerjaan_baru not in st.session_state.database_tasks[pilih_area_1]:
                        st.session_state.database_tasks[pilih_area_1][pekerjaan_baru] = {}
                        simpan_database()
                        st.success("Berhasil! Refresh halaman.")
        else:
            st.write("Buat area dulu.")

    with st.expander("3. Tambah Printilan"):
        if st.session_state.database_tasks:
            pilih_area_2 = st.selectbox("Pilih Area", list(st.session_state.database_tasks.keys()), key="sb_area_prin")
            if st.session_state.database_tasks[pilih_area_2]:
                pilih_pekerjaan = st.selectbox("Pilih Pekerjaan", list(st.session_state.database_tasks[pilih_area_2].keys()), key="sb_pek_prin")
                with st.form("form_printilan"):
                    printilan_baru = st.text_input("Nama Printilan")
                    if st.form_submit_button("Tambah Printilan") and printilan_baru:
                        if printilan_baru not in st.session_state.database_tasks[pilih_area_2][pilih_pekerjaan]:
                            st.session_state.database_tasks[pilih_area_2][pilih_pekerjaan][printilan_baru] = 0
                            simpan_database()
                            st.success("Berhasil! Refresh halaman.")
            else:
                st.write("Buat pekerjaan dulu.")
        else:
            st.write("Buat area dulu.")

    st.divider()

    st.header("🗑️ Hapus Data")
    with st.expander("Panel Hapus Data (Hati-hati!)"):
        if st.session_state.database_tasks:
            jenis_hapus = st.radio("Apa yang ingin dihapus?", ["Area Seluruhnya", "Pekerjaan Utama", "Printilan (Checklist)"])

            if jenis_hapus == "Area Seluruhnya":
                area_hapus = st.selectbox("Pilih Area yang DIHAPUS", list(st.session_state.database_tasks.keys()), key="del_area")
                if st.button("🚨 HAPUS AREA INI"):
                    del st.session_state.database_tasks[area_hapus]
                    simpan_database()
                    st.success(f"Area {area_hapus} terhapus!")
                    st.rerun()

            elif jenis_hapus == "Pekerjaan Utama":
                area_pilih = st.selectbox("Dari Area Mana?", list(st.session_state.database_tasks.keys()), key="del_area_pek")
                if st.session_state.database_tasks[area_pilih]:
                    pek_hapus = st.selectbox("Pilih Pekerjaan", list(st.session_state.database_tasks[area_pilih].keys()), key="del_pek")
                    if st.button("🚨 HAPUS PEKERJAAN INI"):
                        del st.session_state.database_tasks[area_pilih][pek_hapus]
                        st.session_state.database_workers.pop(f"{area_pilih}_{pek_hapus}_tukang", None)
                        st.session_state.database_workers.pop(f"{area_pilih}_{pek_hapus}_peladen", None)
                        simpan_database()
                        st.success(f"Pekerjaan {pek_hapus} terhapus!")
                        st.rerun()
                else:
                    st.write("Tidak ada pekerjaan di area ini.")

            elif jenis_hapus == "Printilan (Checklist)":
                area_pilih2 = st.selectbox("Pilih Area", list(st.session_state.database_tasks.keys()), key="del_area_prin")
                if st.session_state.database_tasks[area_pilih2]:
                    pek_pilih = st.selectbox("Pilih Pekerjaan", list(st.session_state.database_tasks[area_pilih2].keys()), key="del_pek_prin")
                    if st.session_state.database_tasks[area_pilih2][pek_pilih]:
                        prin_hapus = st.selectbox("Pilih Printilan", list(st.session_state.database_tasks[area_pilih2][pek_pilih].keys()), key="del_prin")
                        if st.button("🚨 HAPUS PRINTILAN INI"):
                            del st.session_state.database_tasks[area_pilih2][pek_pilih][prin_hapus]
                            simpan_database()
                            st.success(f"Printilan {prin_hapus} terhapus!")
                            st.rerun()
                    else:
                        st.write("Tidak ada printilan.")
                else:
                    st.write("Tidak ada pekerjaan.")
        else:
            st.info("Database kosong.")

    st.divider()
    if st.button("🔄 Muat Ulang Halaman (Refresh)"):
        st.rerun()
    st.divider()

    # --- FITUR RESTORE DATA (UPLOAD EXCEL) ---
    st.header("📂 Restore Data (Upload Excel)")
    file_excel_upload = st.file_uploader("Upload Excel Backup (*.xlsx)", type=["xlsx"])
    if file_excel_upload:
        if st.button("🔄 Pulihkan Data"):
            try:
                df_upload = pd.read_excel(file_excel_upload)
                database_baru = {}
                workers_baru = {}

                for index, row in df_upload.iterrows():
                    area = str(row['Area']).strip()
                    pekerjaan = str(row['Pekerjaan Utama']).strip()
                    tukang = str(row.get('Nama Tukang', '')).strip()
                    peladen = str(row.get('Nama Peladen', '')).strip()
                    printilan = str(row['Item Printilan']).strip()
                    progres_val = float(row.get('Progres (%)', 0))

                    if area not in database_baru: database_baru[area] = {}
                    if pekerjaan not in database_baru[area]: database_baru[area][pekerjaan] = {}

                    if tukang and tukang.lower() != "nan" and tukang != "-":
                        workers_baru[f"{area}_{pekerjaan}_tukang"] = tukang
                    if peladen and peladen.lower() != "nan" and peladen != "-":
                        workers_baru[f"{area}_{pekerjaan}_peladen"] = peladen

                    if printilan != "-" and printilan.lower() != "nan":
                        # Restore angka progres ke database
                        database_baru[area][pekerjaan][printilan] = int(progres_val * 100)

                st.session_state.database_tasks = database_baru
                st.session_state.database_workers = workers_baru
                simpan_database()
                st.success("✅ Berhasil dipulihkan!")
                st.rerun()
            except Exception as e:
                st.error(f"Gagal memulihkan: {e}")

    st.divider()

    # --- FITUR EXPORT EXCEL (TANPA FOTO) ---
    st.header("📊 Export Laporan")
    if st.button("Siapkan File Excel"):
        data_untuk_excel = []
        for area, dict_pekerjaan in st.session_state.database_tasks.items():
            for pekerjaan, dict_printilan in dict_pekerjaan.items():

                jumlah_printilan = len(dict_printilan)
                if jumlah_printilan > 0:
                    total_progres = 0
                    for val in dict_printilan.values():
                        if isinstance(val, bool): val = 100 if val else 0
                        total_progres += val
                    progres_rata = (total_progres / (jumlah_printilan * 100))
                else:
                    progres_rata = 0

                nama_tukang = st.session_state.database_workers.get(f"{area}_{pekerjaan}_tukang", "-")
                nama_peladen = st.session_state.database_workers.get(f"{area}_{pekerjaan}_peladen", "-")

                data_untuk_excel.append({"Area": area, "Pekerjaan Utama": pekerjaan, "Nama Tukang": nama_tukang, "Nama Peladen": nama_peladen, "Item Printilan": "-", "Status": "PROGRES KESELURUHAN", "Progres (%)": progres_rata})

                for printilan, val in dict_printilan.items():
                    if isinstance(val, bool): val = 100 if val else 0
                    status_text = "Selesai" if val == 100 else f"Proses {val}%"
                    data_untuk_excel.append({"Area": area, "Pekerjaan Utama": pekerjaan, "Nama Tukang": nama_tukang, "Nama Peladen": nama_peladen, "Item Printilan": printilan, "Status": status_text, "Progres (%)": (val / 100)})

        if data_untuk_excel:
            df = pd.DataFrame(data_untuk_excel)
            file_excel_final = os.path.join(DIR_SAAT_INI, "Laporan_Progres_Final.xlsx")
            df.to_excel(file_excel_final, index=False)

            try:
                with open(file_excel_final, "rb") as f:
                    st.download_button(label="📥 Unduh Excel", data=f, file_name=f"Laporan_Lengkap_{datetime.now().strftime('%Y%m%d')}.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
            except Exception as e:
                st.error(f"Gagal menyiapkan unduhan: {e}")

# ============================================================
# 3. HALAMAN UTAMA (TRACKER)
# ============================================================
st.title("🏗️ Aplikasi Tracker Progres Proyek")

if not st.session_state.database_tasks:
    st.info("👈 Data kosong. Tambah data di panel kiri.")
else:
    daftar_area = list(st.session_state.database_tasks.keys())
    if "ingat_area" not in st.session_state or st.session_state.ingat_area not in daftar_area:
        st.session_state.ingat_area = daftar_area[0]

    area_terpilih = st.selectbox(
        "📍 Pilih Area Pekerjaan:",
        daftar_area,
        key="ingat_area"
    )

    pekerjaan_utama_dict = st.session_state.database_tasks[area_terpilih]

    if not pekerjaan_utama_dict:
        st.warning(f"Belum ada pekerjaan di area {area_terpilih}.")
    else:
        # --- NAVIGASI CEPAT (ANCHOR LINKS) ---
        st.markdown("**⚡ Navigasi Cepat Pekerjaan:**")
        nav_links = []
        for idx, (main_task, sub_tasks) in enumerate(pekerjaan_utama_dict.items()):
            # Hitung persentase ringkas untuk badge navigasi
            total_p = len(sub_tasks)
            skor_p = sum((100 if v else 0) if isinstance(v, bool) else v for v in sub_tasks.values())
            persen_nav = int(skor_p / total_p) if total_p > 0 else 0
            ikon = "✅" if (total_p > 0 and persen_nav == 100) else "🔹"
            
            anchor_id = f"pek-{idx}"
            nav_links.append(
                f"<a href='#{anchor_id}' style='text-decoration:none; background-color:#f0f2f6; color:#31333F; "
                f"padding:6px 12px; border-radius:8px; margin:4px; display:inline-block; font-size:14px; "
                f"border:1px solid #dcdcdc;'>{ikon} <b>{main_task}</b> ({persen_nav}%)</a>"
            )
        
        st.markdown("".join(nav_links), unsafe_allow_html=True)
        st.divider()

        # --- DAFTAR KARTU PEKERJAAN ---
        for idx, (main_task, sub_tasks) in enumerate(pekerjaan_utama_dict.items()):
            # Target jangkar (anchor) untuk auto-scroll
            st.markdown(f"<div id='pek-{idx}'></div>", unsafe_allow_html=True)
            
            with st.expander(f"🛠️ {main_task}", expanded=True):

                if not sub_tasks:
                    st.write("Belum ada checklist.")
                else:
                    total_printilan = len(sub_tasks)
                    total_skor = 0

                    for p_val in sub_tasks.values():
                        if isinstance(p_val, bool): p_val = 100 if p_val else 0
                        total_skor += p_val

                    persentase = int(total_skor / total_printilan) if total_printilan > 0 else 0

                    st.progress(persentase / 100)
                    st.markdown(f"**Progres Pekerjaan: {persentase}%**")
                    st.write("---")

                    for printilan, val in sub_tasks.items():
                        if isinstance(val, bool):
                            val = 100 if val else 0
                            st.session_state.database_tasks[area_terpilih][main_task][printilan] = val

                        num_key = f"num_{area_terpilih}_{main_task}_{printilan}"
                        chk_key = f"chk_{area_terpilih}_{main_task}_{printilan}"

                        def sinkron_dari_angka(a=area_terpilih, p=main_task, pr=printilan, nk=num_key, ck=chk_key):
                            angka = int(st.session_state[nk])
                            st.session_state.database_tasks[a][p][pr] = angka
                            st.session_state[ck] = (angka == 100)
                            simpan_database()

                        def sinkron_dari_centang(a=area_terpilih, p=main_task, pr=printilan, nk=num_key, ck=chk_key):
                            if st.session_state[ck]:
                                st.session_state[nk] = 100
                                st.session_state.database_tasks[a][p][pr] = 100
                            else:
                                st.session_state[nk] = 0
                                st.session_state.database_tasks[a][p][pr] = 0
                            simpan_database()

                        num_kwargs = {} if num_key in st.session_state else {"value": int(val)}
                        chk_kwargs = {} if chk_key in st.session_state else {"value": (int(val) == 100)}

                        c1, c2, c3 = st.columns([6, 2, 2], vertical_alignment="center")
                        with c1:
                            ikon = "✅" if val == 100 else "⚙️"
                            warna = "green" if val == 100 else "gray"
                            st.markdown(
                                f"<div style='font-size:15px; color:{warna};'><b>{ikon}</b> {printilan}</div>",
                                unsafe_allow_html=True
                            )
                        with c2:
                            st.number_input(
                                "Progres",
                                min_value=0, max_value=100, step=10,
                                key=num_key,
                                on_change=sinkron_dari_angka,
                                label_visibility="collapsed",
                                **num_kwargs
                            )
                        with c3:
                            st.checkbox(
                                "Selesai",
                                key=chk_key,
                                on_change=sinkron_dari_centang,
                                **chk_kwargs
                            )
            
            # Tombol kecil untuk kembali ke atas
            st.markdown("<div style='text-align:right;'><a href='#aplikasi-tracker-progres-proyek' style='font-size:12px; color:gray; text-decoration:none;'>⬆️ Kembali ke atas</a></div>", unsafe_allow_html=True)


# ==========================================
# 4. GENERATOR LAPORAN WHATSAPP
# ==========================================
st.divider()
st.header("📱 Buat Laporan WhatsApp")
st.write("Teks di bawah ini dibuat otomatis berdasarkan hasil geser slider Anda.")

def generate_wa_text():
    lines = []
    lines.append("*List pekerjaan RS REFA*")
    lines.append("")
    lines.append("*ITEM PEKERJAAN*")

    for area, dict_pekerjaan in st.session_state.database_tasks.items():
        # Nama Area (misal: *Lantai 1*)
        lines.append(f"*{area}*")

        for pekerjaan, dict_printilan in dict_pekerjaan.items():
            # Nama Pekerjaan Utama / Ruangan (misal: *LAHAN SAMPING*)
            lines.append(f"*{pekerjaan}*")

            prin_idx = 1
            for printilan, val in dict_printilan.items():
                if isinstance(val, bool):
                    val = 100 if val else 0

                # Jika 100% pakai ✅ tanpa tulisan 100%, jika < 100% tulis angkanya (misal: 70% atau 0%)
                if val == 100:
                    lines.append(f"{prin_idx}. {printilan} ✅")
                else:
                    lines.append(f"{prin_idx}. {printilan} {val}%")
                
                prin_idx += 1

            # Baris kosong antar ruangan / pekerjaan utama
            lines.append("")

        # Baris kosong tambahan antar lantai/area
        lines.append("")

    # Menghapus baris kosong berlebih di bagian paling bawah
    return "\n".join(lines).strip()

if st.session_state.database_tasks:
    teks_laporan_wa = generate_wa_text()
    st.text_area("Kolom Copy-Paste Laporan WA", value=teks_laporan_wa, height=400)
