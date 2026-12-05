
import json
import shutil
import zipfile
from datetime import datetime
from pathlib import PurePosixPath
from pathlib import Path
from uuid import uuid4

BASE_DIR = Path(__file__).resolve().parent
MUSIC_DIR = BASE_DIR / "music"
DATABASE = BASE_DIR / "database.json"

SUPPORTED_FORMATS = {".mp3", ".wav", ".ogg"}

MUSIC_DIR.mkdir(exist_ok=True)


def load_library():
    if not DATABASE.exists():
        save_library([])
        return []

    try:
        with open(DATABASE, "r", encoding="utf-8") as file:
            songs = json.load(file)

        if not isinstance(songs, list):
            return []

        return [
            song for song in songs
            if (MUSIC_DIR / song["filename"]).is_file()
        ]

    except (json.JSONDecodeError, OSError, TypeError, KeyError):
        return []


def save_library(songs):
    with open(DATABASE, "w", encoding="utf-8") as file:
        json.dump(songs, file, indent=4, ensure_ascii=False)


def add_song(source_path):
    source = Path(source_path.strip().strip('"')).expanduser()

    if not source.is_file():
        print("File tidak ditemukan!")
        return False

    if source.suffix.lower() not in SUPPORTED_FORMATS:
        print("Format tidak didukung!")
        return False

    filename = f"{uuid4().hex[:8]}_{source.name}"
    destination = MUSIC_DIR / filename

    try:
        shutil.copy2(source, destination)

        songs = load_library()
        songs.append({
            "title": source.stem,
            "filename": filename
        })

        save_library(songs)
        print(f"Berhasil menambahkan: {source.stem}")
        return True

    except OSError as error:
        print(f"Gagal menambahkan lagu: {error}")
        return False


def get_song_path(song):
    return MUSIC_DIR / song["filename"]


def import_music_archive(zip_path):
    archive_path = Path(
        zip_path.strip().strip('"')
    ).expanduser()

    if not archive_path.is_file():
        print("File tidak ditemukan!")
        return False

    if archive_path.suffix.lower() != ".zip":
        print("File harus berformat ZIP!")
        return False

    imported = 0
    skipped = 0

    try:
        with zipfile.ZipFile(archive_path, "r") as archive:

            songs = load_library()

            # Mencegah nama file duplikat
            existing_files = {
                song["filename"].lower()
                for song in songs
            }

            for info in archive.infolist():

                if info.is_dir():
                    continue

                original_name = info.filename

                # Hanya menerima MP3
                if PurePosixPath(original_name).suffix.lower() != ".mp3":
                    skipped += 1
                    continue

                # Ambil nama file saja, abaikan folder dalam ZIP
                original_filename = PurePosixPath(
                    original_name
                ).name

                if not original_filename:
                    skipped += 1
                    continue

                # Batasi ukuran file untuk menghindari arsip berlebihan
                if info.file_size > 100 * 1024 * 1024:
                    skipped += 1
                    continue

                if info.file_size == 0:
                    skipped += 1
                    continue

                # Buat nama unik agar tidak menimpa file lama
                filename = f"{uuid4().hex[:8]}_{original_filename}"

                destination = MUSIC_DIR / filename

                try:
                    with archive.open(info, "r") as source:
                        with open(destination, "xb") as target:
                            shutil.copyfileobj(source, target)

                    songs.append({
                        "title": Path(original_filename).stem,
                        "filename": filename
                    })

                    existing_files.add(filename.lower())
                    imported += 1

                except (OSError, zipfile.BadZipFile):
                    if destination.exists():
                        destination.unlink()
                    skipped += 1

            save_library(songs)

        print("\nIMPORT COMPLETED!")
        print(f"Imported : {imported} songs")
        print(f"Skipped  : {skipped} files")

        return imported > 0

    except (zipfile.BadZipFile, OSError) as error:
        print(f"Gagal membaca archive: {error}")
        return False


def export_music():
    songs = load_library()

    # Mengambil seluruh file MP3
    mp3_files = [
        MUSIC_DIR / song["filename"]
        for song in songs
        if (MUSIC_DIR / song["filename"]).suffix.lower() == ".mp3"
    ]

    if not mp3_files:
        print("Tidak ada file MP3 untuk diekspor!")
        return False

    # Membuat nama file ZIP
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    export_dir = BASE_DIR / "exports"
    export_dir.mkdir(exist_ok=True)

    zip_path = export_dir / f"Spotyfo_Export_{timestamp}.zip"

    try:
        with zipfile.ZipFile(
            zip_path, "w", zipfile.ZIP_DEFLATED
        ) as archive:

            for file_path in mp3_files:
                archive.write(
                    file_path,
                    arcname=file_path.name
                )

        print("\nExport berhasil!")
        print(f"Total lagu : {len(mp3_files)}")
        print(f"Lokasi     : {zip_path}")

        return True

    except OSError as error:
        print(f"Gagal mengekspor musik: {error}")
        return False
