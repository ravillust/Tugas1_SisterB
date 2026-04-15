import threading
import queue
import time

data_queue = queue.Queue()
SENTINEL = None

def reader_thread(filepath: str):
    """Thread pembaca: membaca file baris perbaris dan memasukkannya ke dalam antrian."""
    print(f"[Reader] Mulai membaca: {filepath}")
    try:
        with open(filepath, 'r', encoding="utf-8") as f:
            for line in f:
                data_queue.put(line.rstrip("\n"))  # Masukkan baris ke dalam antrian
                time.sleep(0.01)  # Simulasi waktu membaca
    except FileNotFoundError:
        print(f"[Reader] File tidak ditemukan: {filepath}")
    finally:
        data_queue.put(SENTINEL)  # Tanda bahwa pembacaan selesai
        print(f"[Reader] Selesai membaca: {filepath}")

def display_thread():
    """Thread penampil: ambil data dari queue dan tampilkan."""
    print("[Display] Siap menampilkan data...")
    count = 0
    while True:
        item = data_queue.get()  # Ambil item dari antrian
        if item is SENTINEL:  # Jika tanda selesai, keluar dari loop
            break
        print(f" [{count:3d}] {item}")  # Tampilkan item dengan nomor urut
        count += 1
        data_queue.task_done()  # Tandai item sebagai selesai diproses
    print("[Display] Selesai menampilkan data, total baris: {count}")

if __name__ == "__main__":
    FILE = "contoh_data.txt"
    with open(FILE, "w") as f:
        for i in range(1, 21):
            f.write(f"Baris data ke-{i}: nilai= {i * i}\n")
    
    t_reader = threading.Thread(target=reader_thread, args=(FILE,))
    t_display = threading.Thread(target=display_thread)

    start = time.time()
    t_reader.start()
    t_display.start()
    t_reader.join()
    t_display.join()
    print(f"Total waktu eksekusi: {time.time() - start:.3f} detik")